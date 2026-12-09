import { createHash, randomUUID } from "node:crypto";
import type pg from "pg";
import type { Principal } from "../auth/authenticator.js";
import { type Permission, type Role, roleAllows } from "../auth/permissions.js";
import { initialState, isTerminal, resolveTransition } from "./stateMachine.js";

export class HubError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

export type Tx = pg.PoolClient;

export function canonicalJson(value: unknown): string {
  if (Array.isArray(value)) {
    return `[${value.map(canonicalJson).join(",")}]`;
  }
  if (value && typeof value === "object") {
    const entries = Object.entries(value as Record<string, unknown>)
      .filter(([, v]) => v !== undefined)
      .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    return `{${entries.map(([k, v]) => `${JSON.stringify(k)}:${canonicalJson(v)}`).join(",")}}`;
  }
  return JSON.stringify(value ?? null);
}

export function sha256(value: unknown): string {
  return createHash("sha256").update(canonicalJson(value)).digest("hex");
}

export function newId(prefix: "prj" | "tsk" | "aud"): string {
  return `${prefix}_${randomUUID().replaceAll("-", "").slice(0, 24)}`;
}

export async function withTx<T>(pool: pg.Pool, work: (tx: Tx) => Promise<T>): Promise<T> {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const result = await work(client);
    await client.query("COMMIT");
    return result;
  } catch (error) {
    await client.query("ROLLBACK").catch(() => undefined);
    throw error;
  } finally {
    client.release();
  }
}

export interface AuditInput {
  organizationId: string;
  projectId: string | null;
  actor: Principal;
  action: string;
  targetType: string;
  targetId: string;
  decision: "allow" | "deny" | "approval";
  correlationId: string;
  payload: Record<string, unknown>;
}

export async function audit(tx: Tx, input: AuditInput): Promise<void> {
  await tx.query(
    `INSERT INTO audit_events (id, organization_id, project_id, actor_type, actor_id, action, target_type,
       target_id, decision, correlation_id, payload, payload_hash)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12)`,
    [
      newId("aud"),
      input.organizationId,
      input.projectId,
      input.actor.type,
      input.actor.id,
      input.action,
      input.targetType,
      input.targetId,
      input.decision,
      input.correlationId,
      input.payload,
      `sha256:${sha256(input.payload)}`,
    ],
  );
}

// ------------------------------------------------------------------ authorization

export async function organizationRole(
  tx: Tx | pg.Pool,
  orgId: string,
  userId: string,
): Promise<Role | null> {
  const { rows } = await tx.query<{ role: Role }>(
    "SELECT role FROM organization_memberships WHERE organization_id = $1 AND user_id = $2",
    [orgId, userId],
  );
  return rows[0]?.role ?? null;
}

/** Project role wins over organization role; no membership means no access at all. */
export async function projectRole(
  tx: Tx | pg.Pool,
  projectId: string,
  userId: string,
): Promise<{ role: Role; organizationId: string } | null> {
  const { rows } = await tx.query<{
    organization_id: string;
    project_role: Role | null;
    org_role: Role | null;
  }>(
    `SELECT p.organization_id, pm.role AS project_role, om.role AS org_role
       FROM projects p
       LEFT JOIN project_memberships pm ON pm.project_id = p.id AND pm.user_id = $2
       LEFT JOIN organization_memberships om ON om.organization_id = p.organization_id AND om.user_id = $2
      WHERE p.id = $1`,
    [projectId, userId],
  );
  const row = rows[0];
  const role = row?.project_role ?? row?.org_role;
  return row && role ? { role, organizationId: row.organization_id } : null;
}

/**
 * Authorizes and returns the project's organization. Unknown projects and projects the caller
 * cannot see both return 404, so existence is not leaked.
 */
export async function requireProjectPermission(
  tx: Tx | pg.Pool,
  principal: Principal,
  projectId: string,
  permission: Permission,
): Promise<string> {
  const access = await projectRole(tx, projectId, principal.id);
  if (!access) {
    throw new HubError(404, "not_found", "project not found");
  }
  if (!roleAllows(access.role, permission)) {
    throw new HubError(403, "forbidden", `missing permission ${permission}`);
  }
  return access.organizationId;
}

// ---------------------------------------------------------------------- bootstrap

