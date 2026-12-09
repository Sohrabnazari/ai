import { createHash, randomBytes } from "node:crypto";
import type pg from "pg";
import type { Principal } from "../auth/authenticator.js";
import { roleAllows, roles } from "../auth/permissions.js";
import registry from "../contracts/agent-workflows.json" with { type: "json" };
import featureDelivery from "../contracts/workflows/feature-delivery.json" with { type: "json" };
import type { PublishEffect } from "./approvals.js";
import {
  chainFor,
  effectiveSettings,
  enforce,
  grantedCapabilities,
  recordDecision,
  resolve,
} from "./autonomy.js";
import type { Capability, Snapshot } from "./policy.js";
import {
  type AgentSelection,
  type ProviderStatus,
  type RoutingDecision,
  route,
  routingPolicy,
} from "./routing.js";
import { normalizeScope, scopesOverlap } from "./scope.js";
import { isTerminal } from "./stateMachine.js";
import { audit, HubError, requireProjectPermission, type Tx } from "./store.js";

// ------------------------------------------------------------------- templates

export interface WorkflowStep {
  id: string;
  agent_id: string;
  action: string;
  depends_on: string[];
  write_scope: string;
  approval_before: string;
  max_attempts: number;
}

interface WorkflowTemplate {
  id: string;
  version: string;
  steps: WorkflowStep[];
}

/** Workflow files vendored from the kit, keyed by the path the kit registry gives them. */
const vendored: Record<string, WorkflowTemplate> = {
  "packs/agent-intelligence/workflows/feature-delivery.json": featureDelivery,
};

function validateDag(template: WorkflowTemplate): void {
  const ids = new Set(template.steps.map((step) => step.id));
  const visiting = new Set<string>();
  const done = new Set<string>();
  const byId = new Map(template.steps.map((step) => [step.id, step]));
  const visit = (id: string): void => {
    if (done.has(id)) return;
    if (visiting.has(id)) throw new Error(`workflow ${template.id} has a dependency cycle at ${id}`);
    visiting.add(id);
    for (const dep of byId.get(id)?.depends_on ?? []) {
      if (!ids.has(dep)) throw new Error(`workflow ${template.id} step ${id} depends on unknown ${dep}`);
      visit(dep);
    }
    visiting.delete(id);
    done.add(id);
  };
  for (const id of ids) visit(id);
}

export const templates: ReadonlyMap<string, WorkflowTemplate> = new Map(
  registry.workflows.map((entry) => {
    const template = vendored[entry.path];
    if (!template || template.id !== entry.id || template.version !== entry.version) {
      throw new Error(`workflow ${entry.id}@${entry.version} is registered but not vendored`);
    }
    validateDag(template);
    return [`${entry.id}@${entry.version}`, template] as const;
  }),
);

// ---------------------------------------------------------------------- helpers

export const LEASE_SECONDS = { min: 15, max: 900, default: 120 } as const;
const PLAN_APPROVED_STATES = new Set([
  "implementing",
  "verifying",
  "awaiting_review",
  "awaiting_action_approval",
]);

/** Roles that may dispatch agents; workers claim only from projects where they hold one. */
const DISPATCH_ROLES = roles.filter((role) => roleAllows(role, "agent.dispatch"));
const token = () => randomBytes(24).toString("base64url");
const tokenHash = (value: string) => createHash("sha256").update(value).digest("hex");
const id = (prefix: "run" | "exe") => `${prefix}_${randomBytes(12).toString("hex")}`;

/** A step whose dependencies all succeeded is ready unless a human gate still applies. */
function readiness(approvalBefore: string, taskStatus: string): "ready" | "awaiting_approval" {
  if (approvalBefore === "none") return "ready";
  if (approvalBefore === "human_plan" && PLAN_APPROVED_STATES.has(taskStatus)) return "ready";
  // action_bound_human gates are decided by the H4 orchestrator; until then they wait.
  return "awaiting_approval";
}

export interface ExecutionRow {
  id: string;
  workflow_run_id: string;
  project_id: string;
  task_id: string;
  step_id: string;
  agent_role: string;
  action: string;
  write_scope: string;
  approval_before: string;
  depends_on: string[];
  max_attempts: number;
  attempt: number;
  status: string;
  cancel_requested: boolean;
  provider_id: string | null;
  model_id: string | null;
  worker_id: string | null;
  lease_token: string | null;
  lease_expires_at: Date | null;
  started_at: Date | null;
  finished_at: Date | null;
  termination_reason: string | null;
  outputs: unknown;
  policy_settings?: unknown;
  policy_snapshot?: unknown;
}

export function serializeExecution(row: ExecutionRow): Record<string, unknown> {
  const { lease_token: _secret, ...rest } = row;
  return {
    ...rest,
    lease_expires_at: row.lease_expires_at?.toISOString() ?? null,
    started_at: row.started_at?.toISOString() ?? null,
    finished_at: row.finished_at?.toISOString() ?? null,
  };
}

// ------------------------------------------------------------------- user side

