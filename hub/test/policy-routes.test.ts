import { BUILTIN_PROFILES } from "../src/domain/autonomy.js";
import { executionProfile } from "../src/http/policy.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

let db: TestDb;
let server: ReturnType<typeof appFor>;
let call: Awaited<ReturnType<typeof listen>>;
let n = 0;
const key = (label: string) => `${label}-${++n}-idempotency`;
const TEMPLATE = { template_id: "feature-delivery", template_version: "1.0.0" };

beforeAll(async () => {
  db = await createTestDb();
  server = appFor(db.pool);
  call = await listen(server);
});
afterAll(async () => {
  await server.close();
  await db.drop();
});
beforeEach(async () => {
  // Each test claims from an empty queue.
  await db.pool.query(
    "UPDATE executions SET status = 'cancelled', finished_at = now() WHERE status IN ('ready','pending','awaiting_approval')",
  );
});

async function newTask(): Promise<{ projectId: string; taskId: string }> {
  const project = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(tokens.owner, key("p")),
    payload: { organization_id: "org_acme", name: `Policy ${n}` },
  });
  const task = await call({
    method: "POST",
    url: `/api/v1/projects/${project.json().id}/tasks`,
    headers: auth(tokens.member, key("t")),
    payload: {
      title: "T",
      requested_outcome: "O",
      priority: "low",
      acceptance_criteria: [{ id: "a", description: "d" }],
      execution_policy: { autonomy: "supervised", write_mode: "worktree", timeout_seconds: 60 },
    },
  });
  return { projectId: project.json().id, taskId: task.json().id };
}

const startRun = (taskId: string, token = tokens.owner) =>
  call({
    method: "POST",
    url: `/api/v1/tasks/${taskId}/workflow-runs`,
    headers: auth(token, key("run")),
    payload: TEMPLATE,
  });
const claimWork = () =>
  call({
    method: "POST",
    url: "/api/v1/worker/claims",
    headers: auth(tokens.worker),
    payload: { worker_id: "wkr_policy-1", providers: [], lease_seconds: 60 },
  });
const patchConfig = (scope: "projects" | "tasks", id: string, payload: unknown, token = tokens.owner) =>
  call({ method: "PATCH", url: `/api/v1/${scope}/${id}/execution-config`, headers: auth(token), payload });
const get = (url: string, token = tokens.viewer) => call({ url: `/api/v1${url}`, headers: auth(token) });

describe("execution config", () => {
  test("defaults to the organization policy and versions every human edit", async () => {
    const { projectId } = await newTask();
    const initial = (await get(`/projects/${projectId}/execution-config`)).json();
    expect(initial).toMatchObject({ version: 0, policy: null, profile: null });
    expect(initial.effective).toMatchObject({
      operating_mode: "hybrid",
      autonomy_level: "supervised",
      policies: ["org_acme-default@1"],
    });
    expect(initial.effective.decisions["agent.dispatch"]).toBe("approval");

    const change = { version: 0, autonomy_level: "semi_autonomous", limits: { max_retries: 2 } };
    expect((await patchConfig("projects", projectId, change, tokens.member)).statusCode).toBe(403);
    expect((await patchConfig("projects", projectId, change, tokens.agent)).json().error.code).toBe(
      "human_only",
    );
    const updated = await patchConfig("projects", projectId, change);
    expect(updated.statusCode).toBe(200);
    expect(updated.json()).toMatchObject({ version: 1, settings: { limits: { max_retries: 2 } } });
    expect(updated.json().effective.policies).toEqual(["org_acme-default@1", `project-${projectId}@1`]);
    // Least privilege: the organization's supervised level still caps the project's semi-autonomous ask.
    expect(updated.json().effective.decisions["agent.dispatch"]).toBe("approval");
    expect((await patchConfig("projects", projectId, change)).json().error.code).toBe("version_conflict");

    const bad = await patchConfig("projects", projectId, {
      version: 1,
      capabilities: { "fly.away": "allow" },
    });
    expect(bad.statusCode).toBe(400);
    const { rows } = await db.pool.query(
      "SELECT action, decision FROM audit_events WHERE target_id = $1 AND action = 'policy.update'",
      [projectId],
    );
    expect(rows).toEqual([{ action: "policy.update", decision: "allow" }]);
  });

  test("a monitoring-only project refuses to dispatch agents, with an audit record", async () => {
    const { projectId, taskId } = await newTask();
    await patchConfig("projects", projectId, { version: 0, operating_mode: "monitoring" });
    const refused = await startRun(taskId);
    expect(refused.statusCode).toBe(403);
    expect(refused.json().error.code).toBe("policy_denied");
    const { rows } = await db.pool.query(
      "SELECT decision FROM audit_events WHERE target_id = $1 AND action = 'policy.agent.dispatch'",
      [taskId],
    );
    expect(rows).toEqual([{ decision: "deny" }]);
    expect((await db.pool.query("SELECT 1 FROM workflow_runs WHERE task_id = $1", [taskId])).rowCount).toBe(
      0,
    );
  });

  test("a task-level deny stops workers from claiming, and the refusal is recorded", async () => {
    const { taskId } = await newTask();
    expect((await startRun(taskId)).statusCode).toBe(201);
    const task = await patchConfig("tasks", taskId, {
      version: 0,
      capabilities: { "agent.dispatch": "deny" },
    });
    expect(task.statusCode).toBe(200);
    expect((await claimWork()).statusCode).toBe(204);
    const { rows } = await db.pool.query(
      "SELECT e.step_id, d.kind, d.decision FROM policy_decisions d JOIN executions e ON e.id = d.execution_id WHERE e.task_id = $1",
      [taskId],
    );
    expect(rows[0]).toMatchObject({ step_id: "intake", kind: "enforcement", decision: "deny" });
  });
});