/** Creates an organization and its first owner. Used by the bootstrap CLI and tests. */
export async function bootstrapOrganization(
  pool: pg.Pool,
  org: { id: string; name: string },
  owner: { id: string; displayName: string },
): Promise<void> {
  await withTx(pool, async (tx) => {
    await tx.query("INSERT INTO organizations (id, name) VALUES ($1, $2)", [org.id, org.name]);
    await tx.query(
      "INSERT INTO users (id, kind, display_name) VALUES ($1, 'user', $2) ON CONFLICT (id) DO NOTHING",
      [owner.id, owner.displayName],
    );
    await tx.query(
      "INSERT INTO organization_memberships (organization_id, user_id, role) VALUES ($1, $2, 'owner')",
      [org.id, owner.id],
    );
    await audit(tx, {
      organizationId: org.id,
      projectId: null,
      actor: { id: "bootstrap", type: "service" },
      action: "organization.bootstrap",
      targetType: "organization",
      targetId: org.id,
      decision: "allow",
      correlationId: `bootstrap-${org.id}`,
      payload: { owner_id: owner.id },
    });
  });
}

// ------------------------------------------------------------------- transitions

export interface TransitionRequest {
  taskId: string;
  action: string;
  reason?: string | undefined;
  approvalId?: string | undefined;
  runId?: string | undefined;
  expectedVersion?: number | undefined;
}

/**
 * Applies one state-machine action under a row lock. Approval-gated actions need a human actor
 * with approval.decide and an approval reference. Successful transitions are audited in the same
 * transaction; denials roll back and are not yet audited (H1 follow-up).
 */
export async function applyTransition(
  tx: Tx,
  principal: Principal,
  request: TransitionRequest,
  correlationId: string,
): Promise<Record<string, unknown>> {
  const { rows } = await tx.query<{ project_id: string; status: string; version: number }>(
    "SELECT project_id, status, version FROM tasks WHERE id = $1 FOR UPDATE",
    [request.taskId],
  );
  const task = rows[0];
  if (!task) {
    throw new HubError(404, "not_found", "task not found");
  }
  const organizationId = await requireProjectPermission(tx, principal, task.project_id, "task.write");
  if (request.expectedVersion !== undefined && request.expectedVersion !== task.version) {
    throw new HubError(409, "version_conflict", `task is at version ${task.version}`);
  }
  const check = resolveTransition(task.status, request.action);
  if (!check.ok) {
    throw new HubError(
      409,
      check.reason === "terminal_state" ? "terminal_state" : "invalid_transition",
      `action ${request.action} is not allowed from ${task.status}`,
    );
  }
  const { transition } = check;
  if (transition.approval_required) {
    const role = await projectRole(tx, task.project_id, principal.id);
    const allowed = principal.type === "user" && role !== null && roleAllows(role.role, "approval.decide");
    if (!allowed || !request.approvalId) {
      throw new HubError(
        403,
        "approval_required",
        `${request.action} needs a human with approval.decide and an approval_id`,
      );
    }
  }
  const payload = {
    task_id: request.taskId,
    from_state: transition.from,
    to_state: transition.to,
    action: transition.action,
    approval_id: request.approvalId ?? null,
    reason: request.reason ?? null,
    run_id: request.runId ?? null,
  };
  const payloadSha = sha256(payload);
  await tx.query(
    `INSERT INTO task_transitions (task_id, from_state, to_state, action, actor_type, actor_id,
       action_payload_sha256, approval_id, reason, run_id) VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10)`,
    [
      request.taskId,
      transition.from,
      transition.to,
      transition.action,
      principal.type === "service" ? "system" : principal.type,
      principal.id,
      payloadSha,
      request.approvalId ?? null,
      request.reason ?? null,
      request.runId ?? null,
    ],
  );
  const updated = await tx.query(
    "UPDATE tasks SET status = $2, version = version + 1, updated_at = now() WHERE id = $1 RETURNING *",
    [request.taskId, transition.to],
  );
  await audit(tx, {
    organizationId,
    projectId: task.project_id,
    actor: principal,
    action: `task.transition.${transition.action}`,
    targetType: "task",
    targetId: request.taskId,
    decision: transition.approval_required ? "approval" : "allow",
    correlationId,
    payload: { ...payload, action_payload_sha256: payloadSha },
  });
  return { ...serializeTask(updated.rows[0]), terminal: isTerminal(transition.to) };
}

export function serializeTask(row: Record<string, unknown> | undefined): Record<string, unknown> {
  if (!row) {
    throw new HubError(404, "not_found", "task not found");
  }
  return {
    id: row.id,
    project_id: row.project_id,
    title: row.title,
    requested_outcome: row.requested_outcome,
    status: row.status,
    priority: row.priority,
    acceptance_criteria: row.acceptance_criteria,
    owner_files: row.owner_files,
    execution_policy: row.execution_policy,
    version: row.version,
    created_by: row.created_by,
    created_at: (row.created_at as Date).toISOString(),
    updated_at: (row.updated_at as Date).toISOString(),
  };
}

export const taskInitialState = initialState;
