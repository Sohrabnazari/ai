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

async function newTask(): Promise<{ projectId: string; taskId: string }> {
  const project = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(tokens.owner, key("p")),
    payload: { organization_id: "org_acme", name: `Runs ${n}` },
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

const startRun = (taskId: string, token = tokens.owner, idem = key("run")) =>
  call({
    method: "POST",
    url: `/api/v1/tasks/${taskId}/workflow-runs`,
    headers: auth(token, idem),
    payload: TEMPLATE,
  });

const claimWork = (lease_seconds = 60) =>
  call({
    method: "POST",
    url: "/api/v1/worker/claims",
    headers: auth(tokens.worker),
    payload: { worker_id: "wkr_test-1", providers: ["claude"], lease_seconds },
  });

const worker = (executionId: string, verb: string, lease: string, payload: unknown) =>
  call({
    method: "POST",
    url: `/api/v1/worker/executions/${executionId}/${verb}`,
    headers: { ...auth(tokens.worker), "lease-token": lease },
    payload,
  });

const succeed = (executionId: string, lease: string) =>
  worker(executionId, "complete", lease, { outcome: "succeeded", outputs: { ok: true } });

async function runOf(runId: string) {
  return (await call({ url: `/api/v1/workflow-runs/${runId}`, headers: auth(tokens.viewer) })).json();
}
const stepStatus = (run: { executions: { step_id: string; status: string }[] }) =>
  Object.fromEntries(run.executions.map((e) => [e.step_id, e.status]));

/** Drains every open run's ready steps so each test starts from an empty queue. */
async function drainQueue() {
  await db.pool.query(
    "UPDATE executions SET status = 'cancelled', finished_at = now() WHERE status IN ('ready','pending','awaiting_approval')",
  );
}

describe("workflow runs", () => {
  beforeEach(drainQueue);

  test("creates one execution per template step with only the root ready", async () => {
    const { taskId } = await newTask();
    const res = await startRun(taskId);
    expect(res.statusCode).toBe(201);
    const run = res.json();
    expect(run).toMatchObject({ status: "running", template_id: "feature-delivery", task_id: taskId });
    expect(stepStatus(run)).toEqual({
      intake: "ready",
      explore: "pending",
      plan: "pending",
      implement: "pending",
      verify: "pending",
      review: "pending",
      handoff: "pending",
    });
    expect(run.executions.every((e: Record<string, unknown>) => !("lease_token" in e))).toBe(true);
  });

  test("replays the same key, refuses a second active run and unknown templates", async () => {
    const { taskId } = await newTask();
    const idem = key("same");
    const first = await startRun(taskId, tokens.owner, idem);
    const replay = await startRun(taskId, tokens.owner, idem);
    expect(replay.headers["idempotent-replay"]).toBe("true");
    expect(replay.json().id).toBe(first.json().id);
    const second = await startRun(taskId);
    expect(second.statusCode).toBe(409);
    expect(second.json().error.code).toBe("run_active");
    const unknown = await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/workflow-runs`,
      headers: auth(tokens.owner, key("unk")),
      payload: { template_id: "feature-delivery", template_version: "9.9.9" },
    });
    expect(unknown.statusCode).toBe(422);
  });

  test("requires agent.dispatch and hides runs from outsiders", async () => {
    const { taskId } = await newTask();
    expect((await startRun(taskId, tokens.member)).statusCode).toBe(403);
    expect((await startRun(taskId, tokens.outsider)).statusCode).toBe(404);
    const run = (await startRun(taskId)).json();
    const hidden = await call({ url: `/api/v1/workflow-runs/${run.id}`, headers: auth(tokens.outsider) });
    expect(hidden.statusCode).toBe(404);
  });
});

describe("worker leases", () => {
  beforeEach(drainQueue);

  test("only service principals claim; an empty queue returns 204", async () => {
    const asUser = await call({
      method: "POST",
      url: "/api/v1/worker/claims",
      headers: auth(tokens.owner),
      payload: { worker_id: "wkr_test-1" },
    });
    expect(asUser.statusCode).toBe(403);
    expect((await claimWork()).statusCode).toBe(204);
  });

  test("walks the DAG, stops at the plan gate, and resumes after plan approval", async () => {
    const { taskId } = await newTask();
    const run = (await startRun(taskId)).json();

    for (const step of ["intake", "explore"]) {
      const claimed = await claimWork();
      expect(claimed.statusCode).toBe(201);
      const { execution, lease_token } = claimed.json();
      expect(execution).toMatchObject({
        step_id: step,
        status: "leased",
        attempt: 1,
        worker_id: "wkr_test-1",
      });
      expect((await succeed(execution.id, lease_token)).json().status).toBe("succeeded");
    }
    const planClaim = (await claimWork()).json();
    expect(planClaim.execution.step_id).toBe("plan");
    await succeed(planClaim.execution.id, planClaim.lease_token);

    expect(stepStatus(await runOf(run.id)).implement).toBe("awaiting_approval");
    expect((await claimWork()).statusCode).toBe(204);

    for (const action of ["start_preparation", "begin_exploration", "submit_plan"]) {
      await call({
        method: "POST",
        url: `/api/v1/tasks/${taskId}/transitions`,
        headers: auth(tokens.agent, key("tr")),
        payload: { action },
      });
    }
    const approved = await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/approve-plan`,
      headers: auth(tokens.owner, key("ap")),
      payload: { reason: "ok" },
    });
    expect(approved.json().status).toBe("implementing");
    expect(stepStatus(await runOf(run.id)).implement).toBe("ready");

    for (const step of ["implement", "verify", "review"]) {
      const claimed = (await claimWork()).json();
      expect(claimed.execution.step_id).toBe(step);
      await succeed(claimed.execution.id, claimed.lease_token);
    }
    // handoff is action-bound: it waits for the H4 orchestrator's approval, never auto-runs.
    const after = await runOf(run.id);
    expect(stepStatus(after).handoff).toBe("awaiting_approval");
    expect(after.status).toBe("running");
  });

  test("concurrent claims never hand one execution to two workers", async () => {
    const { taskId } = await newTask();
    await startRun(taskId);
    const results = await Promise.all(Array.from({ length: 8 }, () => claimWork()));
    expect(results.map((r) => r.statusCode).sort()).toEqual([201, 204, 204, 204, 204, 204, 204, 204]);
  });

  test("heartbeat, events and completion all require the live lease token", async () => {
    const { taskId } = await newTask();
    await startRun(taskId);
    const { execution, lease_token } = (await claimWork()).json();

    const beat = await worker(execution.id, "heartbeat", lease_token, { lease_seconds: 120 });
    expect(beat.statusCode).toBe(200);
    expect(beat.json().cancel_requested).toBe(false);
    expect((await worker(execution.id, "heartbeat", "x".repeat(32), {})).json().error.code).toBe(
      "lease_lost",
    );

    const events = {
      events: [
        { sequence: 1, event_type: "step.started", payload: {}, occurred_at: new Date().toISOString() },
        {
          sequence: 2,
          event_type: "tool.call",
          payload: { tool: "rg" },
          occurred_at: new Date().toISOString(),
        },
      ],
    };
    expect((await worker(execution.id, "events", lease_token, events)).json()).toEqual({ stored: 2 });
    expect((await worker(execution.id, "events", lease_token, events)).json()).toEqual({ stored: 0 });

    const listed = await call({
      url: `/api/v1/executions/${execution.id}/events?after=1`,
      headers: auth(tokens.viewer),
    });
    expect(listed.json().items.map((e: { event_type: string }) => e.event_type)).toEqual(["tool.call"]);

    const sse = await fetch(
      `http://127.0.0.1:${(server.server.address() as { port: number }).port}/api/v1/executions/${execution.id}/events`,
      { headers: { ...auth(tokens.viewer), accept: "text/event-stream", "last-event-id": "1" } },
    );
    expect(sse.headers.get("content-type")).toContain("text/event-stream");
    const text = await sse.text();
    expect(text).toContain("id: 2\nevent: tool.call\n");
    expect(text).not.toContain("id: 1\n");

    await succeed(execution.id, lease_token);
    expect((await succeed(execution.id, lease_token)).json().error.code).toBe("lease_lost");
  });

  test("a failed attempt is retried until max_attempts, then fails the run", async () => {
    const { taskId } = await newTask();
    const run = (await startRun(taskId)).json();
    // intake has max_attempts 1 in the template.
    const { execution, lease_token } = (await claimWork()).json();
    const failed = await worker(execution.id, "complete", lease_token, { outcome: "failed", reason: "boom" });
    expect(failed.json().status).toBe("failed");
    const after = await runOf(run.id);
    expect(after.status).toBe("failed");
    expect(stepStatus(after).explore).toBe("cancelled");
  });

  test("expired leases are requeued while attempts remain, then time out", async () => {
    const { taskId } = await newTask();
    const run = (await startRun(taskId)).json();
    await db.pool.query("UPDATE executions SET max_attempts = 2 WHERE workflow_run_id = $1", [run.id]);
    const first = (await claimWork(15)).json();
    await db.pool.query(
      "UPDATE executions SET lease_expires_at = now() - interval '1 second' WHERE id = $1",
      [first.execution.id],
    );
    const second = (await claimWork(15)).json();
    expect(second.execution).toMatchObject({ id: first.execution.id, attempt: 2 });
    expect((await succeed(first.execution.id, first.lease_token)).json().error.code).toBe("lease_lost");

    await db.pool.query(
      "UPDATE executions SET lease_expires_at = now() - interval '1 second' WHERE id = $1",
      [first.execution.id],
    );
    expect((await claimWork()).statusCode).toBe(204);
    const after = await runOf(run.id);
    expect(stepStatus(after).intake).toBe("timed_out");
    expect(after.status).toBe("failed");
  });

  test("cancel stops queued work at once and asks leased work to stop", async () => {
    const { taskId } = await newTask();
    const run = (await startRun(taskId)).json();
    const { execution, lease_token } = (await claimWork()).json();
    const cancel = (id: string) =>
      call({
        method: "POST",
        url: `/api/v1/executions/${id}/cancel`,
        headers: auth(tokens.owner, key("c")),
        payload: {},
      });
    expect((await worker(execution.id, "complete", lease_token, { outcome: "cancelled" })).statusCode).toBe(
      409,
    );

    const requested = await cancel(execution.id);
    expect(requested.json()).toMatchObject({ status: "leased", cancel_requested: true });
    expect((await worker(execution.id, "heartbeat", lease_token, {})).json().cancel_requested).toBe(true);
    const stopped = await worker(execution.id, "complete", lease_token, { outcome: "cancelled" });
    expect(stopped.json().status).toBe("cancelled");
    const after = await runOf(run.id);
    expect(after.status).toBe("cancelled");
    expect(Object.values(stepStatus(after)).every((s) => s === "cancelled")).toBe(true);
    expect((await cancel(execution.id)).statusCode).toBe(409);

    const audits = await db.pool.query(
      "SELECT action FROM audit_events WHERE target_id = $1 AND action = 'execution.cancel'",
      [execution.id],
    );
    expect(audits.rowCount).toBe(1);
  });
});
