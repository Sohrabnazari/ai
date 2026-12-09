import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { sign } from "../src/domain/integrations.js";
import { route, routingPolicy } from "../src/domain/routing.js";
import { HubClient, type StepCommand, Worker } from "../src/worker/agent.js";
import type { Claim } from "../src/worker/envelope.js";
import { defaultPolicy } from "../src/worker/policy.js";
import { LocalSandbox } from "../src/worker/sandbox.js";
import { WorkspaceManager } from "../src/worker/workspace.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

let db: TestDb;
let server: ReturnType<typeof appFor>;
let call: Awaited<ReturnType<typeof listen>>;
let base: string;
let scratch: string;
let origin: string;
let n = 0;
const key = (label: string) => `${label}-${++n}-idempotency`;
const TEMPLATE = { template_id: "feature-delivery", template_version: "1.0.0" };

beforeAll(async () => {
  db = await createTestDb();
  server = appFor(db.pool);
  call = await listen(server);
  base = `http://127.0.0.1:${(server.server.address() as { port: number }).port}`;
  scratch = mkdtempSync(join(tmpdir(), "hub-limits-"));
  origin = join(scratch, "origin");
  mkdirSync(origin);
  const env = { ...process.env, GIT_CONFIG_GLOBAL: "/dev/null", GIT_CONFIG_NOSYSTEM: "1", HOME: scratch };
  const git = (...args: string[]) => execFileSync("git", args, { cwd: origin, env });
  git("init", "-q", "-b", "main");
  writeFileSync(join(origin, "README.md"), "hi\n");
  git("add", ".");
  git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init");
});
afterAll(async () => {
  await server.close();
  await db.drop();
  rmSync(scratch, { recursive: true, force: true });
});
beforeEach(async () => {
  await db.pool.query(
    "UPDATE executions SET status = 'cancelled', finished_at = now() WHERE status IN ('ready','pending','awaiting_approval')",
  );
  await db.pool.query(
    "UPDATE workflow_runs SET status = 'cancelled', finished_at = now() WHERE status = 'running'",
  );
});

async function newProject(): Promise<string> {
  const project = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(tokens.owner, key("p")),
    payload: {
      organization_id: "org_acme",
      name: `Limits ${n}`,
      repository_url: "https://example.test/l.git",
    },
  });
  return project.json().id;
}
async function newTask(projectId: string, timeout = 60): Promise<string> {
  const task = await call({
    method: "POST",
    url: `/api/v1/projects/${projectId}/tasks`,
    headers: auth(tokens.member, key("t")),
    payload: {
      title: "T",
      requested_outcome: "O",
      priority: "low",
      acceptance_criteria: [{ id: "a", description: "d" }],
      execution_policy: { autonomy: "supervised", write_mode: "worktree", timeout_seconds: timeout },
    },
  });
  return task.json().id;
}
const startRun = (taskId: string) =>
  call({
    method: "POST",
    url: `/api/v1/tasks/${taskId}/workflow-runs`,
    headers: auth(tokens.owner, key("run")),
    payload: TEMPLATE,
  });
const claimWork = () =>
  call({
    method: "POST",
    url: "/api/v1/worker/claims",
    headers: auth(tokens.worker),
    payload: { worker_id: "wkr_limits-1", providers: [], lease_seconds: 60 },
  });
const fail = (claimed: { execution: { id: string }; lease_token: string }) =>
  call({
    method: "POST",
    url: `/api/v1/worker/executions/${claimed.execution.id}/complete`,
    headers: { ...auth(tokens.worker), "lease-token": claimed.lease_token },
    payload: { outcome: "failed", reason: "boom" },
  });

async function useProfile(projectId: string, id: string, limits: Record<string, unknown>) {
  const profile = {
    schema_version: "1.0.0",
    id,
    name: id,
    operating_mode: "hybrid",
    autonomy_level: "supervised",
    agent_selection: { strategy: "manual", preferred_providers: [] },
    limits: {
      max_parallel_agents: 4,
      max_retries: 2,
      timeout_minutes: 60,
      max_cost: 0,
      currency: "USD",
      ...limits,
    },
    approvals: {
      plan: "human",
      review: "human_always",
      git_push: "approval",
      pull_request_create: "approval",
      merge: "approval",
      staging_deploy: "approval",
      production_deploy: "deny",
    },
  };
  const created = await call({
    method: "POST",
    url: "/api/v1/execution-profiles",
    headers: auth(tokens.owner, key("prof")),
    payload: { organization_id: "org_acme", profile },
  });
  expect(created.statusCode).toBe(201);
  const set = await call({
    method: "PATCH",
    url: `/api/v1/projects/${projectId}/execution-config`,
    headers: auth(tokens.owner),
    payload: { version: 0, default_profile_id: id },
  });
  expect(set.statusCode).toBe(200);
}

