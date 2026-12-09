import Fastify, { type FastifyInstance, type FastifyReply, type FastifyRequest } from "fastify";
import type pg from "pg";
import { z } from "zod";
import type { Authenticator, Principal } from "../auth/authenticator.js";
import { roleAllows } from "../auth/permissions.js";
import { migrations } from "../db/migrations.js";
import {
  type ApprovalRow,
  DeniedError,
  decideApproval,
  invalidateOpenApprovals,
  openApprovals,
  serializeApproval,
} from "../domain/approvals.js";
import {
  audit,
  HubError,
  newId,
  organizationRole,
  requireProjectPermission,
  serializeTask,
  sha256,
  type Tx,
  taskInitialState,
  withTx,
} from "../domain/store.js";
import { applyTransition } from "../domain/transitions.js";

declare module "fastify" {
  interface FastifyRequest {
    principal: Principal;
    correlationId: string;
  }
}

export interface AppOptions {
  pool: pg.Pool;
  authenticator: Authenticator;
  logger?: boolean;
}

const slugId = (prefix: string) => z.string().regex(new RegExp(`^${prefix}_[a-z0-9][a-z0-9-]{2,63}$`));
const CORRELATION = /^[A-Za-z0-9_.:-]{1,128}$/;

const createProject = z.strictObject({
  organization_id: slugId("org"),
  name: z.string().min(1).max(200),
  repository_url: z
    .url({ protocol: /^https$/ })
    .nullable()
    .default(null),
  default_branch: z.string().min(1).max(200).default("main"),
  operating_mode: z.enum(["monitoring", "supervised", "semi_autonomous", "autonomous"]).default("supervised"),
});

const patchProject = z.strictObject({
  version: z.number().int().positive(),
  name: z.string().min(1).max(200).optional(),
  default_branch: z.string().min(1).max(200).optional(),
  status: z.enum(["active", "archived"]).optional(),
});

const createTask = z.strictObject({
  title: z.string().min(1).max(240),
  requested_outcome: z.string().min(1),
  priority: z.enum(["critical", "high", "medium", "low"]),
  acceptance_criteria: z
    .array(z.strictObject({ id: z.string().min(1), description: z.string().min(1) }))
    .min(1),
  owner_files: z.array(z.string().min(1)).default([]),
  execution_policy: z.strictObject({
    autonomy: z.enum(["read_only", "supervised", "semi_autonomous", "autonomous"]),
    write_mode: z.enum(["none", "worktree", "branch"]),
    timeout_seconds: z.number().int().min(1).max(86_400),
  }),
});

const patchTask = z.strictObject({
  version: z.number().int().positive(),
  title: z.string().min(1).max(240).optional(),
  priority: z.enum(["critical", "high", "medium", "low"]).optional(),
  requested_outcome: z.string().min(1).optional(),
});

const transitionBody = z.strictObject({
  action: z.string().regex(/^[a-z_]+$/),
  reason: z.string().max(2000).optional(),
  approval_id: z.string().regex(CORRELATION).optional(),
  run_id: z.string().regex(CORRELATION).optional(),
  expected_version: z.number().int().positive().optional(),
});

const dependencyBody = z.strictObject({ depends_on: z.array(slugId("tsk")).min(1).max(50) });

function parse<T>(schema: z.ZodType<T>, value: unknown): T {
  const result = schema.safeParse(value ?? {});
  if (!result.success) {
    throw new HubError(400, "invalid_request", z.prettifyError(result.error));
  }
  return result.data;
}

function serializeProject(row: Record<string, unknown>): Record<string, unknown> {
  return {
    kind: "project",
    id: row.id,
    organization_id: row.organization_id,
    name: row.name,
    repository_url: row.repository_url,
    default_branch: row.default_branch,
    operating_mode: row.operating_mode,
    default_profile_id: row.default_profile_id,
    policy_id: row.policy_id,
    status: row.status,
    version: row.version,
    created_at: (row.created_at as Date).toISOString(),
    updated_at: (row.updated_at as Date).toISOString(),
  };
}

/**
 * Runs a write in one transaction with Idempotency-Key semantics: the same key and body replay the
 * stored response; the same key with a different body is rejected. Keys are scoped per actor and operation.
 */
