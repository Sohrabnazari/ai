import type pg from "pg";
import type { Principal } from "../auth/authenticator.js";
import builtinProfiles from "../contracts/execution-profiles.json" with { type: "json" };
import { DeniedError } from "./approvals.js";
import {
  type AutonomyPolicy,
  type Capability,
  type Decision,
  PolicyError,
  type Snapshot,
  snapshot,
  validatePolicy,
} from "./policy.js";
import { HubError, type Tx } from "./store.js";

type Db = Tx | pg.Pool;

export interface ExecutionProfile {
  schema_version: "1.0.0";
  id: string;
  name: string;
  operating_mode: "monitoring" | "orchestration" | "hybrid";
  autonomy_level: "supervised" | "semi_autonomous" | "highly_autonomous";
  agent_selection: { strategy: string; preferred_providers: string[] };
  limits: Record<string, number | string>;
  approvals: Record<string, string>;
}

export const BUILTIN_PROFILES = builtinProfiles.profiles as ExecutionProfile[];

/**
 * A profile's approval settings, as capability decisions. A proposal: the kit defines both
 * vocabularies but not this mapping. "automatic_within_policy" becomes allow, which the rest of the
 * chain can still narrow; plan and review stay human in the Hub regardless (more restrictive).
 */
const PROFILE_CAPABILITIES: Record<string, Capability> = {
  git_push: "git.push",
  pull_request_create: "pull_request.create",
  merge: "pull_request.merge",
  staging_deploy: "deployment.staging",
  production_deploy: "deployment.production",
};
const PROFILE_DECISION: Record<string, Decision> = {
  deny: "deny",
  approval: "approval",
  automatic_within_policy: "allow",
};

export function profileLayer(profile: ExecutionProfile, version: number): AutonomyPolicy {
  const capabilities: Partial<Record<Capability, Decision>> = {};
  for (const [field, capability] of Object.entries(PROFILE_CAPABILITIES)) {
    const decision = PROFILE_DECISION[profile.approvals[field] ?? ""];
    if (decision) capabilities[capability] = decision;
  }
  return {
    id: `profile-${profile.id}`,
    version,
    scope: "project",
    operating_mode: profile.operating_mode,
    autonomy_level: profile.autonomy_level,
    capabilities,
    limits: profile.limits,
    agent_selection: profile.agent_selection,
  };
}

export async function latestPolicy(
  db: Db,
  scopeType: string,
  scopeId: string,
): Promise<AutonomyPolicy | null> {
  const { rows } = await db.query<{ body: AutonomyPolicy }>(
    "SELECT body FROM autonomy_policies WHERE scope_type = $1 AND scope_id = $2 ORDER BY version DESC LIMIT 1",
    [scopeType, scopeId],
  );
  return rows[0]?.body ?? null;
}

export async function findProfile(
  db: Db,
  organizationId: string,
  profileId: string,
): Promise<{ profile: ExecutionProfile; version: number; builtin: boolean } | null> {
  const { rows } = await db.query<{ body: ExecutionProfile; version: number }>(
    "SELECT body, version FROM execution_profiles WHERE organization_id = $1 AND id = $2",
    [organizationId, profileId],
  );
  if (rows[0]) return { profile: rows[0].body, version: rows[0].version, builtin: false };
  const builtin = BUILTIN_PROFILES.find((p) => p.id === profileId);
  return builtin ? { profile: builtin, version: 1, builtin: true } : null;
}

export interface Chain {
  organizationId: string;
  projectId: string;
  layers: AutonomyPolicy[];
  profile: { id: string; version: number; builtin: boolean } | null;
}

/** organization -> project profile -> project policy -> task policy. Missing layers are skipped. */
export async function chainFor(db: Db, projectId: string, taskId?: string): Promise<Chain> {
  const { rows } = await db.query<{ organization_id: string; default_profile_id: string | null }>(
    "SELECT organization_id, default_profile_id FROM projects WHERE id = $1",
    [projectId],
  );
  const project = rows[0];
  if (!project) throw new HubError(404, "not_found", "project not found");
  const layers: AutonomyPolicy[] = [];
  const org = await latestPolicy(db, "organization", project.organization_id);
  if (org) layers.push(org);
  let profile: Chain["profile"] = null;
  if (project.default_profile_id) {
    const found = await findProfile(db, project.organization_id, project.default_profile_id);
    if (found) {
      layers.push(profileLayer(found.profile, found.version));
      profile = { id: found.profile.id, version: found.version, builtin: found.builtin };
    }
  }
  const own = await latestPolicy(db, "project", projectId);
  if (own) layers.push(own);
  if (taskId) {
    const task = await latestPolicy(db, "task", taskId);
    if (task) layers.push(task);
  }
  return { organizationId: project.organization_id, projectId, layers, profile };
}

