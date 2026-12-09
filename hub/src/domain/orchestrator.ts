import type { Principal } from "../auth/authenticator.js";
import type { PublishEffect } from "./approvals.js";
import type { ExecutionRow } from "./runs.js";
import { resolveTransition } from "./stateMachine.js";
import { HubError, type Tx } from "./store.js";
import { applyTransition } from "./transitions.js";

/**
 * Which task action a successful step performs. A proposal for the feature-delivery template: the
 * kit defines the steps and the task state machine but not how one drives the other.
 */
const ON_SUCCESS: Record<string, string> = {
  intake: "begin_exploration",
  plan: "submit_plan",
  implement: "submit_for_verification",
  verify: "verification_passed",
  review: "review_accepted",
};

async function taskStatus(tx: Tx, taskId: string): Promise<string> {
  const { rows } = await tx.query<{ status: string }>("SELECT status FROM tasks WHERE id = $1", [taskId]);
  return rows[0]?.status ?? "";
}

/** Run start moves a queued task into preparation. Tasks already further along are left alone. */
export async function onRunStarted(
  tx: Tx,
  principal: Principal,
  taskId: string,
  runId: string,
  correlationId: string,
): Promise<void> {
  if (resolveTransition(await taskStatus(tx, taskId), "start_preparation").ok) {
    await applyTransition(tx, principal, { taskId, action: "start_preparation", runId }, correlationId);
  }
}

/**
 * Advances the task after a step finished. Only successes move it, and only along transitions the
 * state machine allows from where the task is now, so manual transitions and the run cannot fight.
 * Failures leave the task where it is for a human to decide (retry with a new run, block, or fail).
 */
export async function onStepCompleted(
  tx: Tx,
  principal: Principal,
  execution: ExecutionRow,
  outputs: Record<string, unknown> | undefined,
  correlationId: string,
): Promise<void> {
  if (execution.status !== "succeeded") return;
  if (execution.approval_before === "action_bound_human") {
    await completeAction(tx, principal, execution, outputs, correlationId);
    return;
  }
  const action = ON_SUCCESS[execution.action];
  if (action && resolveTransition(await taskStatus(tx, execution.task_id), action).ok) {
    await applyTransition(
      tx,
      principal,
      { taskId: execution.task_id, action, runId: execution.workflow_run_id },
      correlationId,
    );
  }
}

/**
 * The handoff reported what it published. It must be exactly the approved effect; then the approval
 * is consumed by approve_completion_action and the task completes.
 */
async function completeAction(
  tx: Tx,
  principal: Principal,
  execution: ExecutionRow,
  outputs: Record<string, unknown> | undefined,
  correlationId: string,
): Promise<void> {
  const { rows } = await tx.query<{ id: string; effect: PublishEffect }>(
    `SELECT id, payload->'effect' AS effect FROM approval_requests
      WHERE task_id = $1 AND action_type = 'approve_completion_action' AND state = 'approved'
        AND consumed_at IS NULL AND payload->'effect'->>'workflow_run_id' = $2
      ORDER BY decided_at DESC LIMIT 1 FOR UPDATE`,
    [execution.task_id, execution.workflow_run_id],
  );
  const approval = rows[0];
  const published = (outputs?.published ?? {}) as Partial<PublishEffect>;
  if (
    !approval ||
    published.branch !== approval.effect.branch ||
    published.head_sha !== approval.effect.head_sha ||
    published.repository_url !== approval.effect.repository_url
  ) {
    throw new HubError(409, "effect_mismatch", "the handoff did not publish exactly the approved effect");
  }
  await applyTransition(
    tx,
    principal,
    {
      taskId: execution.task_id,
      action: "approve_completion_action",
      approvalId: approval.id,
      runId: execution.workflow_run_id,
    },
    correlationId,
  );
}