describe("agent selection", () => {
  const twoProviders = {
    ...routingPolicy,
    providers: routingPolicy.providers.map((p) =>
      p.provider_id === "codex-cli"
        ? { ...p, enabled: true, billing_mode: "subscription", allowed_task_classes: ["discovery"] }
        : p,
    ),
  } as typeof routingPolicy;
  const advertised = ["claude-code", "codex-cli"].map((provider_id) => ({
    provider_id,
    healthy: true,
    authenticated: true,
    models: ["m"],
    adapter_version: "1",
    cli_version: null,
  }));

  test("preferred providers rank first; manual selection excludes the rest; gates still apply", () => {
    const plain = route({ action: "intake", advertised, apiSpendUsd: 0, policy: twoProviders });
    expect(plain.selected?.provider_id).toBe("claude-code");
    const preferred = route({
      action: "intake",
      advertised,
      apiSpendUsd: 0,
      policy: twoProviders,
      selection: { strategy: "capability_based", preferred_providers: ["codex-cli"] },
    });
    expect(preferred.selected?.provider_id).toBe("codex-cli");
    const manual = route({
      action: "plan", // codex-cli is not allowed to plan: the hard gate wins over the preference
      advertised,
      apiSpendUsd: 0,
      policy: twoProviders,
      selection: { strategy: "manual", preferred_providers: ["codex-cli"] },
    });
    expect(manual.selected).toBeNull();
    expect(manual.candidates.map((c) => `${c.provider_id}:${c.rejected_by}`)).toEqual([
      "claude-code:agent_selection",
      "codex-cli:required_capabilities_supported",
    ]);
  });
});

describe("policy limits", () => {
  test("parallel agents, step timeout and retries follow the project's profile", async () => {
    const projectId = await newProject();
    await useProfile(projectId, "acme-tight", { max_parallel_agents: 1, max_retries: 0, timeout_minutes: 1 });
    const first = await newTask(projectId, 600);
    const second = await newTask(projectId, 600);
    await startRun(first);
    await startRun(second);
    // Give intake room for retries so the profile's max_retries is what stops it.
    await db.pool.query("UPDATE executions SET max_attempts = 3 WHERE project_id = $1", [projectId]);

    const claimed = await claimWork();
    expect(claimed.statusCode).toBe(201);
    expect(claimed.json().job.execution_policy.timeout_seconds).toBe(60);
    expect((await claimWork()).statusCode).toBe(204); // one agent at a time in this project

    const failed = await fail(claimed.json());
    expect(failed.json()).toMatchObject({ status: "failed", attempt: 1 }); // max_retries 0: no second try
    const next = await claimWork();
    expect(next.statusCode).toBe(201);
    // Run order between the two tasks is not defined; the other task gets the freed slot.
    const firstTask = claimed.json().execution.task_id;
    expect([first, second]).toContain(firstTask);
    expect(next.json().execution.task_id).toBe(firstTask === first ? second : first);
  });

  test("a task over its API spend ceiling is not claimed", async () => {
    const projectId = await newProject();
    await useProfile(projectId, "acme-budget", { max_cost: 1 });
    const taskId = await newTask(projectId);
    await startRun(taskId);
    const { rows } = await db.pool.query<{ id: string }>(
      "SELECT id FROM executions WHERE task_id = $1 AND step_id = 'intake'",
      [taskId],
    );
    await db.pool.query(
      `INSERT INTO usage_records (execution_id, attempt, task_id, provider_id, model_id, adapter_version, auth_mode,
         billing_mode, usage_status, api_cost_usd)
       VALUES ($1, 0, $2, 'paid-api', 'm', '1', 'api_key', 'api', 'reported', 1.5)`,
      [rows[0]?.id, taskId],
    );
    expect((await claimWork()).statusCode).toBe(204);
  });
});