async function idempotent(
  pool: pg.Pool,
  request: FastifyRequest,
  reply: FastifyReply,
  operationId: string,
  work: (tx: Tx) => Promise<{ status: number; body: Record<string, unknown> }>,
): Promise<Record<string, unknown>> {
  const key = request.headers["idempotency-key"];
  if (typeof key !== "string" || key.length < 8 || key.length > 128) {
    throw new HubError(400, "idempotency_key_required", "Idempotency-Key header (8-128 chars) is required");
  }
  const requestSha = sha256({ params: request.params, body: request.body ?? null });
  const lookup = async () => {
    const { rows } = await pool.query<{
      request_sha256: string;
      status_code: number;
      response: Record<string, unknown>;
    }>(
      "SELECT request_sha256, status_code, response FROM idempotency_keys WHERE actor_id=$1 AND operation_id=$2 AND key=$3",
      [request.principal.id, operationId, key],
    );
    const row = rows[0];
    if (!row) {
      return null;
    }
    if (row.request_sha256 !== requestSha) {
      throw new HubError(422, "idempotency_key_reused", "Idempotency-Key was used with a different request");
    }
    reply.header("idempotent-replay", "true").code(row.status_code);
    return row.response;
  };
  const replay = await lookup();
  if (replay) {
    return replay;
  }
  try {
    const result = await withTx(pool, async (tx) => {
      const outcome = await work(tx);
      await tx.query(
        `INSERT INTO idempotency_keys (key, actor_id, operation_id, request_sha256, status_code, response)
         VALUES ($1,$2,$3,$4,$5,$6)`,
        [key, request.principal.id, operationId, requestSha, outcome.status, outcome.body],
      );
      return outcome;
    });
    reply.code(result.status);
    return result.body;
  } catch (error) {
    // A concurrent request with the same key won the race: return its stored result.
    if ((error as { code?: string }).code === "23505") {
      const raced = await lookup();
      if (raced) {
        return raced;
      }
    }
    throw error;
  }
}

