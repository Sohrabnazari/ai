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
  await db.pool.query(
    "UPDATE executions SET status = 'cancelled', finished_at = now() WHERE status IN ('ready','pending','awaiting_approval')",
  );
  await db.pool.query(
    "UPDATE workflow_runs SET status = 'cancelled', finished_at = now() WHERE status = 'running'",
  );
});

async function newTask(): Promise<{ projectId: string; taskId: string }> {
  const project = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(tokens.owner, key("p")),
    payload: { organization_id: "org_acme", name: `Resume ${n}` },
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

const startRun = async (taskId: string) =>
  (
    await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/workflow-runs`,
      headers: auth(tokens.owner, key("run")),
      payload: TEMPLATE,
    })
  ).json();
async function claim(step: string) {
  const claimed = await call({
    method: "POST",
    url: "/api/v1/worker/claims",
    headers: auth(tokens.worker),
    payload: { worker_id: "wkr_resume-1", providers: [], lease_seconds: 60 },
  });
  expect(claimed.statusCode).toBe(201);
  const body = claimed.json();
  expect(body.execution.step_id).toBe(step);
  return body as { execution: { id: string; attempt: number }; lease_token: string };
}
const finish = (
  c: { execution: { id: string }; lease_token: string },
  outcome: string,
  outputs: unknown = { ok: true },
) =>
  call({
    method: "POST",
    url: `/api/v1/worker/executions/${c.execution.id}/complete`,
    headers: { ...auth(tokens.worker), "lease-token": c.lease_token },
    payload: outcome === "failed" ? { outcome, reason: "boom" } : { outcome, outputs },
  });
const runOf = async (runId: string) =>
  (await call({ url: `/api/v1/workflow-runs/${runId}`, headers: auth(tokens.viewer) })).json();
const steps = (run: { executions: { step_id: string; status: string }[] }) =>
  Object.fromEntries(run.executions.map((e) => [e.step_id, e.status]));
const resume = (executionId: string, token = tokens.owner) =>
  call({
    method: "POST",
    url: `/api/v1/executions/${executionId}/resume`,
    headers: auth(token, key("res")),
    payload: {},
  });
const verify = (executionId: string, verification_id: string, token = tokens.owner) =>
  call({
    method: "POST",
    url: `/api/v1/executions/${executionId}/verify`,
    headers: auth(token, key("ver")),
    payload: { verification_id },
  });

test("resume gives a failed step another attempt and reopens its run", async () => {
  const { taskId } = await newTask();
  const run = await startRun(taskId);
  const intake = await claim("intake");
  expect((await resume(intake.execution.id)).json().error.code).toBe("not_resumable");
  await finish(intake, "failed"); // intake allows one attempt
  const failed = await runOf(run.id);
  expect(failed.status).toBe("failed");
  expect(steps(failed)).toMatchObject({ intake: "failed", explore: "cancelled", handoff: "cancelled" });

  expect((await resume(intake.execution.id, tokens.member)).statusCode).toBe(403);
  const resumed = await resume(intake.execution.id);
  expect(resumed.statusCode).toBe(200);
  expect(resumed.json()).toMatchObject({ status: "ready", attempt: 1, max_attempts: 2 });
  const reopened = await runOf(run.id);
  expect(reopened.status).toBe("running");
  expect(steps(reopened)).toMatchObject({ intake: "ready", explore: "pending", handoff: "pending" });

  const second = await claim("intake");
  expect(second.execution.attempt).toBe(2);
  await finish(second, "succeeded");
  expect(steps(await runOf(run.id)).explore).toBe("ready");
  const { rows } = await db.pool.query(
    "SELECT action FROM audit_events WHERE target_id = $1 AND action = 'execution.resume'",
    [intake.execution.id],
  );
  expect(rows).toHaveLength(1);
});

test("resume refuses when the task already has another running run, or policy denies dispatch", async () => {
  const { projectId, taskId } = await newTask();
  await startRun(taskId);
  const intake = await claim("intake");
  await finish(intake, "failed");
  expect((await startRun(taskId)).status).toBe("running");
  expect((await resume(intake.execution.id)).json().error.code).toBe("run_active");

  await db.pool.query(
    "UPDATE workflow_runs SET status = 'cancelled', finished_at = now() WHERE task_id = $1 AND status = 'running'",
    [taskId],
  );
  await call({
    method: "PATCH",
    url: `/api/v1/projects/${projectId}/execution-config`,
    headers: auth(tokens.owner),
    payload: { version: 0, operating_mode: "monitoring" },
  });
  expect((await resume(intake.execution.id)).json().error.code).toBe("policy_denied");
});

test("verify re-runs a failed verification of the exact implementation output", async () => {
  const { taskId } = await newTask();
  const run = await startRun(taskId);
  for (const step of ["intake", "explore", "plan"]) await finish(await claim(step), "succeeded");
  for (const action of ["start_preparation", "begin_exploration", "submit_plan"]) {
    await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/transitions`,
      headers: auth(tokens.agent, key("tr")),
      payload: { action },
    });
  }
  await call({
    method: "POST",
    url: `/api/v1/tasks/${taskId}/approve-plan`,
    headers: auth(tokens.owner, key("ap")),
    payload: { reason: "ok" },
  });
  const plan = (await runOf(run.id)).executions.find((e: { step_id: string }) => e.step_id === "plan");
  const implement = await claim("implement");
  await finish(implement, "succeeded", { branch: `hub/${taskId}`, head_sha: "a".repeat(40) });
  await finish(await claim("verify"), "failed");
  expect(steps(await runOf(run.id))).toMatchObject({ verify: "failed", review: "cancelled" });

  expect((await verify(plan.id, "verify")).json().error.code).toBe("nothing_to_verify");
  expect((await verify(implement.execution.id, "review")).statusCode).toBe(404);
  expect((await verify(implement.execution.id, "verify", tokens.member)).statusCode).toBe(403);
  const requested = await verify(implement.execution.id, "verify");
  expect(requested.statusCode).toBe(202);
  expect(requested.json()).toMatchObject({ step_id: "verify", status: "ready" });
  const again = await claim("verify");
  expect(again.execution.attempt).toBe(2);
  await finish(again, "succeeded");
  expect((await verify(implement.execution.id, "verify")).json().error.code).toBe("already_verified");
  const { rows } = await db.pool.query(
    "SELECT payload FROM audit_events WHERE action = 'execution.verify' AND project_id = (SELECT project_id FROM tasks WHERE id = $1)",
    [taskId],
  );
  expect(rows[0].payload).toMatchObject({
    verified_execution_id: implement.execution.id,
    head_sha: "a".repeat(40),
  });
});
