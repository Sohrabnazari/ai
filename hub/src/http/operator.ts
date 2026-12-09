import type { FastifyInstance, FastifyRequest } from "fastify";
import type pg from "pg";
import { roleAllows } from "../auth/permissions.js";
import { HubError, organizationRole, requireProjectPermission } from "../domain/store.js";

const iso = (value: unknown) => (value instanceof Date ? value.toISOString() : (value ?? null));

async function taskProject(pool: pg.Pool, request: FastifyRequest, taskId: string): Promise<string> {
  const { rows } = await pool.query<{ project_id: string }>("SELECT project_id FROM tasks WHERE id = $1", [
    taskId,
  ]);
  const row = rows[0];
  if (!row) throw new HubError(404, "not_found", "task not found");
  await requireProjectPermission(pool, request.principal, row.project_id, "project.read");
  return row.project_id;
}

/** Read models for operators: overview, analytics, evidence, reviews, logs, and the admin fleet view. */
export function registerOperatorRoutes(api: FastifyInstance, pool: pg.Pool): void {
  api.get<{ Params: { projectId: string } }>("/projects/:projectId/overview", async (request) => {
    const { projectId } = request.params;
    await requireProjectPermission(pool, request.principal, projectId, "project.read");
    const [tasks, runs, approvals, failures, external] = await Promise.all([
      pool.query<{ status: string; n: number }>(
        "SELECT status, count(*)::int AS n FROM tasks WHERE project_id = $1 GROUP BY status ORDER BY status",
        [projectId],
      ),
      pool.query(
        `SELECT r.id, r.task_id, r.status, r.created_at,
                (SELECT json_object_agg(e.step_id, e.status) FROM executions e WHERE e.workflow_run_id = r.id) AS steps
           FROM workflow_runs r WHERE r.project_id = $1 AND r.status = 'running' ORDER BY r.created_at`,
        [projectId],
      ),
      pool.query<{ n: number }>(
        "SELECT count(*)::int AS n FROM approval_requests WHERE project_id = $1 AND state = 'pending' AND expires_at > now()",
        [projectId],
      ),
      pool.query(
        `SELECT id, task_id, step_id, status, termination_reason, finished_at FROM executions
          WHERE project_id = $1 AND status IN ('failed', 'timed_out') ORDER BY finished_at DESC LIMIT 20`,
        [projectId],
      ),
      // Agent activity outside the Hub, grouped by provider and control mode (dashboard contract).
      pool.query(
        `SELECT c.provider_id, s.control_mode, count(*)::int AS active, max(s.last_event_at) AS last_event_at
           FROM integration_sessions s JOIN integration_connections c ON c.id = s.connection_id
          WHERE s.project_id = $1 AND s.status IN ('registered', 'running')
          GROUP BY 1, 2 ORDER BY 1, 2`,
        [projectId],
      ),
    ]);
    return {
      project_id: projectId,
      tasks_by_status: Object.fromEntries(tasks.rows.map((r) => [r.status, r.n])),
      running_runs: runs.rows.map((r) => ({ ...r, created_at: iso(r.created_at) })),
      pending_approvals: approvals.rows[0]?.n ?? 0,
      recent_failures: failures.rows.map((r) => ({ ...r, finished_at: iso(r.finished_at) })),
      external_sessions: external.rows.map((r) => ({ ...r, last_event_at: iso(r.last_event_at) })),
    };
  });

  /** Usage is grouped by billing mode first: subscription usage and API spend are never summed together. */
  api.get<{ Params: { projectId: string } }>("/projects/:projectId/analytics", async (request) => {
    const { projectId } = request.params;
    await requireProjectPermission(pool, request.principal, projectId, "project.read");
    const [usage, attempts] = await Promise.all([
      pool.query(
        `SELECT u.billing_mode, u.provider_id, u.model_id, count(*)::int AS invocations,
                count(*) FILTER (WHERE u.usage_status = 'unavailable')::int AS usage_unavailable,
                sum(u.input_tokens)::text AS input_tokens, sum(u.output_tokens)::text AS output_tokens,
                sum(u.api_cost_usd)::text AS api_cost_usd
           FROM usage_records u JOIN tasks t ON t.id = u.task_id
          WHERE t.project_id = $1 GROUP BY 1, 2, 3 ORDER BY 1, 2, 3`,
        [projectId],
      ),
      pool.query(
        `SELECT e.action, a.outcome, count(*)::int AS n
           FROM execution_attempts a JOIN executions e ON e.id = a.execution_id
          WHERE e.project_id = $1 GROUP BY 1, 2 ORDER BY 1, 2`,
        [projectId],
      ),
    ]);
    return { project_id: projectId, usage: usage.rows, attempts: attempts.rows };
  });

  /** Everything a reviewer needs to judge the task without shell access: per step, per attempt. */
  api.get<{ Params: { taskId: string } }>("/tasks/:taskId/evidence", async (request) => {
    const { taskId } = request.params;
    await taskProject(pool, request, taskId);
    const [runs, attempts, routing, usage, approvals, transitions, sessions, policy] = await Promise.all([
      pool.query("SELECT * FROM workflow_runs WHERE task_id = $1 ORDER BY created_at", [taskId]),
      pool.query(
        `SELECT e.workflow_run_id, e.step_id, a.* FROM execution_attempts a JOIN executions e ON e.id = a.execution_id
          WHERE e.task_id = $1 ORDER BY a.started_at, a.attempt`,
        [taskId],
      ),
      pool.query(
        `SELECT r.* FROM routing_decisions r JOIN executions e ON e.id = r.execution_id
          WHERE e.task_id = $1 ORDER BY r.decided_at`,
        [taskId],
      ),
      pool.query("SELECT * FROM usage_records WHERE task_id = $1 ORDER BY id", [taskId]),
      pool.query("SELECT * FROM approval_requests WHERE task_id = $1 ORDER BY requested_at", [taskId]),
      pool.query("SELECT * FROM task_transitions WHERE task_id = $1 ORDER BY id", [taskId]),
      // Work done outside the Hub (observed or attached sessions) and what those tools reported.
      pool.query(
        `SELECT s.id, s.connection_id, c.integration_type, c.provider_id, s.external_session_id, s.control_mode,
                s.controls, s.status, s.termination_reason, s.policy_snapshot->>'digest' AS policy_digest,
                s.created_at, s.ended_at,
                coalesce((SELECT json_agg(json_build_object(
                           'external_event_id', ev.external_event_id, 'event_type', ev.event_type,
                           'sequence', ev.sequence, 'occurred_at', ev.occurred_at, 'applied', ev.applied,
                           'payload', ev.payload, 'payload_ref', ev.payload_ref)
                           ORDER BY ev.occurred_at, ev.received_at)
                            FROM integration_events ev WHERE ev.session_id = s.id), '[]'::json) AS events
           FROM integration_sessions s JOIN integration_connections c ON c.id = s.connection_id
          WHERE s.task_id = $1 ORDER BY s.created_at`,
        [taskId],
      ),
      pool.query(
        `SELECT d.id::text, d.execution_id, d.attempt, d.kind, d.capability, d.decision, d.digest, d.created_at
           FROM policy_decisions d JOIN executions e ON e.id = d.execution_id
          WHERE e.task_id = $1 ORDER BY d.id`,
        [taskId],
      ),
    ]);
    return {
      task_id: taskId,
      runs: runs.rows,
      attempts: attempts.rows,
      routing: routing.rows,
      usage: usage.rows,
      approvals: approvals.rows,
      transitions: transitions.rows,
      external_sessions: sessions.rows,
      policy_decisions: policy.rows,
    };
  });

  api.get<{ Params: { taskId: string } }>("/tasks/:taskId/reviews", async (request) => {
    const { taskId } = request.params;
    await taskProject(pool, request, taskId);
    const { rows } = await pool.query(
      `SELECT e.id AS execution_id, e.workflow_run_id, e.status, e.attempt, e.provider_id, e.model_id,
              e.outputs->'summaries' AS summaries, e.termination_reason, e.finished_at
         FROM executions e WHERE e.task_id = $1 AND e.action = 'review' ORDER BY e.finished_at NULLS LAST`,
      [taskId],
    );
    return { task_id: taskId, items: rows.map((r) => ({ ...r, finished_at: iso(r.finished_at) })) };
  });

  /**
   * Plain-text log assembled from the stored events. Full stdout/stderr stay in the worker's artifact
   * store until the shared artifact store exists; the manifest in the execution outputs names them.
   */
  api.get<{ Params: { executionId: string } }>("/executions/:executionId/logs", async (request, reply) => {
    const { rows } = await pool.query<{ project_id: string; termination_reason: string | null }>(
      "SELECT project_id, termination_reason FROM executions WHERE id = $1",
      [request.params.executionId],
    );
    const execution = rows[0];
    if (!execution) throw new HubError(404, "not_found", "execution not found");
    await requireProjectPermission(pool, request.principal, execution.project_id, "project.read");
    const events = await pool.query<{
      sequence: number;
      attempt: number;
      event_type: string;
      payload: unknown;
      occurred_at: Date;
    }>(
      "SELECT sequence, attempt, event_type, payload, occurred_at FROM execution_events WHERE execution_id = $1 ORDER BY sequence",
      [request.params.executionId],
    );
    const lines = events.rows.map(
      (e) =>
        `${e.occurred_at.toISOString()} attempt=${e.attempt} #${e.sequence} ${e.event_type} ${JSON.stringify(e.payload)}`,
    );
    if (execution.termination_reason) lines.push(`termination: ${execution.termination_reason}`);
    return reply.header("content-type", "text/plain; charset=utf-8").send(`${lines.join("\n")}\n`);
  });

  // Proposed catalog addition: the fleet view for organization admins.
  api.get<{ Querystring: { organization_id?: string } }>("/admin/overview", async (request) => {
    const orgId = request.query.organization_id;
    if (!orgId) throw new HubError(400, "invalid_request", "organization_id is required");
    const role = await organizationRole(pool, orgId, request.principal.id);
    if (!role || !roleAllows(role, "policy.modify"))
      throw new HubError(403, "forbidden", "organization admins only");
    const [workers, queue, oldest, failures, expiring] = await Promise.all([
      // Workers are shared infrastructure; an organization sees only those that ran its work.
      pool.query(
        `SELECT w.id, w.last_seen, w.providers, (w.last_seen < now() - interval '2 minutes') AS stale,
                count(e.id)::int AS leased
           FROM workers w LEFT JOIN executions e ON e.worker_id = w.id AND e.status = 'leased'
          WHERE EXISTS (
            SELECT 1 FROM execution_attempts a JOIN executions x ON x.id = a.execution_id
              JOIN projects p ON p.id = x.project_id
             WHERE a.worker_id = w.id AND p.organization_id = $1)
          GROUP BY w.id ORDER BY w.id`,
        [orgId],
      ),
      pool.query<{ status: string; n: number }>(
        `SELECT e.status, count(*)::int AS n FROM executions e JOIN projects p ON p.id = e.project_id
          WHERE p.organization_id = $1 AND e.status IN ('ready', 'leased', 'awaiting_approval', 'pending')
          GROUP BY 1`,
        [orgId],
      ),
      pool.query<{ age_seconds: number | null }>(
        `SELECT extract(epoch FROM now() - min(r.created_at))::int AS age_seconds
           FROM executions e JOIN workflow_runs r ON r.id = e.workflow_run_id JOIN projects p ON p.id = e.project_id
          WHERE p.organization_id = $1 AND e.status = 'ready'`,
        [orgId],
      ),
      pool.query(
        `SELECT e.id, e.project_id, e.task_id, e.step_id, e.status, e.termination_reason, e.finished_at
           FROM executions e JOIN projects p ON p.id = e.project_id
          WHERE p.organization_id = $1 AND e.status IN ('failed', 'timed_out') AND e.finished_at > now() - interval '24 hours'
          ORDER BY e.finished_at DESC LIMIT 50`,
        [orgId],
      ),
      pool.query<{ n: number }>(
        `SELECT count(*)::int AS n FROM approval_requests a JOIN projects p ON p.id = a.project_id
          WHERE p.organization_id = $1 AND a.state = 'pending' AND a.expires_at < now() + interval '24 hours'`,
        [orgId],
      ),
    ]);
    return {
      organization_id: orgId,
      workers: workers.rows.map((w) => ({ ...w, last_seen: iso(w.last_seen) })),
      queue: Object.fromEntries(queue.rows.map((r) => [r.status, r.n])),
      oldest_ready_run_age_seconds: oldest.rows[0]?.age_seconds ?? null,
      failures_24h: failures.rows.map((r) => ({ ...r, finished_at: iso(r.finished_at) })),
      approvals_expiring_24h: expiring.rows[0]?.n ?? 0,
    };
  });
}