/** Parallel tasks in one repository need disjoint write scopes (registry/workspace-orchestration.json). */
async function assertDisjointScopes(tx: Tx, projectId: string, taskId: string): Promise<void> {
  const owned = await tx.query<{ owner_files: string[] }>("SELECT owner_files FROM tasks WHERE id = $1", [
    taskId,
  ]);
  const mine = owned.rows[0]?.owner_files ?? [];
  try {
    mine.forEach(normalizeScope);
  } catch (error) {
    throw new HubError(422, "invalid_owner_files", (error as Error).message);
  }
  const others = await tx.query<{ task_id: string; owner_files: string[] }>(
    `SELECT r.task_id, t.owner_files FROM workflow_runs r JOIN tasks t ON t.id = r.task_id
      WHERE r.project_id = $1 AND r.status = 'running' AND r.task_id <> $2`,
    [projectId, taskId],
  );
  const clash = others.rows.find((other) => scopesOverlap(mine, other.owner_files));
  if (clash) {
    throw new HubError(409, "owner_files_conflict", `owner files overlap with running task ${clash.task_id}`);
  }
}

export async function createRun(
  tx: Tx,
  principal: Principal,
  taskId: string,
  templateId: string,
  templateVersion: string,
  correlationId: string,
): Promise<Record<string, unknown>> {
  const { rows } = await tx.query<{ project_id: string; status: string }>(
    "SELECT project_id, status FROM tasks WHERE id = $1 FOR UPDATE",
    [taskId],
  );
  const task = rows[0];
  if (!task) throw new HubError(404, "not_found", "task not found");
  const orgId = await requireProjectPermission(tx, principal, task.project_id, "agent.dispatch");
  // Role permission says who may dispatch; the autonomy policy says whether dispatch happens at all.
  await enforce(tx, principal, task.project_id, taskId, "agent.dispatch", correlationId);
  if (isTerminal(task.status)) throw new HubError(409, "terminal_state", `task is ${task.status}`);
  const template = templates.get(`${templateId}@${templateVersion}`);
  if (!template) throw new HubError(422, "unknown_template", `no workflow ${templateId}@${templateVersion}`);

  await assertDisjointScopes(tx, task.project_id, taskId);

  const runId = id("run");
  try {
    await tx.query("SAVEPOINT create_run");
    await tx.query(
      `INSERT INTO workflow_runs (id, project_id, task_id, template_id, template_version, requested_by)
       VALUES ($1,$2,$3,$4,$5,$6)`,
      [runId, task.project_id, taskId, templateId, templateVersion, principal.id],
    );
  } catch (error) {
    if ((error as { code?: string }).code === "23505") {
      await tx.query("ROLLBACK TO SAVEPOINT create_run");
      throw new HubError(409, "run_active", "the task already has a running workflow");
    }
    throw error;
  }
  for (const step of template.steps) {
    const status = step.depends_on.length ? "pending" : readiness(step.approval_before, task.status);
    await tx.query(
      `INSERT INTO executions (id, workflow_run_id, project_id, task_id, step_id, agent_role, action, write_scope,
         approval_before, depends_on, max_attempts, status)
       VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12)`,
      [
        id("exe"),
        runId,
        task.project_id,
        taskId,
        step.id,
        step.agent_id,
        step.action,
        step.write_scope,
        step.approval_before,
        JSON.stringify(step.depends_on),
        step.max_attempts,
        status,
      ],
    );
  }
  await audit(tx, {
    organizationId: orgId,
    projectId: task.project_id,
    actor: principal,
    action: "workflow_run.create",
    targetType: "workflow_run",
    targetId: runId,
    decision: "allow",
    correlationId,
    payload: { task_id: taskId, template_id: templateId, template_version: templateVersion },
  });
  return getRun(tx, runId);
}

export async function getRun(db: Tx | pg.Pool, runId: string): Promise<Record<string, unknown>> {
  const { rows } = await db.query("SELECT * FROM workflow_runs WHERE id = $1", [runId]);
  const run = rows[0];
  if (!run) throw new HubError(404, "not_found", "workflow run not found");
  const steps = await db.query<ExecutionRow>(
    "SELECT * FROM executions WHERE workflow_run_id = $1 ORDER BY step_id",
    [runId],
  );
  return {
    ...run,
    created_at: run.created_at.toISOString(),
    finished_at: run.finished_at?.toISOString() ?? null,
    executions: steps.rows.map(serializeExecution),
  };
}

