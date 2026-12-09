import { randomBytes } from "node:crypto";
import type { FastifyInstance, FastifyRequest } from "fastify";
import type pg from "pg";
import { z } from "zod";
import type { Principal } from "../auth/authenticator.js";
import { roleAllows } from "../auth/permissions.js";
import { chainFor, resolve } from "../domain/autonomy.js";
import {
  CAPABILITY_KEYS,
  type Capabilities,
  HUB_EXTERNAL_CONTROLS,
  INTEGRATION_TYPES,
  nextSessionStatus,
  openSecret,
  redact,
  type SessionStatus,
  sealSecret,
  sessionControls,
  verifySignature,
} from "../domain/integrations.js";
import {
  audit,
  canonicalJson,
  HubError,
  organizationRole,
  requireProjectPermission,
  type Tx,
  withTx,
} from "../domain/store.js";
import { CORRELATION, idempotent, parse } from "./util.js";

const iso = (value: unknown) => (value instanceof Date ? value.toISOString() : (value ?? null));
const newId = (prefix: "conn" | "ses") => `${prefix}_${randomBytes(12).toString("hex")}`;
const ref = z
  .string()
  .min(1)
  .max(512)
  .regex(/^[\x21-\x7e]+$/, "a reference, not free text");

const capabilities = z
  .strictObject(Object.fromEntries(CAPABILITY_KEYS.map((key) => [key, z.boolean().default(false)])))
  .default({}) as unknown as z.ZodType<Capabilities>;

const createConnection = z.strictObject({
  organization_id: z.string().min(1).max(128),
  project_id: z.string().min(1).max(128).optional(),
  integration_type: z.enum(INTEGRATION_TYPES.map((t) => t.type) as [string, ...string[]]),
  provider_id: z.string().regex(/^[a-z][a-z0-9-]{1,63}$/),
  external_account_ref: ref,
  // A name in a secret store, never the secret: anything that looks like a raw token is refused.
  credential_ref: ref
    .refine(
      (value) => /^[a-z][a-z0-9+.-]*:\/\//.test(value),
      "credential_ref must be a URI such as vault://...",
    )
    .optional(),
  capabilities,
});

const createSession = z.strictObject({
  connection_id: z.string().regex(/^conn_[a-z0-9]{8,64}$/),
  task_id: z.string().min(1).max(128),
  control_mode: z.enum(["managed", "observed", "attached"]),
  external_session_id: z.string().min(1).max(200).optional(),
});

const MAX_PAYLOAD_BYTES = 16 * 1024;
const eventBody = z.strictObject({
  connection_id: z.string().regex(/^conn_[a-z0-9]{8,64}$/),
  external_event_id: z.string().min(1).max(200),
  event_type: z.string().regex(/^[a-z][a-z0-9_.]{0,63}$/),
  occurred_at: z.iso.datetime({ offset: true }),
  payload_ref: ref.optional(),
  external_session_id: z.string().min(1).max(200).optional(),
  sequence: z.number().int().min(0).optional(),
  payload: z.record(z.string(), z.unknown()).default({}),
});

interface ConnectionRow {
  id: string;
  organization_id: string;
  project_id: string | null;
  integration_type: string;
  provider_id: string;
  external_account_ref: string;
  credential_ref: string | null;
  capabilities: Capabilities;
  signing_secret: Buffer;
  status: "active" | "revoked";
  created_by: string;
  created_at: Date;
  revoked_at: Date | null;
}

function serializeConnection(row: ConnectionRow): Record<string, unknown> {
  return {
    kind: "integration_connection",
    id: row.id,
    organization_id: row.organization_id,
    project_id: row.project_id,
    integration_type: row.integration_type,
    provider_id: row.provider_id,
    external_account_ref: row.external_account_ref,
    credential_ref: row.credential_ref,
    capabilities: row.capabilities,
    status: row.status,
    created_by: row.created_by,
    created_at: iso(row.created_at),
    revoked_at: iso(row.revoked_at),
  };
}

async function requireOrg(
  db: Tx | pg.Pool,
  principal: Principal,
  organizationId: string | undefined,
  permission: "project.read" | "integration.manage",
): Promise<string> {
  if (!organizationId) throw new HubError(400, "invalid_request", "organization_id is required");
  const role = await organizationRole(db, organizationId, principal.id);
  if (!role) throw new HubError(404, "not_found", "organization not found");
  if (!roleAllows(role, permission)) throw new HubError(403, "forbidden", `missing permission ${permission}`);
  return organizationId;
}