/** Limits and agent selection: later (narrower) scopes override earlier ones key by key. */
export function effectiveSettings(layers: AutonomyPolicy[]) {
  const limits: Record<string, number | string> = {};
  let agentSelection: Record<string, unknown> | null = null;
  for (const layer of layers) {
    Object.assign(limits, layer.limits ?? {});
    if (layer.agent_selection) agentSelection = layer.agent_selection;
  }
  return { limits, agent_selection: agentSelection };
}

export function resolve(chain: Chain, actor: "agent" | "human" = "agent"): Snapshot {
  try {
    return snapshot(chain.layers, undefined, actor);
  } catch (error) {
    if (error instanceof PolicyError) throw new HubError(422, "invalid_policy", error.message);
    throw error;
  }
}

export async function recordDecision(
  tx: Tx,
  input: {
    organizationId: string;
    projectId: string | null;
    executionId?: string | null;
    attempt?: number | null;
    kind: "snapshot" | "resolve" | "permission_request" | "enforcement";
    capability?: string | null;
    decision?: Decision | null;
    detail: Record<string, unknown>;
    digest?: string | null;
    actor: Principal;
  },
): Promise<void> {
  await tx.query(
    `INSERT INTO policy_decisions (organization_id, project_id, execution_id, attempt, kind, capability, decision,
       detail, digest, actor_type, actor_id)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)`,
    [
      input.organizationId,
      input.projectId,
      input.executionId ?? null,
      input.attempt ?? null,
      input.kind,
      input.capability ?? null,
      input.decision ?? null,
      input.detail,
      input.digest ?? null,
      input.actor.type,
      input.actor.id,
    ],
  );
}

/**
 * Enforces one capability for a Hub action. "approval" is satisfied only when a human performs the
 * action (starting a run is that human's approval); agents and services get a refusal.
 */
export async function enforce(
  tx: Tx,
  principal: Principal,
  projectId: string,
  taskId: string,
  capability: Capability,
  correlationId: string,
): Promise<Decision> {
  const chain = await chainFor(tx, projectId, taskId);
  const human = principal.type === "user";
  const snap = resolve(chain, human ? "human" : "agent");
  const decision = snap.decisions[capability] as Decision;
  if (decision === "deny" || (decision === "approval" && !human)) {
    // The write rolls back; DeniedError records the refusal in the audit log in its own transaction.
    throw new DeniedError(
      403,
      "policy_denied",
      `${capability} is ${decision} under ${snap.policies.join(", ") || "no policy"}`,
      {
        organizationId: chain.organizationId,
        projectId,
        actor: principal,
        action: `policy.${capability}`,
        targetType: "task",
        targetId: taskId,
        decision: "deny",
        correlationId,
        payload: { decision, policies: snap.policies, digest: snap.digest },
      },
    );
  }
  return decision;
}

export function validateLayer(layer: AutonomyPolicy): void {
  const problems = validatePolicy(layer);
  if (problems.length) throw new HubError(422, "invalid_policy", problems.join("; "));
}

/**
 * Capabilities a human granted to this execution through request-permission, valid only while the
 * execution runs on the same policy snapshot (digest) they were requested under: a policy change, or
 * a new snapshot with different decisions, voids them.
 */
export async function grantedCapabilities(
  db: Db,
  executionId: string,
  digest: string | null,
): Promise<string[]> {
  if (!digest) return [];
  const { rows } = await db.query<{ capability: string }>(
    `SELECT DISTINCT payload->>'capability' AS capability FROM approval_requests
      WHERE action_type LIKE 'permission:%' AND state = 'approved'
        AND payload->>'execution_id' = $1 AND payload->>'snapshot_digest' = $2
      ORDER BY 1`,
    [executionId, digest],
  );
  return rows.map((r) => r.capability);
}

/** Snapshot decisions with granted approvals applied: "approval" becomes "allow"; "deny" stays. */
export function withGrants(snap: Snapshot, granted: readonly string[]): Record<string, Decision> {
  const out: Record<string, Decision> = { ...(snap.decisions as Record<string, Decision>) };
  for (const capability of granted) if (out[capability] === "approval") out[capability] = "allow";
  return out;
}
