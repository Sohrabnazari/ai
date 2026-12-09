import pg from "pg";
import { migrate } from "../src/db/migrate.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

let db: TestDb;
let server: ReturnType<typeof appFor>;
let call: Awaited<ReturnType<typeof listen>>;

const projectBody = {
  organization_id: "org_acme",
  name: "Fixture",
  repository_url: "https://example.invalid/r.git",
};
const taskBody = {
  title: "Add login form",
  requested_outcome: "Users can sign in",
  priority: "high",
  acceptance_criteria: [{ id: "ac1", description: "form validates" }],
  execution_policy: { autonomy: "supervised", write_mode: "worktree", timeout_seconds: 600 },
};

async function createProject(key = `proj-${Math.random()}`) {
  const res = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(tokens.owner, key),
    payload: projectBody,
  });
  expect(res.statusCode).toBe(201);
  return res.json() as { id: string };
}

async function createTask(projectId: string) {
  const res = await call({
    method: "POST",
    url: `/api/v1/projects/${projectId}/tasks`,
    headers: auth(tokens.member, `task-${Math.random()}`),
    payload: taskBody,
  });
  expect(res.statusCode).toBe(201);
  return res.json() as { id: string; status: string; version: number };
}

async function act(
  taskId: string,
  action: string,
  token = tokens.agent,
  extra: Record<string, unknown> = {},
) {
  return call({
    method: "POST",
    url: `/api/v1/tasks/${taskId}/transitions`,
    headers: auth(token, `tr-${Math.random()}`),
    payload: { action, ...extra },
  });
}

beforeAll(async () => {
  db = await createTestDb();
  server = appFor(db.pool);
  call = await listen(server);
});
afterAll(async () => {
  await server.close();
  await db.drop();
});

describe("health", () => {
  it("is live and ready after migrations", async () => {
    expect((await call("/healthz")).json()).toEqual({ status: "ok" });
    expect((await call("/readyz")).json()).toEqual({ status: "ready" });
  });
});

describe("authentication and authorization", () => {
  it("rejects missing or bad credentials", async () => {
    expect((await call("/api/v1/projects")).statusCode).toBe(401);
    expect((await call({ url: "/api/v1/projects", headers: auth("nope".repeat(10)) })).statusCode).toBe(401);
  });

  it("only lets project.create holders create projects", async () => {
    const res = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.member, "member-create-1"),
      payload: projectBody,
    });
    expect(res.statusCode).toBe(403);
  });

  it("hides projects from non-members with 404 and from lists", async () => {
    const project = await createProject();
    const outsider = await call({ url: `/api/v1/projects/${project.id}`, headers: auth(tokens.outsider) });
    expect(outsider.statusCode).toBe(404);
    const list = await call({ url: "/api/v1/projects", headers: auth(tokens.outsider) });
    expect(list.json().items).toEqual([]);
  });

  it("project-scoped role overrides the organization role", async () => {
    const project = await createProject();
    await db.pool.query(
      "INSERT INTO project_memberships (project_id, user_id, role) VALUES ($1, 'usr_viewer', 'member')",
      [project.id],
    );
    const res = await call({
      method: "POST",
      url: `/api/v1/projects/${project.id}/tasks`,
      headers: auth(tokens.viewer, "viewer-task-1"),
      payload: taskBody,
    });
    expect(res.statusCode).toBe(201);
  });

  it("viewers cannot write", async () => {
    const project = await createProject();
    const res = await call({
      method: "POST",
      url: `/api/v1/projects/${project.id}/tasks`,
      headers: auth(tokens.viewer, "viewer-task-2"),
      payload: taskBody,
    });
    expect(res.statusCode).toBe(403);
  });
});

describe("idempotency", () => {
  it("requires a key on key_required operations", async () => {
    const res = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner),
      payload: projectBody,
    });
    expect(res.statusCode).toBe(400);
    expect(res.json().error.code).toBe("idempotency_key_required");
  });

  it("replays the same response for the same key and body", async () => {
    const first = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, "same-key-1"),
      payload: projectBody,
    });
    const second = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, "same-key-1"),
      payload: projectBody,
    });
    expect(second.statusCode).toBe(201);
    expect(second.headers["idempotent-replay"]).toBe("true");
    expect(second.json().id).toBe(first.json().id);
    const { rows } = await db.pool.query("SELECT count(*)::int AS n FROM projects WHERE id = $1", [
      first.json().id,
    ]);
    expect(rows[0].n).toBe(1);
  });

  it("rejects the same key with a different body", async () => {
    await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, "same-key-2"),
      payload: projectBody,
    });
    const res = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, "same-key-2"),
      payload: { ...projectBody, name: "Other" },
    });
    expect(res.statusCode).toBe(422);
  });

  it("creates exactly one row under concurrent retries", async () => {
    const results = await Promise.all(
      Array.from({ length: 8 }, () =>
        call({
          method: "POST",
          url: "/api/v1/projects",
          headers: auth(tokens.owner, "race-key-1"),
          payload: projectBody,
        }),
      ),
    );
    const ids = new Set(results.map((r) => r.json().id));
    expect(results.every((r) => r.statusCode === 201)).toBe(true);
    expect(ids.size).toBe(1);
  });
});

