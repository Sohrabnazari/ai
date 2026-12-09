import { randomBytes } from "node:crypto";
import type { Principal } from "../auth/authenticator.js";
import { roleAllows } from "../auth/permissions.js";
import { allowedTransitions } from "./stateMachine.js";
import { audit, HubError, projectRole, sha256, type Tx } from "./store.js";

export const APPROVAL_TTL_HOURS = 7 * 24;

/**
 * The exact action an approval authorizes. Any change to the task (state or version) produces a
 * different hash, so an approval can never be replayed against a task it was not granted for.
 */
/** The exact external side effect an action-bound approval authorizes. */
export interface PublishEffect {
  kind: "publish_branch";
  repository_url: string;
  branch: string;
  head_sha: string;
  workflow_run_id: string;
}

export function approvalPayload(
  taskId: string,
  action: string,
  fromState: string,
  taskVersion: number,
  effect?: PublishEffect,
) {
  return {
    task_id: taskId,
    action,
    from_state: fromState,
    task_version: taskVersion,
    ...(effect ? { effect } : {}),
  };
}

export function approvalHash(payload: ReturnType<typeof approvalPayload>): string {
  return `sha256:${sha256(payload)}`;
}

/** Thrown for authorization-style refusals that must leave an audit record even though the write rolls back. */
export class DeniedError extends HubError {
  constructor(
    status: number,
    code: string,
    message: string,
    readonly auditRecord: Parameters<typeof audit>[1],
  ) {
    super(status, code, message);
  }
}

export interface ApprovalRow {
  id: string;
  project_id: string;
  task_id: string;
  action_type: string;
  payload: Record<string, unknown>;
  payload_hash: string;
  base_revision: number;
  state: string;
  requested_by: string;
  approver: string | null;
  decision_reason: string | null;
  invalidation_reason: string | null;
  consumed_at: Date | null;
  requested_at: Date;
  expires_at: Date;
  decided_at: Date | null;
}

export function serializeApproval(row: ApprovalRow): Record<string, unknown> {
  return {
    id: row.id,
    project_id: row.project_id,
    task_id: row.task_id,
    capability: row.action_type,
    state: row.state,
    payload: row.payload,
    payload_hash: row.payload_hash,
    base_revision: String(row.base_revision),
    requester: row.requested_by,
    approver: row.approver,
    decision_reason: row.decision_reason,
    invalidation_reason: row.invalidation_reason,
    consumed: row.consumed_at !== null,
    requested_at: row.requested_at.toISOString(),
    expires_at: row.expires_at.toISOString(),
    decided_at: row.decided_at?.toISOString() ?? null,
  };
}

/** Closes every open or unused approval for the task, e.g. after it changed state or content. */
export async function invalidateOpenApprovals(tx: Tx, taskId: string, reason: string): Promise<void> {
  await tx.query(
    `UPDATE approval_requests SET state = 'invalidated', invalidation_reason = $2
      WHERE task_id = $1 AND (state = 'pending' OR (state = 'approved' AND consumed_at IS NULL))`,
    [taskId, reason],
  );
}

/**
 * For a task driven by a workflow run, completion means publishing the run's task branch at the
 * exact commit that passed verification and review. Manual tasks (no run) get no effect.
 */
async function publishEffect(tx: Tx, taskId: string): Promise<PublishEffect | undefined> {
  const { rows } = await tx.query<{
    run_id: string;
    repository_url: string | null;
    outputs: Record<string, unknown> | null;
  }>(
    `SELECT r.id AS run_id, p.repository_url, e.outputs
       FROM workflow_runs r
       JOIN projects p ON p.id = r.project_id
       JOIN executions e ON e.workflow_run_id = r.id AND e.status = 'succeeded'
      WHERE r.task_id = $1 AND r.status = 'running' AND e.outputs ? 'branch' AND e.outputs->>'branch' IS NOT NULL
      ORDER BY e.finished_at DESC LIMIT 1`,
    [taskId],
  );
  const row = rows[0];
  const branch = row?.outputs?.branch;
  const head = row?.outputs?.head_sha;
  if (!row?.repository_url || typeof branch !== "string" || typeof head !== "string") return undefined;
  return {
    kind: "publish_branch",
    repository_url: row.repository_url,
    branch,
    head_sha: head,
    workflow_run_id: row.run_id,
  };
}