function integrationKey(key: Buffer | undefined): Buffer {
  if (!key) {
    // The signing secret has nowhere safe to live without it; H0-03 picks the real secret store.
    throw new HubError(503, "integration_key_missing", "HUB_INTEGRATION_KEY is not configured");
  }
  return key;
}

/** Authenticated (bearer) integration management: catalog, connections, session registration. */
export function registerIntegrationRoutes(
  api: FastifyInstance,
  pool: pg.Pool,
  key: Buffer | undefined,
): void {
  api.get("/integrations", async () => ({
    integration_types: INTEGRATION_TYPES,
    capability_keys: CAPABILITY_KEYS,
    control_modes: ["observed", "attached"],
    hub_external_controls: HUB_EXTERNAL_CONTROLS,
    signature: {
      header: "x-hub-signature",
      timestamp_header: "x-hub-timestamp",
      scheme: "v1=hmac-sha256(<timestamp>.<raw body>)",
    },
  }));

  api.get<{ Querystring: { organization_id?: string } }>("/integrations/connections", async (request) => {
    const organizationId = await requireOrg(
      pool,
      request.principal,
      request.query.organization_id,
      "project.read",
    );
    const { rows } = await pool.query<ConnectionRow>(
      "SELECT * FROM integration_connections WHERE organization_id = $1 ORDER BY created_at, id",
      [organizationId],
    );
    return { connections: rows.map(serializeConnection) };
  });

  api.post("/integrations/connections", async (request, reply) => {
    const body = parse(createConnection, request.body);
    const sealingKey = integrationKey(key);
    // The secret is shown once and never stored in the idempotency record: a replay omits it.
    let shownSecret: string | null = null;
    const response = await idempotent(pool, request, reply, "post_integrations_connections", async (tx) => {
      const organizationId = await requireOrg(
        tx,
        request.principal,
        body.organization_id,
        "integration.manage",
      );
      if (body.project_id) {
        const projectOrg = await requireProjectPermission(
          tx,
          request.principal,
          body.project_id,
          "integration.manage",
        );
        if (projectOrg !== organizationId) throw new HubError(404, "not_found", "project not found");
      }
      const id = newId("conn");
      const secret = randomBytes(32);
      const { rows } = await tx.query<ConnectionRow>(
        `INSERT INTO integration_connections (id, organization_id, project_id, integration_type, provider_id,
           external_account_ref, credential_ref, capabilities, signing_secret, created_by)
         VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10) RETURNING *`,
        [
          id,
          organizationId,
          body.project_id ?? null,
          body.integration_type,
          body.provider_id,
          body.external_account_ref,
          body.credential_ref ?? null,
          body.capabilities,
          sealSecret(sealingKey, id, secret),
          request.principal.id,
        ],
      );
      await audit(tx, {
        organizationId,
        projectId: body.project_id ?? null,
        actor: request.principal,
        action: "integration.connect",
        targetType: "integration_connection",
        targetId: id,
        decision: "allow",
        correlationId: request.correlationId,
        payload: { ...body },
      });
      shownSecret = secret.toString("base64url");
      return { status: 201, body: serializeConnection(rows[0] as ConnectionRow) };
    });
    return { ...response, signing_secret: shownSecret };
  });

  api.delete<{ Params: { connectionId: string } }>(
    "/integrations/connections/:connectionId",
    async (request) =>
      withTx(pool, async (tx) => {
        const { rows } = await tx.query<ConnectionRow>(
          "SELECT * FROM integration_connections WHERE id = $1 FOR UPDATE",
          [request.params.connectionId],
        );
        const connection = rows[0];
        const role = connection
          ? await organizationRole(tx, connection.organization_id, request.principal.id)
          : null;
        if (!connection || !role) throw new HubError(404, "not_found", "connection not found");
        if (!roleAllows(role, "integration.manage"))
          throw new HubError(403, "forbidden", "missing permission integration.manage");
        // Natural idempotency: revoking twice returns the same revoked connection.
        if (connection.status === "revoked") return serializeConnection(connection);
        const updated = await tx.query<ConnectionRow>(
          "UPDATE integration_connections SET status = 'revoked', revoked_at = now() WHERE id = $1 RETURNING *",
          [connection.id],
        );
        await audit(tx, {
          organizationId: connection.organization_id,
          projectId: connection.project_id,
          actor: request.principal,
          action: "integration.revoke",
          targetType: "integration_connection",
          targetId: connection.id,
          decision: "allow",
          correlationId: request.correlationId,
          payload: { connection_id: connection.id },
        });
        return serializeConnection(updated.rows[0] as ConnectionRow);
      }),
  );

  api.post("/integrations/sessions", async (request, reply) => {
    const body = parse(createSession, request.body);
    if (body.control_mode === "managed") {
      throw new HubError(
        422,
        "managed_via_workflow_runs",
        "managed executions start from POST /tasks/{taskId}/workflow-runs",
      );
    }
    return idempotent(pool, request, reply, "post_integrations_sessions", async (tx) => {
      const { rows: tasks } = await tx.query<{ project_id: string }>(
        "SELECT project_id FROM tasks WHERE id = $1",
        [body.task_id],
      );
      const task = tasks[0];
      if (!task) throw new HubError(404, "not_found", "task not found");
      const organizationId = await requireProjectPermission(
        tx,
        request.principal,
        task.project_id,
        "agent.dispatch",
      );
      const { rows } = await tx.query<ConnectionRow>("SELECT * FROM integration_connections WHERE id = $1", [
        body.connection_id,
      ]);
      const connection = rows[0];
      if (
        !connection ||
        connection.organization_id !== organizationId ||
        (connection.project_id && connection.project_id !== task.project_id)
      ) {
        throw new HubError(404, "not_found", "connection not found");
      }
      if (connection.status !== "active")
        throw new HubError(409, "connection_revoked", "connection is revoked");
      const snapshot = resolve(await chainFor(tx, task.project_id, body.task_id), "agent");
      const controls = sessionControls(connection.capabilities, body.control_mode as "observed" | "attached");
      const id = newId("ses");
      try {
        await tx.query(
          `INSERT INTO integration_sessions (id, connection_id, project_id, task_id, external_session_id, control_mode,
             controls, policy_snapshot, created_by)
           VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9)`,
          [
            id,
            connection.id,
            task.project_id,
            body.task_id,
            body.external_session_id ?? null,
            body.control_mode,
            JSON.stringify(controls),
            snapshot,
            request.principal.id,
          ],
        );
      } catch (error) {
        if ((error as { code?: string }).code === "23505") {
          throw new HubError(
            409,
            "session_exists",
            "this external session is already registered on the connection",
          );
        }
        throw error;
      }
      await audit(tx, {
        organizationId,
        projectId: task.project_id,
        actor: request.principal,
        action: "integration.session_register",
        targetType: "integration_session",
        targetId: id,
        decision: "allow",
        correlationId: request.correlationId,
        payload: { ...body, controls, policy_digest: snapshot.digest },
      });
      return {
        status: 201,
        body: {
          kind: "integration_session",
          id,
          connection_id: connection.id,
          project_id: task.project_id,
          task_id: body.task_id,
          external_session_id: body.external_session_id ?? null,
          control_mode: body.control_mode,
          // Observed sessions are never controllable; attached ones get only controls the Hub implements.
          controls,
          status: "registered",
          operating_mode: snapshot.operating_mode,
          autonomy_level: snapshot.autonomy_level,
          policy_digest: snapshot.digest,
        },
      };
    });
  });
}

