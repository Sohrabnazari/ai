import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { inScope, scopesOverlap } from "../src/domain/scope.js";
import { CommandStepHandler, HubClient, Worker } from "../src/worker/agent.js";
import { defaultPolicy } from "../src/worker/policy.js";
import { LocalSandbox } from "../src/worker/sandbox.js";
import { WorkspaceManager } from "../src/worker/workspace.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

describe("owner-file scopes", () => {
  test("files, directories and dir/** only; anything vaguer is refused", () => {
    expect(inScope("src/a.ts", ["src/"])).toBe(true);
    expect(inScope("src/a.ts", ["src/**"])).toBe(true);
    expect(inScope("srcx/a.ts", ["src/"])).toBe(false);
    expect(inScope("a.ts", ["a.ts"])).toBe(true);
    expect(() => inScope("a.ts", ["*.ts"])).toThrow("unsupported wildcard");
    expect(() => inScope("a.ts", ["../a.ts"])).toThrow("invalid");
    expect(scopesOverlap(["src/"], ["src/a.ts"])).toBe(true);
    expect(scopesOverlap(["src/a.ts"], ["src/b.ts"])).toBe(false);
    expect(scopesOverlap(["**"], ["x"])).toBe(true);
  });
});

describe("orchestrated lifecycle", () => {
  let db: TestDb;
  let server: ReturnType<typeof appFor>;
  let call: Awaited<ReturnType<typeof listen>>;
  let base: string;
  let scratch: string;
  let origin: string;
  let n = 0;
  const key = (label: string) => `${label}-${++n}-idempotency`;
  const gitEnv = () => ({
    ...process.env,
    GIT_CONFIG_GLOBAL: "/dev/null",
    GIT_CONFIG_NOSYSTEM: "1",
    HOME: scratch,
  });
  const git = (cwd: string, ...args: string[]) =>
    execFileSync("git", args, { cwd, env: gitEnv() }).toString().trim();

  beforeAll(async () => {
    db = await createTestDb();
    server = appFor(db.pool);
    call = await listen(server);
    base = `http://127.0.0.1:${(server.server.address() as { port: number }).port}`;
    scratch = mkdtempSync(join(tmpdir(), "hub-orch-"));
    origin = join(scratch, "origin.git");
    const seed = join(scratch, "seed");
    mkdirSync(seed);
    git(seed, "init", "-q", "-b", "main");
    writeFileSync(join(seed, "README.md"), "hi\n");
    git(seed, "add", ".");
    git(seed, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init");
    git(scratch, "clone", "-q", "--bare", seed, origin);
  });
  afterAll(async () => {
    await server.close();
    await db.drop();
    rmSync(scratch, { recursive: true, force: true });
  });

  const workspaces = () =>
    new WorkspaceManager({
      root: join(mkdtempSync(join(scratch, "w-")), "git"),
      resolveRemote: () => `file://${origin}`,
      allowLocalRemotes: true,
    });
  const makeWorker = (ws: WorkspaceManager, commands: Record<string, string[][]>) =>
    new Worker({
      workerId: "wkr_orch-1",
      hub: new HubClient(base, tokens.worker),
      workspaces: ws,
      sandbox: new LocalSandbox(defaultPolicy, "test"),
      handler: new CommandStepHandler(commands),
      artifactRoot: join(scratch, "artifacts"),
      heartbeatMs: 200,
    });
  const writeFile = (name: string) => [
    "node",
    "-e",
    `const fs=require('fs');fs.mkdirSync(require('path').dirname('${name}'),{recursive:true});fs.writeFileSync('${name}','v\\n')`,
  ];

  let projectId = "";
  async function project() {
    if (projectId) return projectId;
    const res = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, key("p")),
      payload: {
        organization_id: "org_acme",
        name: "Orchestrated",
        repository_url: "https://example.test/o.git",
      },
    });
    projectId = res.json().id;
    return projectId;
  }
  async function task(ownerFiles: string[]) {
    const res = await call({
      method: "POST",
      url: `/api/v1/projects/${await project()}/tasks`,
      headers: auth(tokens.member, key("t")),
      payload: {
        title: "T",
        requested_outcome: "O",
        priority: "low",
        acceptance_criteria: [{ id: "a", description: "d" }],
        owner_files: ownerFiles,
        execution_policy: { autonomy: "supervised", write_mode: "worktree", timeout_seconds: 60 },
      },
    });
    return res.json().id as string;
  }
  const startRun = (taskId: string) =>
    call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/workflow-runs`,
      headers: auth(tokens.owner, key("r")),
      payload: { template_id: "feature-delivery", template_version: "1.0.0" },
    });
  const taskOf = async (id: string) =>
    (await call({ url: `/api/v1/tasks/${id}`, headers: auth(tokens.viewer) })).json();
  const runOf = async (id: string) =>
    (await call({ url: `/api/v1/workflow-runs/${id}`, headers: auth(tokens.viewer) })).json();
  const step = (run: { executions: { step_id: string }[] }, id: string) =>
    run.executions.find((e) => e.step_id === id) as unknown as Record<string, unknown> & {
      outputs: Record<string, unknown>;
    };
  const drain = async (worker: Worker) => {
    const done: string[] = [];
    for (let id = await worker.runOnce(); id; id = await worker.runOnce()) done.push(id);
    return done;
  };
  const completionApproval = async (taskId: string) => {
    const list = await call({
      url: `/api/v1/approvals?project_id=${projectId}`,
      headers: auth(tokens.viewer),
    });
    return list
      .json()
      .items.find(
        (a: { task_id: string; capability: string }) =>
          a.task_id === taskId && a.capability === "approve_completion_action",
      );
  };

  async function toCompletionApproval(taskId: string, ws: WorkspaceManager) {
    const run = (await startRun(taskId)).json();
    expect((await taskOf(taskId)).status).toBe("preparing");
    const worker = makeWorker(ws, { implement: [writeFile("feature.txt")] });
    expect(await drain(worker)).toHaveLength(3);
    expect((await taskOf(taskId)).status).toBe("awaiting_plan_approval");
    const plan = await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/approve-plan`,
      headers: auth(tokens.owner, key("ap")),
      payload: { reason: "ok" },
    });
    expect(plan.statusCode).toBe(200);
    expect(await drain(worker)).toHaveLength(3); // implement, verify, review
    expect((await taskOf(taskId)).status).toBe("awaiting_action_approval");
    return { run, worker };
  }

  test("plan approval, run-driven task states, action-bound publish and completion", async () => {
    const taskId = await task(["feature.txt"]);
    const ws = workspaces();
    const { run, worker } = await toCompletionApproval(taskId, ws);

    const head = step(await runOf(run.id), "implement").outputs.head_sha as string;
    const approval = await completionApproval(taskId);
    expect(approval.payload.effect).toEqual({
      kind: "publish_branch",
      repository_url: "https://example.test/o.git",
      branch: `hub/${taskId}`,
      head_sha: head,
      workflow_run_id: run.id,
    });
    expect(await worker.runOnce()).toBeNull(); // nothing publishes before a human approves
    expect(git(origin, "branch", "--list", `hub/${taskId}`)).toBe("");

    const approved = await call({
      method: "POST",
      url: `/api/v1/approvals/${approval.id}/approve`,
      headers: auth(tokens.owner, key("ok")),
      payload: { reason: "publish it" },
    });
    expect(approved.statusCode).toBe(200);
    expect(await drain(worker)).toHaveLength(1);

    expect(git(origin, "rev-parse", `refs/heads/hub/${taskId}`)).toBe(head);
    expect((await taskOf(taskId)).status).toBe("completed");
    const finished = await runOf(run.id);
    expect(finished.status).toBe("succeeded");
    expect(step(finished, "handoff").outputs.published).toMatchObject({ head_sha: head });

    const attempts = await db.pool.query(
      "SELECT outcome FROM execution_attempts a JOIN executions e ON e.id = a.execution_id WHERE e.workflow_run_id = $1",
      [run.id],
    );
    expect(attempts.rows.map((r) => r.outcome)).toEqual(Array(7).fill("succeeded"));
    await expect(db.pool.query("UPDATE execution_attempts SET reason = 'x'")).rejects.toThrow("immutable");
    const consumed = await db.pool.query("SELECT consumed_at FROM approval_requests WHERE id = $1", [
      approval.id,
    ]);
    expect(consumed.rows[0].consumed_at).not.toBeNull();
  });

  test("a branch that moved after approval is not published", async () => {
    const taskId = await task(["moved/"]);
    const ws = workspaces();
    const run = (await startRun(taskId)).json();
    const worker = makeWorker(ws, { implement: [writeFile("moved/x.txt")] });
    await drain(worker);
    await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/approve-plan`,
      headers: auth(tokens.owner, key("ap")),
      payload: {},
    });
    await drain(worker);
    const approval = await completionApproval(taskId);
    await call({
      method: "POST",
      url: `/api/v1/approvals/${approval.id}/approve`,
      headers: auth(tokens.owner, key("ok")),
      payload: {},
    });
    const baseSha = step(await runOf(run.id), "implement").outputs.base_sha as string;
    git(ws.mirrorPath(projectId), "update-ref", `refs/heads/hub/${taskId}`, baseSha);
    await drain(worker);
    const handoff = step(await runOf(run.id), "handoff");
    expect(handoff.status).toBe("failed");
    expect(handoff.termination_reason).toContain("not the approved");
    expect(git(origin, "branch", "--list", `hub/${taskId}`)).toBe("");
    expect((await taskOf(taskId)).status).toBe("awaiting_action_approval");
  });

  test("overlapping owner files block a parallel run; edits outside them fail the step", async () => {
    const first = await task(["shared/"]);
    expect((await startRun(first)).statusCode).toBe(201);
    const overlapping = await task(["shared/a.txt"]);
    const clash = await startRun(overlapping);
    expect(clash.statusCode).toBe(409);
    expect(clash.json().error.code).toBe("owner_files_conflict");
    const disjoint = await task(["elsewhere.txt"]);
    expect((await startRun(disjoint)).statusCode).toBe(201);
    // Clear both so the next scenario has the queue to itself.
    await db.pool.query(
      "UPDATE executions SET status = 'cancelled' WHERE task_id = ANY($1) AND status IN ('ready','pending','awaiting_approval')",
      [[first, disjoint]],
    );
    await db.pool.query("UPDATE workflow_runs SET status = 'cancelled' WHERE task_id = ANY($1)", [
      [first, disjoint],
    ]);

    const strayTask = await task(["allowed.txt"]);
    const run = (await startRun(strayTask)).json();
    const ws = workspaces();
    const worker = makeWorker(ws, { implement: [writeFile("allowed.txt"), writeFile("stray.txt")] });
    await drain(worker);
    await call({
      method: "POST",
      url: `/api/v1/tasks/${strayTask}/approve-plan`,
      headers: auth(tokens.owner, key("ap")),
      payload: {},
    });
    await drain(worker); // implement has max_attempts 2: both attempts fail the same way
    const implement = step(await runOf(run.id), "implement");
    expect(implement.status).toBe("failed");
    expect(implement.termination_reason).toContain("outside owner_files: stray.txt");
    const attempts = await db.pool.query(
      "SELECT attempt, outcome FROM execution_attempts WHERE execution_id = $1 ORDER BY attempt",
      [implement.id],
    );
    expect(attempts.rows).toEqual([
      { attempt: 1, outcome: "failed" },
      { attempt: 2, outcome: "failed" },
    ]);
    const quarantine = readdirSync(join(ws.mirrorPath(projectId), "..", "..", "quarantine"));
    expect(quarantine).toHaveLength(2);
    expect(git(ws.mirrorPath(projectId), "log", "--format=%s", `hub/${strayTask}`)).toBe("init");
  });
});