/** Opens one pending approval per approval-gated action leaving the task's current state. */
export async function openApprovals(
  tx: Tx,
  task: { id: string; project_id: string; status: string; version: number },
  requestedBy: string,
): Promise<void> {
  for (const transition of allowedTransitions(task.status).filter((t) => t.approval_required)) {
    const effect =
      transition.action === "approve_completion_action" ? await publishEffect(tx, task.id) : undefined;
    const payload = approvalPayload(task.id, transition.action, task.status, task.version, effect);
    await tx.query(
      `INSERT INTO approval_requests (id, project_id, task_id, action_type, payload, payload_hash, base_revision,
         requested_by, expires_at)
       VALUES ($1,$2,$3,$4,$5,$6,$7,$8, now() + make_interval(hours => $9))`,
      [
        `apr_${randomBytes(12).toString("hex")}`,
        task.project_id,
        task.id,
        transition.action,
        payload,
        approvalHash(payload),
        task.version,
        requestedBy,
        APPROVAL_TTL_HOURS,
      ],
    );
  }
}

/** Records a human decision. Self-approval and decisions on expired or closed requests are refused. */
export async function decideApproval(
  tx: Tx,
  principal: Principal,
  approvalId: string,
  decision: "approved" | "denied",
  reason: string | undefined,
  correlationId: string,
): Promise<ApprovalRow> {
  const { rows } = await tx.query<ApprovalRow & { organization_id: string }>(
    `SELECT a.*, p.organization_id FROM approval_requests a JOIN projects p ON p.id = a.project_id
      WHERE a.id = $1 FOR UPDATE OF a`,
    [approvalId],
  );
  const approval = rows[0];
  const role = approval ? await projectRole(tx, approval.project_id, principal.id) : null;
  if (!approval || !role) {
    throw new HubError(404, "not_found", "approval not found");
  }
  const deny = (status: number, code: string, message: string) =>
    new DeniedError(status, code, message, {
      organizationId: approval.organization_id,
      projectId: approval.project_id,
      actor: principal,
      action: `approval.${decision === "approved" ? "approve" : "reject"}`,
      targetType: "approval",
      targetId: approval.id,
      decision: "deny",
      correlationId,
      payload: { code, approval_id: approval.id },
    });
  if (principal.type !== "user" || !roleAllows(role.role, "approval.decide")) {
    throw deny(403, "forbidden", "approvals are decided by a human with approval.decide");
  }
  if (approval.requested_by === principal.id) {
    throw deny(403, "self_approval", "the requester cannot decide their own approval");
  }
  if (approval.state !== "pending") {
    throw deny(409, "approval_closed", `approval is ${approval.state}`);
  }
  if (approval.expires_at.getTime() <= Date.now()) {
    await tx.query("UPDATE approval_requests SET state = 'expired' WHERE id = $1", [approval.id]);
    throw deny(409, "approval_expired", "approval has expired");
  }
  const updated = await tx.query<ApprovalRow>(
    `UPDATE approval_requests SET state = $2, approver = $3, decision_reason = $4, decided_at = now()
      WHERE id = $1 RETURNING *`,
    [approval.id, decision, principal.id, reason ?? null],
  );
  await audit(tx, {
    organizationId: approval.organization_id,
    projectId: approval.project_id,
    actor: principal,
    action: `approval.${decision === "approved" ? "approve" : "reject"}`,
    targetType: "approval",
    targetId: approval.id,
    decision: "approval",
    correlationId,
    payload: { approval_id: approval.id, payload_hash: approval.payload_hash, reason: reason ?? null },
  });
  return updated.rows[0] as ApprovalRow;
}

/**
 * Verifies that an approval authorizes exactly this action on this task at its current version, then
 * marks it consumed so it cannot be used twice.
 */
export async function consumeApproval(
  tx: Tx,
  approvalId: string,
  task: { id: string; project_id: string; status: string; version: number },
  action: string,
): Promise<string | null> {
  const { rows } = await tx.query<ApprovalRow>("SELECT * FROM approval_requests WHERE id = $1 FOR UPDATE", [
    approvalId,
  ]);
  const approval = rows[0];
  const effect = (approval?.payload as { effect?: PublishEffect } | undefined)?.effect;
  const expected = approvalHash(approvalPayload(task.id, action, task.status, task.version, effect));
  if (!approval || approval.task_id !== task.id || approval.project_id !== task.project_id) {
    return "approval does not belong to this task";
  }
  if (approval.state !== "approved") {
    return `approval is ${approval.state}`;
  }
  if (approval.consumed_at) {
    return "approval was already used";
  }
  if (approval.payload_hash !== expected) {
    return "approval was granted for a different action or task version";
  }
  await tx.query("UPDATE approval_requests SET consumed_at = now() WHERE id = $1", [approval.id]);
  return null;
}
