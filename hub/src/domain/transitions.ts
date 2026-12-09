import type { Principal } from "../auth/authenticator.js";
import { consumeApproval, DeniedError, invalidateOpenApprovals, openApprovals } from "./approvals.js";
import { releasePlanGate } from "./runs.js";
import { isTerminal, resolveTransition } from "./stateMachine.js";
import { audit, HubError, requireProjectPermission, serializeTask, sha256, type Tx } from "./store.js";

export interface TransitionRequest {
  taskId: string;
  action: string;
  reason?: string | undefined;
  approvalId?: string | undefined;
  runId?: string | undefined;
  expectedVersion?: number | undefined;
}

/**
 * Applies one state-machine action under a row lock.
 *
 * Approval-gated actions need an approval_id whose request was approved by a human, is unused,
 * and was granted for exactly this action on this task at its current version. Whoever applies
 * it only needs task.write; the human decision is the approval itself. Refusals are audited even
 * though the transaction rolls back.
 */
export async function applyTransition(
  tx: Tx,
  principal: Principal,
  request: TransitionRequest,
  correlationId: string,
): Promise<Record<string, unknown>> {
  const { rows } = await tx.query<{ id: string; project_id: string; status: string; version: number }>(
    "SELECT id, project_id, status, version FROM tasks WHERE id = $1 FOR UPDATE",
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
    const problem = request.approvalId
      ? await consumeApproval(tx, request.approvalId, task, transition.action)
      : "an approved approval_id is required";
    if (problem) {
      throw new DeniedError(403, "approval_required", `${transition.action}: ${problem}`, {
        organizationId,
        projectId: task.project_id,
        actor: principal,
        action: `task.transition.${transition.action}`,
        targetType: "task",
        targetId: task.id,
        decision: "deny",
        correlationId,
        payload: { reason: problem, approval_id: request.approvalId ?? null },
      });
    }
  }
  const payload = {
    task_id: task.id,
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
      task.id,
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
    [task.id, transition.to],
  );
  const row = updated.rows[0] as { id: string; project_id: string; status: string; version: number };
  await invalidateOpenApprovals(tx, task.id, `task moved ${transition.from} -> ${transition.to}`);
  await openApprovals(tx, row, principal.id);
  await releasePlanGate(tx, task.id, row.status);
  await audit(tx, {
    organizationId,
    projectId: task.project_id,
    actor: principal,
    action: `task.transition.${transition.action}`,
    targetType: "task",
    targetId: task.id,
    decision: transition.approval_required ? "approval" : "allow",
    correlationId,
    payload: { ...payload, action_payload_sha256: payloadSha },
  });
  return { ...serializeTask(updated.rows[0]), terminal: isTerminal(transition.to) };
}