describe("permission grants", () => {
  test("a gated command asks once, waits for a human, and runs after resume with the grant", async () => {
    const projectId = await newProject();
    const taskId = await newTask(projectId);
    await startRun(taskId);
    const handler = {
      commands: (claim: Claim): StepCommand[] =>
        claim.execution.action === "intake"
          ? [
              {
                argv: ["node", "-e", "require('fs').writeFileSync('/dev/null','x')"],
                requires: "secrets.request_scoped",
              },
            ]
          : [],
    };
    const worker = new Worker({
      workerId: "wkr_grants-1",
      hub: new HubClient(base, tokens.worker),
      workspaces: new WorkspaceManager({
        root: join(scratch, "ws"),
        resolveRemote: () => `file://${origin}`,
        allowLocalRemotes: true,
      }),
      sandbox: new LocalSandbox(defaultPolicy, "test"),
      handler,
      artifactRoot: join(scratch, "artifacts"),
      heartbeatMs: 200,
    });

    const executionId = await worker.runOnce();
    expect(executionId).toBeTruthy();
    const first = await db.pool.query("SELECT status, termination_reason FROM executions WHERE id = $1", [
      executionId,
    ]);
    expect(first.rows[0].status).toBe("failed");
    expect(first.rows[0].termination_reason).toMatch(
      /waiting for approval of secrets\.request_scoped \(apr_/,
    );
    const approval = await db.pool.query<{ id: string; requested_by: string }>(
      "SELECT id, requested_by FROM approval_requests WHERE task_id = $1 AND action_type = 'permission:secrets.request_scoped'",
      [taskId],
    );
    expect(approval.rows[0]?.requested_by).toBe("svc_worker");

    const approved = await call({
      method: "POST",
      url: `/api/v1/approvals/${approval.rows[0]?.id}/approve`,
      headers: auth(tokens.owner, key("ap")),
      payload: { reason: "scoped secret is fine" },
    });
    expect(approved.statusCode).toBe(200);
    const policy = (
      await call({ url: `/api/v1/executions/${executionId}/policy`, headers: auth(tokens.viewer) })
    ).json();
    expect(policy.granted).toEqual(["secrets.request_scoped"]);
    expect(policy.effective_decisions["secrets.request_scoped"]).toBe("allow");
    expect(policy.snapshot.decisions["secrets.request_scoped"]).toBe("approval");

    const resumed = await call({
      method: "POST",
      url: `/api/v1/executions/${executionId}/resume`,
      headers: auth(tokens.owner, key("res")),
      payload: {},
    });
    expect(resumed.statusCode).toBe(200);
    expect(await worker.runOnce()).toBe(executionId);
    const second = await db.pool.query("SELECT status, attempt FROM executions WHERE id = $1", [executionId]);
    expect(second.rows[0]).toEqual({ status: "succeeded", attempt: 2 });
    const events = await db.pool.query(
      "SELECT attempt, event_type FROM execution_events WHERE execution_id = $1 AND event_type = 'permission.requested'",
      [executionId],
    );
    expect(events.rows).toEqual([{ attempt: 1, event_type: "permission.requested" }]);
  });
});

describe("external work in evidence and overview", () => {
  test("sessions and their events appear next to managed work", async () => {
    const projectId = await newProject();
    const taskId = await newTask(projectId);
    const connection = (
      await call({
        method: "POST",
        url: "/api/v1/integrations/connections",
        headers: auth(tokens.owner, key("conn")),
        payload: {
          organization_id: "org_acme",
          project_id: projectId,
          integration_type: "ide_extension",
          provider_id: "claude-code",
          external_account_ref: "acct",
        },
      })
    ).json();
    const session = await call({
      method: "POST",
      url: "/api/v1/integrations/sessions",
      headers: auth(tokens.owner, key("ses")),
      payload: {
        connection_id: connection.id,
        task_id: taskId,
        control_mode: "observed",
        external_session_id: "ide-1",
      },
    });
    expect(session.statusCode).toBe(201);
    const raw = JSON.stringify({
      connection_id: connection.id,
      external_event_id: "ev-1",
      event_type: "execution.progress",
      occurred_at: new Date().toISOString(),
      external_session_id: "ide-1",
      payload: { message: "running tests" },
    });
    const ts = String(Math.floor(Date.now() / 1000));
    const sent = await fetch(`${base}/api/v1/integrations/events`, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        "x-hub-timestamp": ts,
        "x-hub-signature": sign(Buffer.from(connection.signing_secret, "base64url"), ts, raw),
      },
      body: raw,
    });
    expect(sent.status).toBe(202);

    const evidence = (
      await call({ url: `/api/v1/tasks/${taskId}/evidence`, headers: auth(tokens.viewer) })
    ).json();
    expect(evidence.external_sessions).toEqual([
      expect.objectContaining({
        external_session_id: "ide-1",
        control_mode: "observed",
        status: "running",
        provider_id: "claude-code",
        events: [
          expect.objectContaining({
            external_event_id: "ev-1",
            applied: true,
            payload: { message: "running tests" },
          }),
        ],
      }),
    ]);
    const overview = (
      await call({ url: `/api/v1/projects/${projectId}/overview`, headers: auth(tokens.viewer) })
    ).json();
    expect(overview.external_sessions).toEqual([
      expect.objectContaining({ provider_id: "claude-code", control_mode: "observed", active: 1 }),
    ]);
  });
});