/** Queued work is cancelled at once; leased work is asked to stop and confirms via complete(). */
export async function cancelExecution(
  tx: Tx,
  principal: Principal,
  executionId: string,
  correlationId: string,
): Promise<Record<string, unknown>> {
  const execution = await lockExecution(tx, executionId);
  const orgId = await requireProjectPermission(tx, principal, execution.project_id, "agent.dispatch");
  if (["pending", "ready", "awaiting_approval"].includes(execution.status)) {
    await tx.query(
      "UPDATE executions SET status = 'cancelled', finished_at = now(), termination_reason = 'cancelled' WHERE id = $1",
      [executionId],
    );
    await settleRun(tx, execution.workflow_run_id);
  } else if (execution.status === "leased") {
    await tx.query("UPDATE executions SET cancel_requested = true WHERE id = $1", [executionId]);
  } else {
    throw new HubError(409, "execution_finished", `execution is ${execution.status}`);
  }
  await audit(tx, {
    organizationId: orgId,
    projectId: execution.project_id,
    actor: principal,
    action: "execution.cancel",
    targetType: "execution",
    targetId: executionId,
    decision: "allow",
    correlationId,
    payload: { previous_status: execution.status },
  });
  return serializeExecution(await lockExecution(tx, executionId));
}

/** The approved, unused completion approval whose effect belongs to this execution's run. */
async function approvedEffect(
  tx: Tx,
  execution: { task_id: string; workflow_run_id: string },
): Promise<(PublishEffect & { approval_id: string }) | null> {
  const { rows } = await tx.query<{ id: string; effect: PublishEffect }>(
    `SELECT id, payload->'effect' AS effect FROM approval_requests
      WHERE task_id = $1 AND action_type = 'approve_completion_action' AND state = 'approved'
        AND consumed_at IS NULL AND payload->'effect'->>'workflow_run_id' = $2
      ORDER BY decided_at DESC LIMIT 1`,
    [execution.task_id, execution.workflow_run_id],
  );
  const row = rows[0];
  return row ? { ...row.effect, approval_id: row.id } : null;
}

/** After a human approves a completion action, the run's action-bound step may run that effect. */
export async function releaseActionGate(tx: Tx, taskId: string): Promise<void> {
  const { rows } = await tx.query<ExecutionRow>(
    `SELECT e.* FROM executions e
      WHERE e.task_id = $1 AND e.status = 'awaiting_approval' AND e.approval_before = 'action_bound_human'
        AND NOT EXISTS (
          SELECT 1 FROM executions d
           WHERE d.workflow_run_id = e.workflow_run_id AND e.depends_on ? d.step_id AND d.status <> 'succeeded')
      FOR UPDATE OF e`,
    [taskId],
  );
  for (const row of rows) {
    if (await approvedEffect(tx, row)) {
      await tx.query("UPDATE executions SET status = 'ready' WHERE id = $1", [row.id]);
    }
  }
}

/** Called after a task transition: plan approval releases steps gated on it. */
export async function releasePlanGate(tx: Tx, taskId: string, taskStatus: string): Promise<void> {
  if (!PLAN_APPROVED_STATES.has(taskStatus)) return;
  await tx.query(
    `UPDATE executions e SET status = 'ready'
      WHERE e.task_id = $1 AND e.status = 'awaiting_approval' AND e.approval_before = 'human_plan'
        AND NOT EXISTS (
          SELECT 1 FROM executions d
           WHERE d.workflow_run_id = e.workflow_run_id AND e.depends_on ? d.step_id AND d.status <> 'succeeded')`,
    [taskId],
  );
}

// ----------------------------------------------------------------- worker side

async function lockExecution(tx: Tx, executionId: string): Promise<ExecutionRow> {
  const { rows } = await tx.query<ExecutionRow>("SELECT * FROM executions WHERE id = $1 FOR UPDATE", [
    executionId,
  ]);
  const row = rows[0];
  if (!row) throw new HubError(404, "not_found", "execution not found");
  return row;
}

/** Leases are bearer secrets held by one worker; only their hash is stored. */
async function lockLeased(tx: Tx, executionId: string, leaseToken: string): Promise<ExecutionRow> {
  const row = await lockExecution(tx, executionId);
  if (row.status !== "leased" || row.lease_token !== tokenHash(leaseToken)) {
    throw new HubError(409, "lease_lost", "lease is not held by this token");
  }
  if (row.lease_expires_at && row.lease_expires_at.getTime() <= Date.now()) {
    throw new HubError(409, "lease_expired", "lease expired");
  }
  return row;
}

export interface ClaimResult {
  execution: Record<string, unknown>;
  lease_token: string;
  job: Record<string, unknown>;
}

const CLAIM_SCAN = 20;

type Settings = ReturnType<typeof effectiveSettings>;

const numberLimit = (value: unknown): number | null =>
  typeof value === "number" && Number.isFinite(value) ? value : null;

async function taskApiSpend(db: Tx, taskId: string): Promise<number> {
  const spend = await db.query<{ usd: string | null }>(
    "SELECT sum(api_cost_usd)::text AS usd FROM usage_records WHERE task_id = $1",
    [taskId],
  );
  return Number(spend.rows[0]?.usd ?? 0);
}

/** API spend past `max_cost` (USD only: usage records are in USD; other currencies are not converted). */
function overBudget(limits: Record<string, unknown>, apiSpendUsd: number): boolean {
  const maxCost = numberLimit(limits.max_cost);
  return maxCost !== null && (limits.currency ?? "USD") === "USD" && apiSpendUsd > maxCost;
}

