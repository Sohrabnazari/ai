import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

let db: TestDb;
let server: ReturnType<typeof appFor>;
let call: Awaited<ReturnType<typeof listen>>;
let n = 0;
const key = (label: string) => `${label}-${++n}-idempotency`;

beforeAll(async () => {
  db = await createTestDb();
  server = appFor(db.pool);
  call = await listen(server);
});
afterAll(async () => {
  await server.close();
  await db.drop();
});

async function taskAwaitingPlanApproval(submitter = tokens.agent) {
  const project = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(tokens.owner, key("p")),
    payload: { organization_id: "org_acme", name: "Approvals" },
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
  const id = task.json().id as string;
  for (const action of ["start_preparation", "begin_exploration", "submit_plan"]) {
    const res = await act(id, action, submitter);
    expect(res.statusCode).toBe(200);
  }
  const list = await call({
    url: `/api/v1/approvals?project_id=${project.json().id}`,
    headers: auth(tokens.viewer),
  });
  const approval = list.json().items.find((a: { task_id: string }) => a.task_id === id);
  return { taskId: id, approval };
}

function act(taskId: string, action: string, token = tokens.agent, extra: Record<string, unknown> = {}) {
  return call({
    method: "POST",
    url: `/api/v1/tasks/${taskId}/transitions`,
    headers: auth(token, key("tr")),
    payload: { action, ...extra },
  });
}

const decide = (id: string, verb: "approve" | "reject", token = tokens.owner) =>
  call({
    method: "POST",
    url: `/api/v1/approvals/${id}/${verb}`,
    headers: auth(token, key(verb)),
    payload: {},
  });

it("opens a pending approval bound to the task version when the plan is submitted", async () => {
  const { approval } = await taskAwaitingPlanApproval();
  expect(approval).toMatchObject({ capability: "approve_plan", state: "pending", requester: "agt_worker" });
  expect(approval.payload_hash).toMatch(/^sha256:[a-f0-9]{64}$/);
});

it("lets an agent apply an approval a human granted, exactly once", async () => {
  const { taskId, approval } = await taskAwaitingPlanApproval();
  expect((await decide(approval.id, "approve")).json().state).toBe("approved");
  const applied = await act(taskId, "approve_plan", tokens.agent, { approval_id: approval.id });
  expect(applied.statusCode).toBe(200);
  expect(applied.json().status).toBe("implementing");
  const again = await db.pool.query("SELECT consumed_at FROM approval_requests WHERE id = $1", [approval.id]);
  expect(again.rows[0].consumed_at).not.toBeNull();
});

it("refuses non-approvers, agents and self-approval, and audits each refusal", async () => {
  const { approval } = await taskAwaitingPlanApproval();
  expect((await decide(approval.id, "approve", tokens.member)).statusCode).toBe(403);
  expect((await decide(approval.id, "approve", tokens.agent)).statusCode).toBe(403);
  const own = await taskAwaitingPlanApproval(tokens.owner);
  const self = await decide(own.approval.id, "approve", tokens.owner);
  expect(self.json().error.code).toBe("self_approval");
  const denials = await db.pool.query(
    "SELECT count(*)::int AS n FROM audit_events WHERE decision = 'deny' AND target_id IN ($1, $2)",
    [approval.id, own.approval.id],
  );
  expect(denials.rows[0].n).toBe(3);
});

it("invalidates an approval when the task changes after it was granted", async () => {
  const { taskId, approval } = await taskAwaitingPlanApproval();
  await decide(approval.id, "approve");
  const current = await call({ url: `/api/v1/tasks/${taskId}`, headers: auth(tokens.viewer) });
  const patched = await call({
    method: "PATCH",
    url: `/api/v1/tasks/${taskId}`,
    headers: auth(tokens.member),
    payload: { version: current.json().version, title: "Changed after approval" },
  });
  expect(patched.statusCode).toBe(200);
  const stale = await act(taskId, "approve_plan", tokens.agent, { approval_id: approval.id });
  expect(stale.statusCode).toBe(403);
  expect(stale.json().error.message).toMatch(/invalidated/);
  const fresh = await call({ url: "/api/v1/approvals", headers: auth(tokens.viewer) });
  expect(
    fresh
      .json()
      .items.some((a: { task_id: string; id: string }) => a.task_id === taskId && a.id !== approval.id),
  ).toBe(true);
});

it("a rejected approval cannot be applied", async () => {
  const { taskId, approval } = await taskAwaitingPlanApproval();
  expect((await decide(approval.id, "reject")).json().state).toBe("denied");
  expect((await decide(approval.id, "approve")).json().error.code).toBe("approval_closed");
  expect((await act(taskId, "approve_plan", tokens.agent, { approval_id: approval.id })).statusCode).toBe(
    403,
  );
});

it("hides approvals of projects the caller cannot see", async () => {
  await taskAwaitingPlanApproval();
  const res = await call({ url: "/api/v1/approvals", headers: auth(tokens.outsider) });
  expect(res.json().items).toEqual([]);
});