describe("task lifecycle", () => {
  it("walks the kit state machine with an approval gate", async () => {
    const project = await createProject();
    const task = await createTask(project.id);
    expect(task.status).toBe("queued");
    for (const action of ["start_preparation", "begin_exploration", "submit_plan"]) {
      expect((await act(task.id, action)).statusCode).toBe(200);
    }
    const byAgent = await act(task.id, "approve_plan", tokens.agent, { approval_id: "apr_1" });
    expect(byAgent.json().error.code).toBe("approval_required");
    const byMember = await act(task.id, "approve_plan", tokens.member, { approval_id: "apr_1" });
    expect(byMember.statusCode).toBe(403);
    const noApprovalId = await act(task.id, "approve_plan", tokens.owner);
    expect(noApprovalId.statusCode).toBe(403);
    const approved = await call({
      method: "POST",
      url: `/api/v1/tasks/${task.id}/approve-plan`,
      headers: auth(tokens.owner, "approve-1"),
      payload: { approval_id: "apr_1" },
    });
    expect(approved.statusCode).toBe(200);
    expect(approved.json().status).toBe("implementing");

    const detail = await call({ url: `/api/v1/tasks/${task.id}`, headers: auth(tokens.viewer) });
    expect(detail.json().transitions.map((t: { action: string }) => t.action)).toEqual([
      "start_preparation",
      "begin_exploration",
      "submit_plan",
      "approve_plan",
    ]);
    const audits = await db.pool.query(
      "SELECT action, decision FROM audit_events WHERE target_id = $1 ORDER BY seq",
      [task.id],
    );
    expect(audits.rows.at(-1)).toEqual({ action: "task.transition.approve_plan", decision: "approval" });
  });

  it("rejects invalid and post-terminal actions", async () => {
    const project = await createProject();
    const task = await createTask(project.id);
    expect((await act(task.id, "submit_plan")).json().error.code).toBe("invalid_transition");
    expect((await act(task.id, "cancel")).statusCode).toBe(200);
    expect((await act(task.id, "start_preparation")).json().error.code).toBe("terminal_state");
  });

  it("does not allow status changes through PATCH", async () => {
    const project = await createProject();
    const task = await createTask(project.id);
    const res = await call({
      method: "PATCH",
      url: `/api/v1/tasks/${task.id}`,
      headers: auth(tokens.member),
      payload: { version: task.version, status: "completed" },
    });
    expect(res.statusCode).toBe(400);
  });

  it("serializes concurrent transitions: one wins, the other conflicts", async () => {
    const project = await createProject();
    const task = await createTask(project.id);
    const results = await Promise.all([
      act(task.id, "start_preparation", tokens.agent, { expected_version: 1 }),
      act(task.id, "cancel", tokens.agent, { expected_version: 1 }),
    ]);
    expect(results.map((r) => r.statusCode).sort()).toEqual([200, 409]);
  });

  it("rejects dependency cycles and cross-project dependencies", async () => {
    const project = await createProject();
    const a = await createTask(project.id);
    const b = await createTask(project.id);
    const dep = (from: string, to: string[], key: string) =>
      call({
        method: "POST",
        url: `/api/v1/tasks/${from}/dependencies`,
        headers: auth(tokens.member, key),
        payload: { depends_on: to },
      });
    const first = await dep(a.id, [b.id], "dep-key-ab");
    expect(first.json()).toMatchObject({ depends_on: [b.id] });
    expect((await dep(b.id, [a.id], "dep-key-ba")).json().error.code).toBe("dependency_cycle");
    const other = await createTask((await createProject()).id);
    expect((await dep(a.id, [other.id], "dep-key-x")).json().error.code).toBe("invalid_dependency");
  });
});

describe("durability", () => {
  it("keeps audit events append-only at the database level", async () => {
    await expect(db.pool.query("UPDATE audit_events SET action = 'x'")).rejects.toThrow(/append-only/);
    await expect(db.pool.query("DELETE FROM audit_events")).rejects.toThrow(/append-only/);
  });

  it("survives an API restart with state intact", async () => {
    const project = await createProject();
    const task = await createTask(project.id);
    await act(task.id, "start_preparation");
    const restartedPool = new pg.Pool({ connectionString: db.url });
    const restarted = appFor(restartedPool);
    const restartedCall = await listen(restarted);
    const res = await restartedCall({ url: `/api/v1/tasks/${task.id}`, headers: auth(tokens.viewer) });
    expect(res.json().status).toBe("preparing");
    await restarted.close();
    await restartedPool.end();
  });

  it("re-running migrations is a no-op and edited migrations are refused", async () => {
    expect(await migrate(db.pool)).toEqual([]);
    await db.pool.query("UPDATE schema_migrations SET checksum = 'tampered' WHERE id = 1");
    await expect(migrate(db.pool)).rejects.toThrow(/changed after it was applied/);
  });
});