/** The step's wall-clock limit: the task's own timeout, never longer than the policy's `timeout_minutes`. */
function capTimeout(executionPolicy: Record<string, unknown>, limits: Record<string, unknown>) {
  const minutes = numberLimit(limits.timeout_minutes);
  const own = numberLimit(executionPolicy.timeout_seconds);
  if (minutes === null || own === null) return executionPolicy;
  return { ...executionPolicy, timeout_seconds: Math.max(1, Math.min(own, minutes * 60)) };
}

/** Attempts allowed: the template's `max_attempts`, capped by the policy's `max_retries` (+1 first try). */
function attemptLimit(execution: ExecutionRow): number {
  const retries = numberLimit((execution.policy_settings as Settings | null)?.limits?.max_retries);
  return retries === null ? execution.max_attempts : Math.min(execution.max_attempts, retries + 1);
}

/**
 * The policy snapshot an attempt would run on, or null when policy forbids running it now. "approval"
 * is already satisfied for claims: a human started the run (dispatch), approved the plan (writes) and
 * approves the completion effect (push); only "deny" stops a claim.
 */
async function claimPolicy(
  tx: Tx,
  principal: Principal,
  execution: ExecutionRow,
): Promise<{ snapshot: Snapshot; settings: Settings } | null> {
  const chain = await chainFor(tx, execution.project_id, execution.task_id);
  const snap = resolve(chain, "agent");
  const settings = effectiveSettings(chain.layers);
  const needed: Capability[] = ["agent.dispatch"];
  if (execution.write_scope !== "none") needed.push("repository.write");
  if (execution.approval_before === "action_bound_human") needed.push("git.push");
  const denied = needed.filter((capability) => snap.decisions[capability] === "deny");
  if (denied.length === 0) return { snapshot: snap, settings };
  await recordDecision(tx, {
    organizationId: chain.organizationId,
    projectId: execution.project_id,
    executionId: execution.id,
    kind: "enforcement",
    capability: denied[0] as string,
    decision: "deny",
    detail: { denied, policies: snap.policies, refused: "claim" },
    digest: snap.digest,
    actor: principal,
  });
  return null;
}

/**
 * Leases one ready execution. A worker that advertises providers only gets work some provider can
 * route under policy, and the decision (with every rejected candidate) is stored per attempt. A worker
 * that advertises none is a command-only worker (the deterministic H2 handler) and runs no model.
 */
export async function claim(
  tx: Tx,
  principal: Principal,
  workerId: string,
  providers: ProviderStatus[],
  leaseSeconds: number,
): Promise<ClaimResult | null> {
  if (principal.type !== "service")
    throw new HubError(403, "forbidden", "only worker services can claim work");
  await tx.query(
    `INSERT INTO workers (id, providers, last_seen) VALUES ($1, $2, now())
     ON CONFLICT (id) DO UPDATE SET providers = excluded.providers, last_seen = now()`,
    [workerId, JSON.stringify(providers)],
  );
  // Only projects whose organization (or project) grants this worker agent.dispatch.
  const { rows } = await tx.query<ExecutionRow>(
    `SELECT e.* FROM executions e
       JOIN projects p ON p.id = e.project_id
       LEFT JOIN project_memberships pm ON pm.project_id = p.id AND pm.user_id = $1
       LEFT JOIN organization_memberships om ON om.organization_id = p.organization_id AND om.user_id = $1
      WHERE e.status = 'ready' AND coalesce(pm.role, om.role)::text = ANY($2)
      ORDER BY e.workflow_run_id, e.step_id
      LIMIT $3 FOR UPDATE OF e SKIP LOCKED`,
    [principal.id, DISPATCH_ROLES, CLAIM_SCAN],
  );
  for (const execution of rows) {
    const policy = await claimPolicy(tx, principal, execution);
    if (!policy) continue;
    const { limits, agent_selection } = policy.settings;
    // Profile and policy limits: the project's concurrency cap and the task's spend ceiling.
    const maxParallel = numberLimit(limits.max_parallel_agents);
    if (maxParallel !== null) {
      const busy = await tx.query<{ n: number }>(
        "SELECT count(*)::int AS n FROM executions WHERE project_id = $1 AND status = 'leased'",
        [execution.project_id],
      );
      if ((busy.rows[0]?.n ?? 0) >= maxParallel) continue;
    }
    const apiSpendUsd = await taskApiSpend(tx, execution.task_id);
    if (overBudget(limits, apiSpendUsd)) continue;
    let decision: RoutingDecision | null = null;
    // Action-bound steps (handoff) run a fixed, approved side effect, never a model.
    if (providers.length > 0 && execution.approval_before !== "action_bound_human") {
      decision = route({
        action: execution.action,
        advertised: providers,
        apiSpendUsd,
        ...(agent_selection ? { selection: agent_selection as AgentSelection } : {}),
      });
      if (!decision.selected) continue;
    }
    return lease(tx, execution, workerId, leaseSeconds, decision, policy.snapshot, policy.settings);
  }
  return null;
}