describe("policy snapshots and permission requests", () => {
  test("an attempt keeps the snapshot it was claimed under", async () => {
    const { projectId, taskId } = await newTask();
    await startRun(taskId);
    const claimed = await claimWork();
    expect(claimed.statusCode).toBe(201);
    const executionId = claimed.json().execution.id;

    const policy = (await get(`/executions/${executionId}/policy`)).json();
    expect(policy).toMatchObject({ attempt: 1, intact: true, permission_requests: [] });
    expect(policy.snapshot.digest).toMatch(/^[a-f0-9]{64}$/);

    await patchConfig("projects", projectId, { version: 0, capabilities: { "git.push": "deny" } });
    const config = (await get(`/executions/${executionId}/config`)).json();
    expect(config.snapshot.digest).toBe(policy.snapshot.digest);
    expect(config.current.digest).not.toBe(policy.snapshot.digest);
    expect(config.current.decisions["git.push"]).toBe("deny");

    const decisions = (await get(`/executions/${executionId}/policy-decisions`)).json().decisions;
    expect(decisions).toEqual([
      expect.objectContaining({
        kind: "snapshot",
        attempt: 1,
        digest: policy.snapshot.digest,
        actor_type: "service",
      }),
    ]);
    expect((await get(`/executions/${executionId}/policy`, tokens.outsider)).statusCode).toBe(404);
  });

  test("permission requests are granted, denied or sent to a human per the attempt's snapshot", async () => {
    const { taskId } = await newTask();
    await startRun(taskId);
    const executionId = (await claimWork()).json().execution.id;
    const ask = (capability: string, idem = key("perm")) =>
      call({
        method: "POST",
        url: `/api/v1/executions/${executionId}/request-permission`,
        headers: auth(tokens.agent, idem),
        payload: { capability, reason: "need it" },
      });

    const granted = await ask("workspace.exec_allowlisted");
    expect(granted.statusCode).toBe(200);
    expect(granted.json()).toMatchObject({ decision: "allow", granted: true });

    const denied = await ask("policy.modify");
    expect(denied.statusCode).toBe(403);
    expect(denied.json().error.code).toBe("policy_denied");

    const pending = await ask("git.push");
    expect(pending.statusCode).toBe(202);
    const approvalId = pending.json().approval_request_id;
    expect(approvalId).toMatch(/^apr_/);
    expect((await ask("git.push")).json().approval_request_id).toBe(approvalId);

    const approved = await call({
      method: "POST",
      url: `/api/v1/approvals/${approvalId}/approve`,
      headers: auth(tokens.owner, key("approve")),
      payload: { reason: "ok" },
    });
    expect(approved.statusCode).toBe(200);
    const policy = (await get(`/executions/${executionId}/policy`)).json();
    expect(policy.permission_requests).toEqual([
      expect.objectContaining({
        id: approvalId,
        capability: "git.push",
        state: "approved",
        approver: "usr_owner",
      }),
    ]);
    const kinds = (await get(`/executions/${executionId}/policy-decisions`))
      .json()
      .decisions.map(
        (d: { kind: string; capability: string | null; decision: string | null }) =>
          `${d.kind}:${d.capability ?? "-"}:${d.decision ?? "-"}`,
      );
    // The refused request rolled back with its transaction; the audit log keeps the denial.
    expect(kinds).toEqual([
      "snapshot:-:-",
      "permission_request:workspace.exec_allowlisted:allow",
      "permission_request:git.push:approval",
      "permission_request:git.push:approval", // asked twice: both are evidence, one approval request
    ]);
  });

  test("policies/resolve applies a session request without widening the chain", async () => {
    const { projectId } = await newTask();
    const resolve = (payload: unknown) =>
      call({ method: "POST", url: "/api/v1/policies/resolve", headers: auth(tokens.viewer), payload });
    const narrowed = (
      await resolve({ scope_type: "project", scope_id: projectId, requested_mode: "monitoring" })
    ).json();
    expect(narrowed.snapshot.operating_mode).toBe("monitoring");
    expect(narrowed.snapshot.decisions["agent.dispatch"]).toBe("deny");
    expect(narrowed.actor).toBe("human");

    const wider = (
      await resolve({ scope_type: "project", scope_id: projectId, requested_autonomy: "highly_autonomous" })
    ).json();
    expect(wider.snapshot.decisions["agent.dispatch"]).toBe("approval");
    expect((await resolve({ scope_type: "project", scope_id: "prj_missing" })).statusCode).toBe(404);
    const { rows } = await db.pool.query(
      "SELECT count(*)::int AS n FROM policy_decisions WHERE project_id = $1 AND kind = 'resolve'",
      [projectId],
    );
    expect(rows[0].n).toBe(2);
  });
});

