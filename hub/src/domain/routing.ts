import policy from "../contracts/provider-routing.json" with { type: "json" };

/** What a worker reports about one provider it can run. Probed on the worker, never trusted blindly. */
export interface ProviderStatus {
  provider_id: string;
  healthy: boolean;
  authenticated: boolean;
  /** Model aliases the worker can run for this provider. Empty means none available. */
  models: string[];
  adapter_version: string;
  cli_version: string | null;
}

export interface Candidate {
  provider_id: string;
  eligible: boolean;
  /** The first hard gate the candidate failed, in policy order. */
  rejected_by: string | null;
  detail: string | null;
  adapter_version: string;
  cli_version: string | null;
}

export interface RoutingDecision {
  policy_id: string;
  task_class: string;
  selected: { provider_id: string; model_id: string; auth_mode: string; billing_mode: string } | null;
  candidates: Candidate[];
}

export type RoutingPolicy = typeof policy;
export const routingPolicy: RoutingPolicy = policy;

/**
 * Step action -> task class. A proposal: the kit defines both vocabularies but not this mapping.
 * Handoff is "operations": it acts outside the workspace and is gated by approval anyway.
 */
export const ACTION_TASK_CLASS: Record<string, string> = {
  intake: "discovery",
  explore: "discovery",
  plan: "planning",
  implement: "implementation",
  verify: "verification",
  review: "review",
  handoff: "operations",
};

export interface RouteInput {
  action: string;
  advertised: ProviderStatus[];
  /** External API spend already attributed to the task, in USD. */
  apiSpendUsd: number;
  policy?: RoutingPolicy;
  /** The effective policy/profile `agent_selection`. Applied after the hard gates, never instead of them. */
  selection?: AgentSelection;
}

export interface AgentSelection {
  strategy?: string;
  preferred_providers?: string[];
}

/**
 * Applies the hard eligibility gates in the policy's order, then ranks the survivors: the policy's
 * default provider first, then the worker's own order. No measured ranking signals exist yet, so
 * none are invented. A provider whose billing is unknown or paid is never chosen without approval.
 */
export function route(input: RouteInput): RoutingDecision {
  const p = input.policy ?? routingPolicy;
  const taskClass = ACTION_TASK_CLASS[input.action] ?? "operations";
  const candidates: (Candidate & { status?: ProviderStatus })[] = [];
  for (const status of input.advertised) {
    const configured = p.providers.find((entry) => entry.provider_id === status.provider_id);
    const gate = firstFailedGate(p, configured, status, taskClass, input.apiSpendUsd);
    candidates.push({
      provider_id: status.provider_id,
      eligible: gate === null,
      rejected_by: gate?.gate ?? null,
      detail: gate?.detail ?? null,
      adapter_version: status.adapter_version,
      cli_version: status.cli_version,
      status,
    });
  }
  const preferred = input.selection?.preferred_providers ?? [];
  // "manual" with a list means only those providers; an empty list leaves the policy's choice.
  if (input.selection?.strategy === "manual" && preferred.length > 0) {
    for (const candidate of candidates) {
      if (candidate.eligible && !preferred.includes(candidate.provider_id)) {
        candidate.eligible = false;
        candidate.rejected_by = "agent_selection";
        candidate.detail = "not in the manual preferred_providers list";
      }
    }
  }
  // Preferred providers first, in their listed order; then the policy default. "round_robin" has no
  // shared rotation state yet and ranks the same way.
  const rank = (id: string) => {
    const index = preferred.indexOf(id);
    return index === -1 ? preferred.length : index;
  };
  const eligible = candidates
    .filter((candidate) => candidate.eligible)
    .sort(
      (a, b) =>
        rank(a.provider_id) - rank(b.provider_id) ||
        Number(b.provider_id === p.default_provider_id) - Number(a.provider_id === p.default_provider_id),
    );
  const winner = eligible[0];
  const configured = winner && p.providers.find((entry) => entry.provider_id === winner.provider_id);
  return {
    policy_id: p.policy_id,
    task_class: taskClass,
    selected:
      winner?.status && configured
        ? {
            provider_id: winner.provider_id,
            model_id: winner.status.models[0] as string,
            auth_mode: configured.auth_mode,
            billing_mode: configured.billing_mode,
          }
        : null,
    candidates: candidates.map(({ status: _status, ...rest }) => rest),
  };
}

function firstFailedGate(
  p: RoutingPolicy,
  configured: RoutingPolicy["providers"][number] | undefined,
  status: ProviderStatus,
  taskClass: string,
  apiSpendUsd: number,
): { gate: string; detail: string } | null {
  for (const gate of p.eligibility_gates) {
    switch (gate) {
      case "provider_enabled":
        if (!configured?.enabled)
          return { gate, detail: configured ? "disabled by policy" : "not in policy" };
        break;
      case "provider_healthy":
        if (!status.healthy) return { gate, detail: "worker probe failed" };
        break;
      case "authentication_valid":
        if (!status.authenticated) return { gate, detail: "not authenticated on the worker" };
        break;
      case "model_available":
        if (status.models.length === 0) return { gate, detail: "no model available" };
        break;
      case "required_capabilities_supported":
        if (!configured?.allowed_task_classes.includes(taskClass)) {
          return { gate, detail: `task class ${taskClass} not allowed` };
        }
        break;
      case "budget_available":
        if (configured?.billing_mode !== "subscription" && apiSpendUsd >= p.max_external_api_spend_usd) {
          return {
            gate,
            detail: `billing ${configured?.billing_mode ?? "unknown"} with external API ceiling USD ${p.max_external_api_spend_usd}`,
          };
        }
        break;
      case "approval_present_when_required":
        if (configured?.billing_mode !== "subscription" && p.paid_fallback_requires_approval) {
          return { gate, detail: "paid or unknown billing needs an approval (none exists yet)" };
        }
        break;
      // project_scope_authorized and worker_policy_satisfied are enforced by the claim query and
      // the worker's sandbox; routing only sees projects the worker may already claim from.
      default:
        break;
    }
  }
  return null;
}