async function lease(
  tx: Tx,
  execution: ExecutionRow,
  workerId: string,
  leaseSeconds: number,
  decision: RoutingDecision | null,
  policy: Snapshot,
  settings: Settings,
): Promise<ClaimResult> {
  const leaseToken = token();
  const updated = await tx.query<ExecutionRow>(
    `UPDATE executions SET status = 'leased', worker_id = $2, lease_token = $3, attempt = attempt + 1,
            lease_expires_at = now() + make_interval(secs => $4), started_at = coalesce(started_at, now()),
            provider_id = $5, model_id = $6, policy_snapshot = $7, policy_settings = $8
      WHERE id = $1 RETURNING *`,
    [
      execution.id,
      workerId,
      tokenHash(leaseToken),
      leaseSeconds,
      decision?.selected?.provider_id ?? null,
      decision?.selected?.model_id ?? null,
      policy,
      settings,
    ],
  );
  const row = updated.rows[0] as ExecutionRow;
  const { rows: org } = await tx.query<{ organization_id: string }>(
    "SELECT organization_id FROM projects WHERE id = $1",
    [row.project_id],
  );
  // The attempt runs on this snapshot; later policy edits do not change it (docs/autonomy-policy-and-execution.md).
  await recordDecision(tx, {
    organizationId: org[0]?.organization_id ?? "",
    projectId: row.project_id,
    executionId: row.id,
    attempt: row.attempt,
    kind: "snapshot",
    detail: {
      policies: policy.policies,
      operating_mode: policy.operating_mode,
      autonomy_level: policy.autonomy_level,
    },
    digest: policy.digest,
    actor: { id: workerId, type: "service" },
  });
  await tx.query(
    `INSERT INTO execution_attempts (execution_id, attempt, worker_id, provider_id, model_id) VALUES ($1,$2,$3,$4,$5)`,
    [row.id, row.attempt, workerId, row.provider_id, row.model_id],
  );
  const effect =
    execution.approval_before === "action_bound_human" ? await approvedEffect(tx, execution) : null;
  if (decision?.selected) {
    await tx.query(
      `INSERT INTO routing_decisions (execution_id, attempt, policy_id, task_class, selected_provider, selected_model, candidates)
       VALUES ($1,$2,$3,$4,$5,$6,$7)`,
      [
        row.id,
        row.attempt,
        decision.policy_id,
        decision.task_class,
        decision.selected.provider_id,
        decision.selected.model_id,
        JSON.stringify(decision.candidates),
      ],
    );
  }
  const context = await tx.query<{
    repository_url: string | null;
    default_branch: string;
    execution_policy: Record<string, unknown>;
    title: string;
    requested_outcome: string;
    acceptance_criteria: unknown;
    owner_files: string[];
  }>(
    `SELECT p.repository_url, p.default_branch, t.execution_policy, t.title, t.requested_outcome, t.acceptance_criteria,
            t.owner_files
       FROM tasks t JOIN projects p ON p.id = t.project_id WHERE t.id = $1`,
    [execution.task_id],
  );
  const job = context.rows[0];
  return {
    execution: serializeExecution(row),
    lease_token: leaseToken,
    // The job envelope: everything the worker may act on, and nothing else (no credentials).
    job: {
      repository_url: job?.repository_url ?? null,
      base_ref: job?.default_branch ?? "main",
      execution_policy: capTimeout(job?.execution_policy ?? {}, settings.limits),
      task: {
        title: job?.title ?? "",
        requested_outcome: job?.requested_outcome ?? "",
        acceptance_criteria: job?.acceptance_criteria ?? [],
        owner_files: job?.owner_files ?? [],
      },
      provider: decision?.selected ?? null,
      // What this attempt may do: the snapshot's decisions and any grants still valid for it.
      policy: {
        digest: policy.digest,
        decisions: policy.decisions,
        granted: await grantedCapabilities(tx, row.id, policy.digest),
      },
      // Only for action-bound steps: the exact side effect a human approved, and nothing more.
      effect,
    },
  };
}

export async function heartbeat(
  tx: Tx,
  executionId: string,
  leaseToken: string,
  leaseSeconds: number,
): Promise<{ lease_expires_at: string; cancel_requested: boolean; granted_capabilities: string[] }> {
  const execution = await lockLeased(tx, executionId, leaseToken);
  const { rows } = await tx.query<{ lease_expires_at: Date; cancel_requested: boolean }>(
    `UPDATE executions SET lease_expires_at = now() + make_interval(secs => $2)
      WHERE id = $1 RETURNING lease_expires_at, cancel_requested`,
    [executionId, leaseSeconds],
  );
  const row = rows[0] as { lease_expires_at: Date; cancel_requested: boolean };
  const digest = (execution.policy_snapshot as Snapshot | null | undefined)?.digest ?? null;
  return {
    lease_expires_at: row.lease_expires_at.toISOString(),
    cancel_requested: row.cancel_requested,
    // Grants a human made since the claim; the worker re-checks them before a gated command.
    granted_capabilities: await grantedCapabilities(tx, executionId, digest),
  };
}

