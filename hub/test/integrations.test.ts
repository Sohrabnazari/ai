import { StaticTokenAuthenticator } from "../src/auth/authenticator.js";
import {
  nextSessionStatus,
  openSecret,
  redact,
  sealSecret,
  sign,
  verifySignature,
} from "../src/domain/integrations.js";
import { buildApp } from "../src/http/app.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

let db: TestDb;
let server: ReturnType<typeof appFor>;
let call: Awaited<ReturnType<typeof listen>>;
let base: string;
let n = 0;
const key = (label: string) => `${label}-${++n}-idempotency`;

beforeAll(async () => {
  db = await createTestDb();
  server = appFor(db.pool);
  call = await listen(server);
  base = `http://127.0.0.1:${(server.server.address() as { port: number }).port}`;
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
    payload: { organization_id: "org_acme", name: `Integrations ${n}` },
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

const connect = (payload: Record<string, unknown>, token = tokens.owner, idem = key("conn")) =>
  call({
    method: "POST",
    url: "/api/v1/integrations/connections",
    headers: auth(token, idem),
    payload: {
      organization_id: "org_acme",
      integration_type: "ide_extension",
      provider_id: "claude-code",
      external_account_ref: "acct-1",
      ...payload,
    },
  });

const register = (payload: Record<string, unknown>, token = tokens.owner) =>
  call({ method: "POST", url: "/api/v1/integrations/sessions", headers: auth(token, key("ses")), payload });

/** Sends a signed event the way an external integration would: HMAC over the exact bytes sent. */
async function send(
  secret: string | Buffer,
  event: Record<string, unknown>,
  opts: { timestamp?: number; raw?: string } = {},
) {
  const raw = opts.raw ?? JSON.stringify(event);
  const timestamp = String(opts.timestamp ?? Math.floor(Date.now() / 1000));
  const signingKey = typeof secret === "string" ? Buffer.from(secret, "base64url") : secret;
  const response = await fetch(`${base}/api/v1/integrations/events`, {
    method: "POST",
    headers: {
      "content-type": "application/json",
      "x-hub-timestamp": timestamp,
      "x-hub-signature": sign(signingKey, timestamp, raw),
    },
    body: raw,
  });
  return { statusCode: response.status, body: await response.json() };
}

const event = (connectionId: string, id: string, type: string, extra: Record<string, unknown> = {}) => ({
  connection_id: connectionId,
  external_event_id: id,
  event_type: type,
  occurred_at: new Date().toISOString(),
  ...extra,
});

describe("integration primitives", () => {
  test("sealed secrets only open for the connection they were sealed for", () => {
    const k = Buffer.alloc(32, 1);
    const sealed = sealSecret(k, "conn_aaaaaaaa", Buffer.from("s3cret"));
    expect(openSecret(k, "conn_aaaaaaaa", sealed).toString()).toBe("s3cret");
    expect(() => openSecret(k, "conn_bbbbbbbb", sealed)).toThrow();
  });

  test("signatures are checked in constant time inside a five-minute window", () => {
    const secret = Buffer.from("k");
    const now = Date.now();
    const ts = String(Math.floor(now / 1000));
    expect(verifySignature(secret, ts, sign(secret, ts, "{}"), "{}", now)).toBe("ok");
    expect(verifySignature(secret, ts, sign(secret, ts, "{}"), "{ }", now)).toBe("mismatch");
    expect(verifySignature(secret, ts, sign(secret, ts, "{}"), "{}", now + 301_000)).toBe("stale");
    expect(verifySignature(secret, undefined, "v1=00", "{}", now)).toBe("missing");
  });

  test("payload redaction and terminal states", () => {
    expect(redact({ msg: "ok", api_key: "sk-1", nested: [{ Authorization: "Bearer x" }] })).toEqual({
      msg: "ok",
      api_key: "[redacted]",
      nested: [{ Authorization: "[redacted]" }],
    });
    expect(nextSessionStatus("registered", "execution.progress")).toBe("running");
    expect(nextSessionStatus("running", "execution.completed")).toBe("succeeded");
    expect(nextSessionStatus("succeeded", "execution.failed")).toBeNull();
    expect(nextSessionStatus("running", "execution.progress")).toBeNull();
  });
});

describe("connections", () => {
  test("only integration managers connect; the secret is shown once and never stored in the clear", async () => {
    expect((await connect({}, tokens.member)).statusCode).toBe(403);
    expect((await connect({ credential_ref: "ghp_rawtoken" })).statusCode).toBe(400);
    const idem = key("conn-once");
    const created = await connect(
      { credential_ref: "vault://kv/ide", capabilities: { cancel: true } },
      tokens.owner,
      idem,
    );
    expect(created.statusCode).toBe(201);
    const body = created.json();
    expect(body).toMatchObject({
      status: "active",
      credential_ref: "vault://kv/ide",
      capabilities: { cancel: true, start: false },
    });
    expect(body.signing_secret).toMatch(/^[A-Za-z0-9_-]{43}$/);

    const replay = await connect(
      { credential_ref: "vault://kv/ide", capabilities: { cancel: true } },
      tokens.owner,
      idem,
    );
    expect(replay.headers["idempotent-replay"]).toBe("true");
    expect(replay.json().id).toBe(body.id);
    expect(replay.json().signing_secret).toBeNull();

    const stored = await db.pool.query(
      "SELECT encode(signing_secret, 'base64') AS s FROM integration_connections WHERE id = $1",
      [body.id],
    );
    expect(stored.rows[0].s).not.toContain(body.signing_secret);
    const leaked = await db.pool.query(
      "SELECT count(*)::int AS n FROM idempotency_keys WHERE response::text LIKE $1",
      [`%${body.signing_secret}%`],
    );
    expect(leaked.rows[0].n).toBe(0);

    const list = (
      await call({
        url: "/api/v1/integrations/connections?organization_id=org_acme",
        headers: auth(tokens.viewer),
      })
    ).json();
    expect(list.connections.map((c: { id: string }) => c.id)).toContain(body.id);
    expect(JSON.stringify(list)).not.toContain("signing_secret");
    expect(
      (
        await call({
          url: "/api/v1/integrations/connections?organization_id=org_acme",
          headers: auth(tokens.outsider),
        })
      ).statusCode,
    ).toBe(404);
    expect(
      (await call({ url: "/api/v1/integrations", headers: auth(tokens.viewer) })).json()
        .hub_external_controls,
    ).toEqual([]);
  });

  test("without an integration key the Hub refuses to create connections", async () => {
    const bare = buildApp({
      pool: db.pool,
      authenticator: new StaticTokenAuthenticator(
        { [tokens.owner]: { id: "usr_owner", type: "user" } },
        "test",
      ),
    });
    const bareCall = await listen(bare);
    const refused = await bareCall({
      method: "POST",
      url: "/api/v1/integrations/connections",
      headers: auth(tokens.owner, key("bare")),
      payload: {
        organization_id: "org_acme",
        integration_type: "webhook",
        provider_id: "github",
        external_account_ref: "x",
      },
    });
    expect(refused.statusCode).toBe(503);
    await bare.close();
  });
});

describe("sessions and signed events", () => {
  test("an observed session follows its events, ignores replays and never moves back from a terminal state", async () => {
    const { projectId, taskId } = await newTask();
    const connection = (
      await connect({ project_id: projectId, capabilities: { cancel: true, resume: true } })
    ).json();
    const secret = connection.signing_secret as string;

    expect(
      (await register({ connection_id: connection.id, task_id: taskId, control_mode: "managed" })).json()
        .error.code,
    ).toBe("managed_via_workflow_runs");
    expect(
      (
        await register(
          { connection_id: connection.id, task_id: taskId, control_mode: "observed" },
          tokens.member,
        )
      ).statusCode,
    ).toBe(403);
    const session = await register({
      connection_id: connection.id,
      task_id: taskId,
      control_mode: "attached",
      external_session_id: "s-1",
    });
    expect(session.statusCode).toBe(201);
    // The adapter claims cancel/resume, but the Hub has no external control channel yet.
    expect(session.json()).toMatchObject({ controls: [], status: "registered", operating_mode: "hybrid" });
    expect(
      (
        await register({
          connection_id: connection.id,
          task_id: taskId,
          control_mode: "observed",
          external_session_id: "s-1",
        })
      ).json().error.code,
    ).toBe("session_exists");

    const progress = await send(
      secret,
      event(connection.id, "e1", "execution.progress", {
        external_session_id: "s-1",
        sequence: 1,
        payload: { msg: "tests", token: "abc" },
      }),
    );
    expect(progress).toMatchObject({
      statusCode: 202,
      body: { applied: true, session_status: "running", duplicate: false },
    });
    const replayed = await send(
      secret,
      event(connection.id, "e1", "execution.progress", { external_session_id: "s-1", sequence: 1 }),
    );
    expect(replayed).toMatchObject({ statusCode: 200, body: { duplicate: true, applied: false } });

    const done = await send(
      secret,
      event(connection.id, "e2", "execution.completed", { external_session_id: "s-1", sequence: 3 }),
    );
    expect(done.body).toMatchObject({ applied: true, session_status: "succeeded" });
    const late = await send(
      secret,
      event(connection.id, "e3", "execution.failed", { external_session_id: "s-1", sequence: 2 }),
    );
    expect(late).toMatchObject({ statusCode: 202, body: { applied: false, session_status: "succeeded" } });

    const { rows } = await db.pool.query(
      "SELECT external_event_id, applied, payload FROM integration_events WHERE connection_id = $1 ORDER BY external_event_id",
      [connection.id],
    );
    expect(rows.map((r) => `${r.external_event_id}:${r.applied}`)).toEqual([
      "e1:true",
      "e2:true",
      "e3:false",
    ]);
    expect(rows[0].payload).toEqual({ msg: "tests", token: "[redacted]" });
    const sessionRow = await db.pool.query(
      "SELECT status, last_sequence::int AS seq, termination_reason FROM integration_sessions WHERE id = $1",
      [session.json().id],
    );
    expect(sessionRow.rows[0]).toEqual({
      status: "succeeded",
      seq: 3,
      termination_reason: "execution.completed",
    });
    // An external "completed" never completes the task itself.
    const task = await db.pool.query("SELECT status FROM tasks WHERE id = $1", [taskId]);
    expect(task.rows[0].status).toBe("queued");
    await expect(
      db.pool.query("DELETE FROM integration_events WHERE connection_id = $1", [connection.id]),
    ).rejects.toThrow(/append-only/);
  });

  test("bad signatures, stale timestamps, unknown sessions and revoked connections are refused", async () => {
    const { taskId } = await newTask();
    const connection = (await connect({ integration_type: "webhook", provider_id: "github" })).json();
    const secret = connection.signing_secret as string;
    const ok = event(connection.id, "w1", "git.push");
    expect((await send(Buffer.from("wrong"), ok)).statusCode).toBe(401);
    expect((await send(secret, ok, { timestamp: Math.floor(Date.now() / 1000) - 600 })).statusCode).toBe(401);
    const tampered = await fetch(`${base}/api/v1/integrations/events`, {
      method: "POST",
      headers: { "content-type": "application/json", "x-hub-timestamp": "1", "x-hub-signature": "v1=00" },
      body: JSON.stringify(ok),
    });
    expect(tampered.status).toBe(401);
    expect(
      (await send(secret, event(connection.id, "w2", "execution.progress", { external_session_id: "nope" })))
        .body.error.code,
    ).toBe("unknown_session");
    expect((await send(secret, { ...ok, payload: { blob: "x".repeat(17_000) } })).statusCode).toBe(413);
    const future = await send(secret, { ...ok, occurred_at: new Date(Date.now() + 3_600_000).toISOString() });
    expect(future.body.error.code).toBe("occurred_in_future");

    // A sessionless webhook event is stored, applies to nothing.
    expect((await send(secret, ok)).body).toMatchObject({
      applied: false,
      session_id: null,
      duplicate: false,
    });

    const revoke = () =>
      call({
        method: "DELETE",
        url: `/api/v1/integrations/connections/${connection.id}`,
        headers: auth(tokens.owner),
      });
    expect(
      (
        await call({
          method: "DELETE",
          url: `/api/v1/integrations/connections/${connection.id}`,
          headers: auth(tokens.member),
        })
      ).statusCode,
    ).toBe(403);
    expect((await revoke()).json().status).toBe("revoked");
    expect((await revoke()).statusCode).toBe(200);
    expect((await send(secret, event(connection.id, "w3", "git.push"))).statusCode).toBe(401);
    expect(
      (await register({ connection_id: connection.id, task_id: taskId, control_mode: "observed" })).json()
        .error.code,
    ).toBe("connection_revoked");
  });

  test("a project-scoped connection cannot report sessions for another project", async () => {
    const a = await newTask();
    const b = await newTask();
    const connection = (await connect({ project_id: a.projectId })).json();
    expect(
      (await register({ connection_id: connection.id, task_id: b.taskId, control_mode: "observed" }))
        .statusCode,
    ).toBe(404);
  });
});