export function buildApp(options: AppOptions): FastifyInstance {
  const { pool, authenticator } = options;
  const app = Fastify({ logger: options.logger ?? false, bodyLimit: 256 * 1024 });

  app.setErrorHandler(async (error, request, reply) => {
    if (error instanceof DeniedError) {
      // The refused write rolled back; record the denial in its own transaction.
      await withTx(pool, (tx) => audit(tx, error.auditRecord)).catch((auditError: unknown) =>
        request.log.error({ err: auditError }, "could not audit a denial"),
      );
    }
    if (error instanceof HubError) {
      return reply.code(error.status).send({ error: { code: error.code, message: error.message } });
    }
    const { statusCode: status, message } = error as { statusCode?: number; message?: string };
    if (status && status >= 400 && status < 500) {
      return reply
        .code(status)
        .send({ error: { code: "invalid_request", message: message ?? "bad request" } });
    }
    request.log.error({ err: error }, "unhandled error");
    return reply.code(500).send({ error: { code: "internal", message: "internal error" } });
  });

  app.get("/healthz", async () => ({ status: "ok" }));

  app.get("/readyz", async (_request, reply) => {
    try {
      const { rows } = await pool.query<{ max: number | null }>(
        "SELECT max(id) AS max FROM schema_migrations",
      );
      const expected = migrations.at(-1)?.id ?? 0;
      if ((rows[0]?.max ?? 0) !== expected) {
        return reply.code(503).send({ status: "migrations_pending" });
      }
      return { status: "ready" };
    } catch {
      return reply.code(503).send({ status: "database_unavailable" });
    }
  });

  app.register(
    async (api) => {
      api.addHook("onRequest", async (request) => {
        const header = request.headers["x-correlation-id"];
        request.correlationId = typeof header === "string" && CORRELATION.test(header) ? header : request.id;
        const principal = await authenticator.authenticate(request.headers.authorization);
        if (!principal) {
          throw new HubError(401, "unauthenticated", "missing or invalid credentials");
        }
        request.principal = principal;
      });

      api.get("/projects", async (request) => {
        const { rows } = await pool.query(
          `SELECT DISTINCT p.* FROM projects p
             LEFT JOIN project_memberships pm ON pm.project_id = p.id AND pm.user_id = $1
             LEFT JOIN organization_memberships om ON om.organization_id = p.organization_id AND om.user_id = $1
            WHERE pm.user_id IS NOT NULL OR om.user_id IS NOT NULL
            ORDER BY p.created_at, p.id`,
          [request.principal.id],
        );
        return { items: rows.map(serializeProject) };
      });

      api.post("/projects", async (request, reply) => {
        const body = parse(createProject, request.body);
        return idempotent(pool, request, reply, "create_project", async (tx) => {
          const role = await organizationRole(tx, body.organization_id, request.principal.id);
          if (!role || !roleAllows(role, "project.create")) {
            throw new HubError(403, "forbidden", "missing permission project.create");
          }
          const id = newId("prj");
          const { rows } = await tx.query(
            `INSERT INTO projects (id, organization_id, name, repository_url, default_branch, operating_mode)
             VALUES ($1,$2,$3,$4,$5,$6) RETURNING *`,
            [
              id,
              body.organization_id,
              body.name,
              body.repository_url,
              body.default_branch,
              body.operating_mode,
            ],
          );
          await audit(tx, {
            organizationId: body.organization_id,
            projectId: id,
            actor: request.principal,
            action: "project.create",
            targetType: "project",
            targetId: id,
            decision: "allow",
            correlationId: request.correlationId,
            payload: body,
          });
          return { status: 201, body: serializeProject(rows[0] as Record<string, unknown>) };
        });
      });

      api.get<{ Params: { projectId: string } }>("/projects/:projectId", async (request) => {
        await requireProjectPermission(pool, request.principal, request.params.projectId, "project.read");
        const { rows } = await pool.query("SELECT * FROM projects WHERE id = $1", [request.params.projectId]);
        return serializeProject(rows[0] as Record<string, unknown>);
      });

      api.patch<{ Params: { projectId: string } }>("/projects/:projectId", async (request) => {
        const body = parse(patchProject, request.body);
        return withTx(pool, async (tx) => {
          const orgId = await requireProjectPermission(
            tx,
            request.principal,
            request.params.projectId,
            "project.write",
          );
          const { version, ...changes } = body;
          const { rows } = await tx.query(
            `UPDATE projects SET name = coalesce($3, name), default_branch = coalesce($4, default_branch),
                    status = coalesce($5, status), version = version + 1, updated_at = now()
              WHERE id = $1 AND version = $2 RETURNING *`,
            [
              request.params.projectId,
              version,
              changes.name ?? null,
              changes.default_branch ?? null,
              changes.status ?? null,
            ],
          );
          if (!rows[0]) {
            throw new HubError(409, "version_conflict", "project changed since the given version");
          }
          await audit(tx, {
            organizationId: orgId,
            projectId: request.params.projectId,
            actor: request.principal,
            action: "project.update",
            targetType: "project",
            targetId: request.params.projectId,
            decision: "allow",
            correlationId: request.correlationId,
            payload: body,
          });
          return serializeProject(rows[0] as Record<string, unknown>);
        });
      });

      api.get<{ Params: { projectId: string } }>("/projects/:projectId/tasks", async (request) => {
        await requireProjectPermission(pool, request.principal, request.params.projectId, "project.read");
        const { rows } = await pool.query(
          "SELECT * FROM tasks WHERE project_id = $1 ORDER BY created_at, id",
          [request.params.projectId],
        );
        return { items: rows.map((row) => serializeTask(row)) };
      });

      api.post<{ Params: { projectId: string } }>("/projects/:projectId/tasks", async (request, reply) => {
        const body = parse(createTask, request.body);
        return idempotent(pool, request, reply, "create_task", async (tx) => {
          const orgId = await requireProjectPermission(
            tx,
            request.principal,
            request.params.projectId,
            "task.write",
          );
          await tx.query(
            "INSERT INTO users (id, kind, display_name) VALUES ($1, $2, $1) ON CONFLICT (id) DO NOTHING",
            [request.principal.id, request.principal.type],
          );
          const id = newId("tsk");
          const { rows } = await tx.query(
            `INSERT INTO tasks (id, project_id, title, requested_outcome, status, priority, acceptance_criteria,
               owner_files, execution_policy, created_by)
             VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10) RETURNING *`,
            [
              id,
              request.params.projectId,
              body.title,
              body.requested_outcome,
              taskInitialState,
              body.priority,
              JSON.stringify(body.acceptance_criteria),
              JSON.stringify(body.owner_files),
              body.execution_policy,
              request.principal.id,
            ],
          );
          await audit(tx, {
            organizationId: orgId,
            projectId: request.params.projectId,
            actor: request.principal,
            action: "task.create",
            targetType: "task",
            targetId: id,
            decision: "allow",
            correlationId: request.correlationId,
            payload: body,
          });
          return { status: 201, body: serializeTask(rows[0]) };
        });
      });

      api.get<{ Params: { taskId: string } }>("/tasks/:taskId", async (request) => {
        const { rows } = await pool.query("SELECT * FROM tasks WHERE id = $1", [request.params.taskId]);
        const row = rows[0];
        if (!row) {
          throw new HubError(404, "not_found", "task not found");
        }
        await requireProjectPermission(pool, request.principal, row.project_id, "project.read");
        const history = await pool.query(
          "SELECT from_state, to_state, action, actor_type, actor_id, approval_id, occurred_at FROM task_transitions WHERE task_id = $1 ORDER BY id",
          [request.params.taskId],
        );
        return { ...serializeTask(row), transitions: history.rows };
      });

      // Status is not patchable: it only changes through state-machine actions.
      api.patch<{ Params: { taskId: string } }>("/tasks/:taskId", async (request) => {
        const body = parse(patchTask, request.body);
        return withTx(pool, async (tx) => {
          const { rows: found } = await tx.query<{ project_id: string }>(
            "SELECT project_id FROM tasks WHERE id = $1",
            [request.params.taskId],
          );
          const task = found[0];
          if (!task) {
            throw new HubError(404, "not_found", "task not found");
          }
          const orgId = await requireProjectPermission(tx, request.principal, task.project_id, "task.write");
          const { rows } = await tx.query(
            `UPDATE tasks SET title = coalesce($3, title), priority = coalesce($4, priority),
                    requested_outcome = coalesce($5, requested_outcome), version = version + 1, updated_at = now()
              WHERE id = $1 AND version = $2 RETURNING *`,
            [
              request.params.taskId,
              body.version,
              body.title ?? null,
              body.priority ?? null,
              body.requested_outcome ?? null,
            ],
          );
          const updated = rows[0];
          if (!updated) {
            throw new HubError(409, "version_conflict", "task changed since the given version");
          }
          // Content changed: approvals granted for the old version no longer apply.
          await invalidateOpenApprovals(tx, request.params.taskId, "task content changed");
          await openApprovals(tx, updated, request.principal.id);
          await audit(tx, {
            organizationId: orgId,
            projectId: task.project_id,
            actor: request.principal,
            action: "task.update",
            targetType: "task",
            targetId: request.params.taskId,
            decision: "allow",
            correlationId: request.correlationId,
            payload: body,
          });
          return serializeTask(updated);
        });
      });

      // Proposed catalog addition: the kit catalog has /plan and /approve-plan but no generic transition.
      api.post<{ Params: { taskId: string } }>("/tasks/:taskId/transitions", async (request, reply) => {
        const body = parse(transitionBody, request.body);
        return idempotent(pool, request, reply, "transition_task", async (tx) => ({
          status: 200,
          body: await applyTransition(
            tx,
            request.principal,
            {
              taskId: request.params.taskId,
              action: body.action,
              reason: body.reason,
              approvalId: body.approval_id,
              runId: body.run_id,
              expectedVersion: body.expected_version,
            },
            request.correlationId,
          ),
        }));
      });

      api.post<{ Params: { taskId: string } }>("/tasks/:taskId/plan", async (request, reply) => {
        const body = parse(transitionBody.omit({ action: true, approval_id: true }), request.body);
        return idempotent(pool, request, reply, "submit_plan", async (tx) => ({
          status: 200,
          body: await applyTransition(
            tx,
            request.principal,
            {
              taskId: request.params.taskId,
              action: "submit_plan",
              reason: body.reason,
              expectedVersion: body.expected_version,
            },
            request.correlationId,
          ),
        }));
      });

      // Human decision and application in one step: approves the task's open approve_plan request
      // (or the one named by approval_id) and applies it.
      api.post<{ Params: { taskId: string } }>("/tasks/:taskId/approve-plan", async (request, reply) => {
        const body = parse(transitionBody.omit({ action: true, run_id: true }), request.body);
        return idempotent(pool, request, reply, "approve_plan", async (tx) => {
          const { rows } = await tx.query<{ id: string }>(
            `SELECT id FROM approval_requests WHERE task_id = $1 AND action_type = 'approve_plan'
               AND state = 'pending' AND ($2::text IS NULL OR id = $2)`,
            [request.params.taskId, body.approval_id ?? null],
          );
          const approvalId = rows[0]?.id;
          if (!approvalId) {
            const { rows: task } = await tx.query<{ project_id: string }>(
              "SELECT project_id FROM tasks WHERE id = $1",
              [request.params.taskId],
            );
            if (task[0]) {
              await requireProjectPermission(tx, request.principal, task[0].project_id, "project.read");
            }
            throw new HubError(409, "no_open_approval", "the task has no open plan approval");
          }
          await decideApproval(
            tx,
            request.principal,
            approvalId,
            "approved",
            body.reason,
            request.correlationId,
          );
          return {
            status: 200,
            body: await applyTransition(
              tx,
              request.principal,
              {
                taskId: request.params.taskId,
                action: "approve_plan",
                reason: body.reason,
                approvalId,
                expectedVersion: body.expected_version,
              },
              request.correlationId,
            ),
          };
        });
      });

      api.get<{ Querystring: { state?: string; project_id?: string } }>("/approvals", async (request) => {
        const state = request.query.state ?? "pending";
        const { rows } = await pool.query<ApprovalRow & { role: string }>(
          `SELECT a.*, coalesce(pm.role, om.role)::text AS role FROM approval_requests a
             JOIN projects p ON p.id = a.project_id
             LEFT JOIN project_memberships pm ON pm.project_id = p.id AND pm.user_id = $1
             LEFT JOIN organization_memberships om ON om.organization_id = p.organization_id AND om.user_id = $1
            WHERE coalesce(pm.role, om.role) IS NOT NULL AND a.state = $2 AND ($3::text IS NULL OR a.project_id = $3)
            ORDER BY a.requested_at, a.id LIMIT 200`,
          [request.principal.id, state, request.query.project_id ?? null],
        );
        const visible = rows.filter((row) =>
          roleAllows(row.role as Parameters<typeof roleAllows>[0], "approval.read"),
        );
        return { items: visible.map(serializeApproval) };
      });

      const decide =
        (verb: "approve" | "reject", decision: "approved" | "denied") =>
        async (request: FastifyRequest<{ Params: { approvalId: string } }>, reply: FastifyReply) => {
          const body = parse(z.strictObject({ reason: z.string().max(2000).optional() }), request.body);
          return idempotent(pool, request, reply, `${verb}_approval`, async (tx) => ({
            status: 200,
            body: serializeApproval(
              await decideApproval(
                tx,
                request.principal,
                request.params.approvalId,
                decision,
                body.reason,
                request.correlationId,
              ),
            ),
          }));
        };
      api.post<{ Params: { approvalId: string } }>(
        "/approvals/:approvalId/approve",
        decide("approve", "approved"),
      );
      api.post<{ Params: { approvalId: string } }>(
        "/approvals/:approvalId/reject",
        decide("reject", "denied"),
      );

      api.post<{ Params: { taskId: string } }>("/tasks/:taskId/dependencies", async (request, reply) => {
        const body = parse(dependencyBody, request.body);
        return idempotent(pool, request, reply, "add_dependencies", async (tx) => {
          const { rows } = await tx.query<{ project_id: string }>(
            "SELECT project_id FROM tasks WHERE id = $1 FOR UPDATE",
            [request.params.taskId],
          );
          const task = rows[0];
          if (!task) {
            throw new HubError(404, "not_found", "task not found");
          }
          const orgId = await requireProjectPermission(tx, request.principal, task.project_id, "task.write");
          const deps = await tx.query<{ id: string }>(
            "SELECT id FROM tasks WHERE id = ANY($1) AND project_id = $2",
            [body.depends_on, task.project_id],
          );
          if (deps.rowCount !== new Set(body.depends_on).size) {
            throw new HubError(
              422,
              "invalid_dependency",
              "dependencies must be existing tasks in the same project",
            );
          }
          // Reject cycles: none of the new dependencies may (transitively) depend on this task.
          const cycle = await tx.query(
            `WITH RECURSIVE reach(id) AS (
               SELECT unnest($1::text[])
               UNION SELECT d.depends_on_id FROM task_dependencies d JOIN reach r ON d.task_id = r.id)
             SELECT 1 FROM reach WHERE id = $2 LIMIT 1`,
            [body.depends_on, request.params.taskId],
          );
          if (cycle.rowCount) {
            throw new HubError(422, "dependency_cycle", "dependency would create a cycle");
          }
          for (const dep of body.depends_on) {
            await tx.query(
              "INSERT INTO task_dependencies (task_id, depends_on_id) VALUES ($1, $2) ON CONFLICT DO NOTHING",
              [request.params.taskId, dep],
            );
          }
          await audit(tx, {
            organizationId: orgId,
            projectId: task.project_id,
            actor: request.principal,
            action: "task.dependencies.add",
            targetType: "task",
            targetId: request.params.taskId,
            decision: "allow",
            correlationId: request.correlationId,
            payload: body,
          });
          const all = await tx.query<{ depends_on_id: string }>(
            "SELECT depends_on_id FROM task_dependencies WHERE task_id = $1 ORDER BY depends_on_id",
            [request.params.taskId],
          );
          return {
            status: 200,
            body: { task_id: request.params.taskId, depends_on: all.rows.map((r) => r.depends_on_id) },
          };
        });
      });
    },
    { prefix: "/api/v1" },
  );

  return app;
}