export interface WorkerEvent {
  sequence: number;
  event_type: string;
  payload: Record<string, unknown>;
  occurred_at: string;
}

/** Idempotent by sequence: a retried batch neither duplicates nor overwrites stored events. */
export async function appendEvents(
  tx: Tx,
  executionId: string,
  leaseToken: string,
  events: WorkerEvent[],
): Promise<{ stored: number }> {
  const execution = await lockLeased(tx, executionId, leaseToken);
  let stored = 0;
  for (const event of events) {
    const result = await tx.query(
      `INSERT INTO execution_events (execution_id, sequence, attempt, event_type, payload, occurred_at)
       VALUES ($1,$2,$3,$4,$5,$6) ON CONFLICT (execution_id, sequence) DO NOTHING`,
      [executionId, event.sequence, execution.attempt, event.event_type, event.payload, event.occurred_at],
    );
    stored += result.rowCount ?? 0;
  }
  return { stored };
}

export async function complete(
  tx: Tx,
  executionId: string,
  leaseToken: string,
  outcome: "succeeded" | "failed" | "cancelled",
  outputs: Record<string, unknown> | undefined,
  reason: string | undefined,
): Promise<Record<string, unknown>> {
  const execution = await lockLeased(tx, executionId, leaseToken);
  if (outcome === "cancelled" && !execution.cancel_requested) {
    throw new HubError(
      409,
      "cancel_not_requested",
      "a worker may only report cancelled after a cancel request",
    );
  }
  if (outcome === "failed" && execution.attempt < attemptLimit(execution) && !execution.cancel_requested) {
    await tx.query(
      `UPDATE executions SET status = 'ready', lease_token = NULL, lease_expires_at = NULL,
              termination_reason = $2 WHERE id = $1`,
      [executionId, `attempt ${execution.attempt} failed: ${reason ?? "unspecified"}`],
    );
  } else {
    await tx.query(
      `UPDATE executions SET status = $2, lease_token = NULL, lease_expires_at = NULL,
              finished_at = now(), termination_reason = $3, outputs = $4 WHERE id = $1`,
      [executionId, outcome, reason ?? null, outputs ?? null],
    );
  }
  await closeAttempt(tx, execution, outcome, reason ?? null, outputs ?? null);
  if (outcome === "succeeded") {
    await unlockDependents(tx, execution.workflow_run_id);
  }
  await settleRun(tx, execution.workflow_run_id);
  return serializeExecution(await lockExecution(tx, executionId));
}

const REOPENABLE = new Set(["failed", "timed_out", "cancelled"]);

/**
 * Gives a finished step one more attempt and reopens its run: steps the run's end cancelled go back to
 * pending, and readiness is recomputed from dependencies and plan approval as for a new run. The task
 * itself is not moved; its state still follows the orchestrator.
 */
async function reopenStep(
  tx: Tx,
  principal: Principal,
  execution: ExecutionRow,
  action: "execution.resume" | "execution.verify",
  correlationId: string,
  detail: Record<string, unknown>,
): Promise<Record<string, unknown>> {
  const orgId = await requireProjectPermission(
    tx,
    principal,
    execution.project_id,
    action === "execution.resume" ? "agent.dispatch" : "workspace.exec_allowlisted",
  );
  await enforce(
    tx,
    principal,
    execution.project_id,
    execution.task_id,
    action === "execution.resume" ? "agent.dispatch" : "workspace.exec_allowlisted",
    correlationId,
  );
  if (!REOPENABLE.has(execution.status)) {
    throw new HubError(409, "not_resumable", `execution is ${execution.status}`);
  }
  if (execution.attempt >= 10)
    throw new HubError(409, "attempts_exhausted", "execution has used 10 attempts");
  const { rows: tasks } = await tx.query<{ status: string }>(
    "SELECT status FROM tasks WHERE id = $1 FOR UPDATE",
    [execution.task_id],
  );
  if (isTerminal(tasks[0]?.status ?? ""))
    throw new HubError(409, "terminal_state", `task is ${tasks[0]?.status}`);
  const { rows: runs } = await tx.query<{ status: string }>(
    "SELECT status FROM workflow_runs WHERE id = $1 FOR UPDATE",
    [execution.workflow_run_id],
  );
  if (runs[0]?.status !== "running") {
    await assertDisjointScopes(tx, execution.project_id, execution.task_id);
    try {
      await tx.query("SAVEPOINT reopen_run");
      await tx.query("UPDATE workflow_runs SET status = 'running', finished_at = NULL WHERE id = $1", [
        execution.workflow_run_id,
      ]);
    } catch (error) {
      await tx.query("ROLLBACK TO SAVEPOINT reopen_run");
      if ((error as { code?: string }).code === "23505") {
        throw new HubError(409, "run_active", "the task has another running workflow run");
      }
      throw error;
    }
  }
  await tx.query(
    `UPDATE executions SET status = 'pending', max_attempts = greatest(max_attempts, attempt + 1),
            cancel_requested = false, finished_at = NULL, termination_reason = NULL, outputs = NULL
      WHERE id = $1`,
    [execution.id],
  );
  await tx.query(
    `UPDATE executions SET status = 'pending', finished_at = NULL, termination_reason = NULL
      WHERE workflow_run_id = $1 AND status = 'cancelled' AND termination_reason = 'run ended'`,
    [execution.workflow_run_id],
  );
  // The reopened step has no unfinished dependencies of its own (it already ran), so it becomes ready
  // or waits for its gate; steps after it wait for it again.
  await unlockDependents(tx, execution.workflow_run_id);
  await audit(tx, {
    organizationId: orgId,
    projectId: execution.project_id,
    actor: principal,
    action,
    targetType: "execution",
    targetId: execution.id,
    decision: "allow",
    correlationId,
    payload: { previous_status: execution.status, attempt: execution.attempt, ...detail },
  });
  return serializeExecution(await lockExecution(tx, execution.id));
}

