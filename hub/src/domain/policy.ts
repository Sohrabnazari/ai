import { createHash } from "node:crypto";

/**
 * Autonomy policy engine: a TypeScript port of tools/platform_policy.py (milestone U1,
 * docs/autonomy-policy-and-execution.md). test/policy.test.ts runs both on the same inputs, so the
 * Hub and the kit cannot drift. Keep this file a literal port; change the Python first.
 */
export const MODES = ["monitoring", "orchestration", "hybrid"] as const;
export const AUTONOMY = ["supervised", "semi_autonomous", "highly_autonomous"] as const;
export const DECISIONS = ["deny", "approval", "allow"] as const; // most to least restrictive
export const SCOPES = ["organization", "project", "workflow", "task", "session"] as const;
export const CAPABILITIES = [
  "project.read",
  "repository.read",
  "repository.write",
  "task.plan",
  "task.decompose",
  "agent.dispatch",
  "workspace.create",
  "workspace.exec_allowlisted",
  "git.branch.create",
  "git.push",
  "pull_request.create",
  "pull_request.merge",
  "release.create",
  "deployment.staging",
  "deployment.production",
  "secrets.request_scoped",
  "mcp.invoke",
  "budget.increase",
  "policy.modify",
] as const;

export type Decision = (typeof DECISIONS)[number];
export type Capability = (typeof CAPABILITIES)[number];
export type Scope = (typeof SCOPES)[number];

export interface AutonomyPolicy {
  id: string;
  version: number;
  scope: Scope;
  operating_mode?: (typeof MODES)[number];
  autonomy_level?: (typeof AUTONOMY)[number];
  capabilities?: Partial<Record<Capability, Decision>>;
  limits?: Record<string, number | string>;
  agent_selection?: Record<string, unknown>;
}

const NEVER_SELF_AUTHORIZED: readonly string[] = ["policy.modify", "budget.increase"];
const MONITORING_DENIED: readonly string[] = [
  "repository.write",
  "agent.dispatch",
  "workspace.create",
  "workspace.exec_allowlisted",
  "git.branch.create",
  "git.push",
  "pull_request.create",
  "pull_request.merge",
  "release.create",
  "deployment.staging",
  "deployment.production",
];
const READ_ONLY: readonly Capability[] = ["project.read", "repository.read", "task.plan", "mcp.invoke"];

const ASK = "approval";
const AUTO = "allow";
const DENY = "deny";
const PRESETS: Record<string, Partial<Record<Capability, Decision>>> = {
  supervised: {
    "task.decompose": ASK,
    "agent.dispatch": ASK,
    "workspace.create": ASK,
    "workspace.exec_allowlisted": AUTO,
    "repository.write": ASK,
    "git.branch.create": ASK,
    "git.push": ASK,
    "pull_request.create": ASK,
    "pull_request.merge": ASK,
    "release.create": ASK,
    "deployment.staging": ASK,
    "deployment.production": ASK,
    "secrets.request_scoped": ASK,
  },
  semi_autonomous: {
    "task.decompose": AUTO,
    "agent.dispatch": AUTO,
    "workspace.create": AUTO,
    "workspace.exec_allowlisted": AUTO,
    "repository.write": AUTO,
    "git.branch.create": AUTO,
    "git.push": ASK,
    "pull_request.create": ASK,
    "pull_request.merge": ASK,
    "release.create": ASK,
    "deployment.staging": ASK,
    "deployment.production": ASK,
    "secrets.request_scoped": ASK,
  },
  highly_autonomous: {
    "task.decompose": AUTO,
    "agent.dispatch": AUTO,
    "workspace.create": AUTO,
    "workspace.exec_allowlisted": AUTO,
    "repository.write": AUTO,
    "git.branch.create": AUTO,
    "git.push": ASK,
    "pull_request.create": ASK,
    "pull_request.merge": ASK,
    "release.create": ASK,
    "deployment.staging": ASK,
    "deployment.production": ASK,
    "secrets.request_scoped": ASK,
  },
};

export class PolicyError extends Error {}

export function presetDecisions(autonomy: string): Partial<Record<Capability, Decision>> {
  const preset = PRESETS[autonomy];
  if (!preset) throw new PolicyError(`unknown autonomy level: ${autonomy}`);
  const out: Partial<Record<Capability, Decision>> = {};
  for (const cap of READ_ONLY) out[cap] = AUTO;
  Object.assign(out, preset);
  out["policy.modify"] = DENY;
  out["budget.increase"] = DENY;
  return out;
}

export function validatePolicy(policy: Partial<AutonomyPolicy>): string[] {
  const errors: string[] = [];
  if (!SCOPES.includes(policy.scope as Scope)) errors.push(`scope must be one of ${SCOPES.join(", ")}`);
  if (!policy.id || !Number.isInteger(policy.version) || (policy.version as number) < 1) {
    errors.push("id and a positive integer version are required");
  }
  if (policy.operating_mode !== undefined && !MODES.includes(policy.operating_mode)) {
    errors.push("unknown operating_mode");
  }
  if (policy.autonomy_level !== undefined && !AUTONOMY.includes(policy.autonomy_level)) {
    errors.push("unknown autonomy_level");
  }
  for (const [cap, decision] of Object.entries(policy.capabilities ?? {})) {
    if (!CAPABILITIES.includes(cap as Capability)) errors.push(`unknown capability: ${cap}`);
    if (!DECISIONS.includes(decision as Decision))
      errors.push(`${cap}: decision must be deny, approval or allow`);
  }
  return errors;
}