describe("execution profiles", () => {
  const custom = {
    ...BUILTIN_PROFILES[1],
    id: "acme-careful",
    name: "Acme careful",
  } as Record<string, unknown>;

  test("built-in profiles match the published schema", () => {
    for (const profile of BUILTIN_PROFILES) expect(executionProfile.safeParse(profile).success).toBe(true);
  });

  test("organizations add and edit their own profiles; built-ins are read-only", async () => {
    const list = (await get("/execution-profiles?organization_id=org_acme")).json();
    expect(list.profiles.filter((p: { builtin: boolean }) => p.builtin)).toHaveLength(
      BUILTIN_PROFILES.length,
    );
    expect((await get("/execution-profiles?organization_id=org_acme", tokens.outsider)).statusCode).toBe(404);

    const post = (profile: unknown, token = tokens.owner) =>
      call({
        method: "POST",
        url: "/api/v1/execution-profiles",
        headers: auth(token, key("prof")),
        payload: { organization_id: "org_acme", profile },
      });
    expect((await post({ ...custom, id: BUILTIN_PROFILES[0]?.id })).json().error.code).toBe(
      "builtin_profile",
    );
    expect((await post(custom, tokens.agent)).json().error.code).toBe("human_only");
    expect((await post(custom, tokens.member)).statusCode).toBe(403);
    expect((await post({ ...custom, limits: { max_parallel_agents: 0 } })).statusCode).toBe(400);
    expect((await post(custom)).statusCode).toBe(201);
    expect((await post(custom)).json().error.code).toBe("profile_exists");

    const patch = (id: string, version: number, profile: unknown) =>
      call({
        method: "PATCH",
        url: `/api/v1/execution-profiles/${id}`,
        headers: auth(tokens.owner),
        payload: { organization_id: "org_acme", version, profile },
      });
    const careful = { approvals: { ...(custom.approvals as object), git_push: "deny" } };
    expect((await patch("acme-careful", 2, careful)).json().error.code).toBe("version_conflict");
    const edited = await patch("acme-careful", 1, careful);
    expect(edited.statusCode).toBe(200);
    expect(edited.json()).toMatchObject({ version: 2, profile: { approvals: { git_push: "deny" } } });
    expect((await patch(BUILTIN_PROFILES[0]?.id as string, 1, careful)).json().error.code).toBe(
      "builtin_profile",
    );

    const { projectId } = await newTask();
    const unknown = await patchConfig("projects", projectId, { version: 0, default_profile_id: "nope" });
    expect(unknown.json().error.code).toBe("unknown_profile");
    const withProfile = await patchConfig("projects", projectId, {
      version: 0,
      default_profile_id: "acme-careful",
    });
    expect(withProfile.json().profile).toEqual({ id: "acme-careful", version: 2, builtin: false });
    expect(withProfile.json().effective.policies).toContain("profile-acme-careful@2");
    expect(withProfile.json().effective.decisions["git.push"]).toBe("deny");
  });
});