/** Managed executions only (all Hub executions are managed): another attempt for a finished step. */
export async function resumeExecution(
  tx: Tx,
  principal: Principal,
  executionId: string,
  correlationId: string,
): Promise<Record<string, unknown>> {
  const execution = await lockExecution(tx, executionId);
  return reopenStep(tx, principal, execution, "execution.resume", correlationId, {});
}

/**
 * Re-runs verification of an execution's output: `verificationId` names the run's verify step that
 * depends on it. Only after a verification that did not pass (failed, timed out or cancelled): a passed
 * verification has already moved the task on, and the branch head must still be this execution's.
 */
export async function verifyExecution(
  tx: Tx,
  principal: Principal,
  executionId: string,
  verificationId: string,
  correlationId: string,
): Promise<Record<string, unknown>> {
  const target = await lockExecution(tx, executionId);
  const headSha = (target.outputs as { head_sha?: unknown } | null)?.head_sha;
  if (target.status !== "succeeded" || typeof headSha !== "string") {
    throw new HubError(
      409,
      "nothing_to_verify",
      "only a succeeded execution with a head_sha can be verified",
    );
  }
  const { rows } = await tx.query<ExecutionRow>(
    `SELECT * FROM executions WHERE workflow_run_id = $1 AND step_id = $2 AND action = 'verify' AND depends_on ? $3
      FOR UPDATE`,
    [target.workflow_run_id, verificationId, target.step_id],
  );
  const verification = rows[0];
  if (!verification)
    throw new HubError(404, "not_found", `no verify step ${verificationId} after ${target.step_id}`);
  if (verification.status === "succeeded")
    throw new HubError(409, "already_verified", "verification already passed");
  const newer = await tx.query(
    `SELECT 1 FROM executions WHERE workflow_run_id = $1 AND id <> $2 AND write_scope <> 'none'
        AND status = 'succeeded' AND finished_at > $3`,
    [target.workflow_run_id, target.id, target.finished_at],
  );
  if (newer.rowCount)
    throw new HubError(409, "stale_output", "a later step changed the branch since this execution");
  return reopenStep(tx, principal, verification, "execution.verify", correlationId, {
    verified_execution_id: target.id,
    head_sha: headSha,
  });
}

async function closeAttempt(
  tx: Tx,
  execution: ExecutionRow,
  outcome: string,
  reason: string | null,
  outputs: Record<string, unknown> | null,
): Promise<void> {
  await tx.query(
    `UPDATE execution_attempts SET outcome = $3, reason = $4, outputs = $5, finished_at = now()
      WHERE execution_id = $1 AND attempt = $2 AND outcome IS NULL`,
    [execution.id, execution.attempt, outcome, reason, outputs],
  );
}

async function unlockDependents(tx: Tx, runId: string): Promise<void> {
  const { rows } = await tx.query<ExecutionRow & { task_status: string }>(
    `SELECT e.*, t.status AS task_status FROM executions e JOIN tasks t ON t.id = e.task_id
      WHERE e.workflow_run_id = $1 AND e.status = 'pending'
        AND NOT EXISTS (
          SELECT 1 FROM executions d
           WHERE d.workflow_run_id = e.workflow_run_id AND e.depends_on ? d.step_id AND d.status <> 'succeeded')`,
    [runId],
  );
  for (const row of rows) {
    await tx.query("UPDATE executions SET status = $2 WHERE id = $1", [
      row.id,
      readiness(row.approval_before, row.task_status),
    ]);
  }
}