const mostRestrictive = (decisions: Decision[]): Decision =>
  decisions.reduce((a, b) => (DECISIONS.indexOf(a) <= DECISIONS.indexOf(b) ? a : b));

export interface Evaluation {
  capability: Capability;
  decision: Decision;
  mode: string | null;
  reasons: string[];
  policies: string[];
  scope_chain: Scope[];
}

/** Effective decision for one capability across an ordered chain (organization first). */
export function evaluate(chain: AutonomyPolicy[], capability: string, actor = "agent"): Evaluation {
  if (!CAPABILITIES.includes(capability as Capability))
    throw new PolicyError(`unknown capability: ${capability}`);
  for (const policy of chain) {
    const problems = validatePolicy(policy);
    if (problems.length) throw new PolicyError(`${policy.id ?? "?"}: ${problems.join("; ")}`);
  }
  const scopes = chain.map((p) => p.scope);
  const sorted = [...scopes].sort((a, b) => SCOPES.indexOf(a) - SCOPES.indexOf(b));
  if (scopes.some((s, i) => s !== sorted[i])) {
    throw new PolicyError("policy chain must run organization -> project -> workflow -> task -> session");
  }
  const layers: [string, Decision][] = [];
  let mode: string | null = null;
  for (const policy of chain) {
    mode = policy.operating_mode ?? mode;
    if (policy.autonomy_level !== undefined) {
      const preset = presetDecisions(policy.autonomy_level)[capability as Capability];
      // Python indexes the preset directly; a capability absent from it raises KeyError there.
      if (preset === undefined) throw new PolicyError(`preset ${policy.autonomy_level} has no ${capability}`);
      layers.push([`${policy.id}@${policy.version} preset`, preset]);
    }
    const explicit = policy.capabilities?.[capability as Capability];
    if (explicit) layers.push([`${policy.id}@${policy.version}`, explicit]);
  }
  let decision: Decision;
  let reasons: string[];
  if (NEVER_SELF_AUTHORIZED.includes(capability) && actor === "agent") {
    decision = DENY;
    reasons = ["never self-authorized by an agent"];
  } else if (mode === "monitoring" && MONITORING_DENIED.includes(capability)) {
    decision = DENY;
    reasons = ["monitoring mode cannot dispatch agents or mutate workspaces"];
  } else if (layers.length === 0) {
    decision = DENY;
    reasons = ["no policy grants this capability (deny by default)"];
  } else {
    decision = mostRestrictive(layers.map(([, d]) => d));
    reasons = layers.map(([name, d]) => `${name}: ${d}`);
  }
  if (capability === "deployment.production" && decision === AUTO) {
    decision = ASK;
    reasons = [...reasons, "production deployment is never fully automatic"];
  }
  return {
    capability: capability as Capability,
    decision,
    mode,
    reasons,
    policies: chain.map((p) => `${p.id}@${p.version}`),
    scope_chain: scopes,
  };
}

/** Python's json.dumps(sort_keys=True, separators=(",", ":")) for the plain values used here. */
function pythonJson(value: unknown): string {
  if (value === null || typeof value !== "object") return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(pythonJson).join(",")}]`;
  const entries = Object.entries(value as Record<string, unknown>).sort(([a], [b]) =>
    a < b ? -1 : a > b ? 1 : 0,
  );
  return `{${entries.map(([k, v]) => `${JSON.stringify(k)}:${pythonJson(v)}`).join(",")}}`;
}

export interface Snapshot {
  policies: string[];
  decisions: Record<string, Decision>;
  operating_mode: string | null;
  autonomy_level: string | null;
  digest: string;
}

/** Immutable session snapshot: resolved decisions plus a digest that detects any later edit. */
export function snapshot(
  chain: AutonomyPolicy[],
  capabilities: readonly string[] = CAPABILITIES,
  actor = "agent",
): Snapshot {
  const decisions: Record<string, Decision> = {};
  for (const cap of capabilities) decisions[cap] = evaluate(chain, cap, actor).decision;
  const body = {
    policies: chain.map((p) => `${p.id}@${p.version}`),
    decisions,
    operating_mode: [...chain].reverse().find((p) => p.operating_mode !== undefined)?.operating_mode ?? null,
    autonomy_level: [...chain].reverse().find((p) => p.autonomy_level !== undefined)?.autonomy_level ?? null,
  };
  const digest = createHash("sha256").update(pythonJson(body)).digest("hex");
  return { ...structuredClone(body), digest };
}

export function snapshotIntact(snap: Snapshot): boolean {
  const { digest, ...body } = snap;
  return createHash("sha256").update(pythonJson(body)).digest("hex") === digest;
}