declare module "fastify" {
  interface FastifyRequest {
    rawBody?: string;
  }
}

/**
 * Signed event ingestion. No bearer token: the connection's HMAC signature is the authentication, so
 * this lives in its own scope with a raw-body parser. Replays are rejected by the timestamp window and
 * deduplicated by (connection, external_event_id).
 */
export function registerIntegrationEventRoutes(
  api: FastifyInstance,
  pool: pg.Pool,
  key: Buffer | undefined,
): void {
  api.addContentTypeParser(
    "application/json",
    { parseAs: "string" },
    (request: FastifyRequest, body, done) => {
      request.rawBody = body as string;
      try {
        done(null, JSON.parse(body as string));
      } catch {
        done(new HubError(400, "invalid_request", "body is not valid JSON"), undefined);
      }
    },
  );

  api.post("/integrations/events", async (request, reply) => {
    const header = request.headers["x-correlation-id"];
    const correlationId = typeof header === "string" && CORRELATION.test(header) ? header : request.id;
    const body = parse(eventBody, request.body);
    const sealingKey = integrationKey(key);
    const { rows } = await pool.query<ConnectionRow>("SELECT * FROM integration_connections WHERE id = $1", [
      body.connection_id,
    ]);
    const connection = rows[0];
    const unauthenticated = () =>
      new HubError(401, "unauthenticated", "invalid or missing integration signature");
    if (connection?.status !== "active") throw unauthenticated();
    const verdict = verifySignature(
      openSecret(sealingKey, connection.id, connection.signing_secret),
      request.headers["x-hub-timestamp"] as string | undefined,
      request.headers["x-hub-signature"] as string | undefined,
      request.rawBody ?? "",
    );
    if (verdict !== "ok") throw unauthenticated();
    if (Date.parse(body.occurred_at) > Date.now() + 5 * 60_000) {
      throw new HubError(422, "occurred_in_future", "occurred_at is more than five minutes ahead");
    }
    const payload = redact(body.payload) as Record<string, unknown>;
    if (Buffer.byteLength(canonicalJson(payload)) > MAX_PAYLOAD_BYTES) {
      throw new HubError(
        413,
        "payload_too_large",
        `event payload is limited to ${MAX_PAYLOAD_BYTES} bytes; use payload_ref`,
      );
    }
    const actor: Principal = { id: connection.id, type: "service" };

    const result = await withTx(pool, async (tx) => {
      let session:
        | { id: string; project_id: string; status: SessionStatus; last_sequence: string | null }
        | undefined;
      if (body.external_session_id) {
        const found = await tx.query<NonNullable<typeof session>>(
          `SELECT id, project_id, status, last_sequence FROM integration_sessions
            WHERE connection_id = $1 AND external_session_id = $2 FOR UPDATE`,
          [connection.id, body.external_session_id],
        );
        session = found.rows[0];
        if (!session)
          throw new HubError(422, "unknown_session", "register the session before sending its events");
      }
      const next = session ? nextSessionStatus(session.status, body.event_type) : null;
      const inserted = await tx.query(
        `INSERT INTO integration_events (connection_id, external_event_id, session_id, event_type, sequence, occurred_at,
           payload, payload_ref, applied)
         VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9) ON CONFLICT DO NOTHING`,
        [
          connection.id,
          body.external_event_id,
          session?.id ?? null,
          body.event_type,
          body.sequence ?? null,
          body.occurred_at,
          payload,
          body.payload_ref ?? null,
          next !== null,
        ],
      );
      if (!inserted.rowCount) {
        return {
          status: 200,
          duplicate: true,
          applied: false,
          session_id: session?.id ?? null,
          session_status: session?.status ?? null,
        };
      }
      let status = session?.status ?? null;
      if (session) {
        const terminal = next === "succeeded" || next === "failed" || next === "cancelled";
        const updated = await tx.query<{ status: SessionStatus }>(
          `UPDATE integration_sessions
              SET status = coalesce($2, status),
                  last_sequence = greatest(last_sequence, $3),
                  last_event_at = greatest(last_event_at, $4),
                  ended_at = CASE WHEN $5 THEN now() ELSE ended_at END,
                  termination_reason = CASE WHEN $5 THEN $6 ELSE termination_reason END
            WHERE id = $1 RETURNING status`,
          [
            session.id,
            next,
            body.sequence ?? null,
            body.occurred_at,
            terminal,
            terminal ? body.event_type : null,
          ],
        );
        status = updated.rows[0]?.status ?? status;
        if (next) {
          await audit(tx, {
            organizationId: connection.organization_id,
            projectId: session.project_id,
            actor,
            action: "integration.session_status",
            targetType: "integration_session",
            targetId: session.id,
            decision: "allow",
            correlationId,
            payload: { from: session.status, to: next, external_event_id: body.external_event_id },
          });
        }
      }
      return {
        status: 202,
        duplicate: false,
        applied: next !== null,
        session_id: session?.id ?? null,
        session_status: status,
      };
    });
    const { status, ...response } = result;
    reply.code(status);
    return { connection_id: connection.id, external_event_id: body.external_event_id, ...response };
  });
}