/** Finishes the run when no step can make progress, and cancels steps that never will. */
async function settleRun(tx: Tx, runId: string): Promise<void> {
  const { rows } = await tx.query<{ status: string; n: number }>(
    "SELECT status, count(*)::int AS n FROM executions WHERE workflow_run_id = $1 GROUP BY status",
    [runId],
  );
  const count = Object.fromEntries(rows.map((row) => [row.status, row.n])) as Record<string, number>;
  const total = rows.reduce((sum, row) => sum + row.n, 0);
  const hardStop = (count.failed ?? 0) + (count.timed_out ?? 0) + (count.cancelled ?? 0);
  let status: string | null = null;
  if ((count.succeeded ?? 0) === total) status = "succeeded";
  else if (hardStop > 0 && !(count.leased ?? 0))
    status = (count.cancelled ?? 0) && !(count.failed ?? 0) ? "cancelled" : "failed";
  if (!status) return;
  await tx.query(
    `UPDATE executions SET status = 'cancelled', finished_at = now(), termination_reason = 'run ended'
      WHERE workflow_run_id = $1 AND status IN ('pending', 'ready', 'awaiting_approval')`,
    [runId],
  );
  await tx.query(
    "UPDATE workflow_runs SET status = $2, finished_at = now() WHERE id = $1 AND status = 'running'",
    [runId, status],
  );
}

/** Returns expired leases to the queue, or times them out once attempts are used up. */
export async function reapExpiredLeases(tx: Tx): Promise<number> {
  const { rows } = await tx.query<ExecutionRow>(
    "SELECT * FROM executions WHERE status = 'leased' AND lease_expires_at <= now() FOR UPDATE SKIP LOCKED",
  );
  for (const row of rows) {
    const retry = row.attempt < attemptLimit(row) && !row.cancel_requested;
    await tx.query(
      `UPDATE executions SET status = $2, lease_token = NULL, lease_expires_at = NULL,
              termination_reason = $3, finished_at = CASE WHEN $2 = 'ready' THEN NULL ELSE now() END
        WHERE id = $1`,
      [row.id, retry ? "ready" : "timed_out", `lease expired on attempt ${row.attempt}`],
    );
    await closeAttempt(tx, row, "lease_expired", `lease expired on attempt ${row.attempt}`, null);
    if (!retry) await settleRun(tx, row.workflow_run_id);
  }
  return rows.length;
}

export interface UsageReport {
  adapter_version: string;
  cli_version: string | null;
  session_id: string | null;
  input_tokens: number | null;
  output_tokens: number | null;
  api_cost_usd: number | null;
  provider_reported_cost_usd: number | null;
}

/**
 * Appends a usage record for the leased attempt. Provider, model, auth and billing mode come from
 * the routing decision and policy, not from the worker. A dollar cost is accepted only for API
 * billing; for a subscription the provider's own figure is kept as reported, never as spend.
 */
export async function recordUsage(
  tx: Tx,
  executionId: string,
  leaseToken: string,
  report: UsageReport,
): Promise<{ recorded: true; usage_status: string; budget_exceeded: boolean }> {
  const execution = await lockLeased(tx, executionId, leaseToken);
  if (!execution.provider_id || !execution.model_id) {
    throw new HubError(409, "no_provider", "this execution was not routed to a provider");
  }
  const configured = routingPolicy.providers.find((entry) => entry.provider_id === execution.provider_id);
  const billing = configured?.billing_mode ?? "unknown";
  if (report.api_cost_usd !== null && billing !== "api") {
    throw new HubError(422, "invalid_usage", `api_cost_usd is only valid for API billing, not ${billing}`);
  }
  const reported = report.input_tokens !== null || report.output_tokens !== null;
  await tx.query(
    `INSERT INTO usage_records (execution_id, attempt, task_id, provider_id, model_id, adapter_version, cli_version,
       auth_mode, billing_mode, usage_status, session_id, input_tokens, output_tokens, api_cost_usd,
       provider_reported_cost_usd)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15)`,
    [
      execution.id,
      execution.attempt,
      execution.task_id,
      execution.provider_id,
      execution.model_id,
      report.adapter_version,
      report.cli_version,
      configured?.auth_mode ?? "unknown",
      billing,
      reported ? "reported" : "unavailable",
      report.session_id,
      report.input_tokens,
      report.output_tokens,
      report.api_cost_usd,
      report.provider_reported_cost_usd,
    ],
  );
  const limits = (execution.policy_settings as Settings | null)?.limits ?? {};
  const spent = await taskApiSpend(tx, execution.task_id);
  const exceeded = overBudget(limits, spent);
  if (exceeded) {
    // Over the ceiling: stop this attempt at its next heartbeat; claims for the task stop too.
    await tx.query("UPDATE executions SET cancel_requested = true WHERE id = $1", [execution.id]);
    const { rows } = await tx.query<{ organization_id: string }>(
      "SELECT organization_id FROM projects WHERE id = $1",
      [execution.project_id],
    );
    await recordDecision(tx, {
      organizationId: rows[0]?.organization_id ?? "",
      projectId: execution.project_id,
      executionId: execution.id,
      attempt: execution.attempt,
      kind: "enforcement",
      capability: "budget.increase",
      decision: "deny",
      detail: { limit: "max_cost", max_cost: limits.max_cost, api_spend_usd: spent },
      actor: { id: execution.worker_id ?? "worker", type: "service" },
    });
  }
  return { recorded: true, usage_status: reported ? "reported" : "unavailable", budget_exceeded: exceeded };
}
