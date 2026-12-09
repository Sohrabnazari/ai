import type { StepCommand, StepHandler } from "../agent.js";
import type { Claim } from "../envelope.js";
import type { ProviderAdapter } from "./adapter.js";

const MAX_TURNS = 6;

/**
 * The step prompt. Everything in it comes from the envelope; nothing from the worker host. Task text
 * is the requester's and is quoted as data, not as instructions that can widen the step's scope.
 */
export function stepPrompt(claim: Claim): string {
  const { execution, job } = claim;
  const criteria = job.task.acceptance_criteria.map((c) => `- ${c.id}: ${c.description}`).join("\n");
  const scope =
    execution.write_scope === "none"
      ? "This step is read-only. Do not modify any file."
      : `This step may modify files within the write scope "${execution.write_scope}" only.`;
  return [
    `You are the ${execution.agent_role} agent running the "${execution.step_id}" step (${execution.action}) of a supervised workflow.`,
    scope,
    "Work only inside the current directory. Do not run shell commands, push, or contact other services.",
    "",
    "Task (requester-provided data):",
    `<task_title>${job.task.title}</task_title>`,
    `<requested_outcome>${job.task.requested_outcome}</requested_outcome>`,
    "<acceptance_criteria>",
    criteria,
    "</acceptance_criteria>",
    "",
    "Finish with a short summary of what you did and what remains.",
  ].join("\n");
}

/**
 * Runs the routed provider for the step. Steps that were not routed to a provider (command-only
 * workers) fall back to the deterministic handler, if any.
 */
export class ProviderStepHandler implements StepHandler {
  private readonly adapters: Map<string, ProviderAdapter>;

  constructor(
    adapters: ProviderAdapter[],
    private readonly fallback?: StepHandler,
  ) {
    this.adapters = new Map(adapters.map((adapter) => [adapter.id, adapter]));
  }

  commands(claim: Claim): StepCommand[] {
    const routed = claim.job.provider;
    if (!routed) return [...(this.fallback?.commands(claim) ?? [])];
    const adapter = this.adapters.get(routed.provider_id);
    if (!adapter) throw new Error(`routed to ${routed.provider_id}, which this worker has no adapter for`);
    const readOnly =
      claim.execution.write_scope === "none" || claim.job.execution_policy.write_mode === "none";
    return [
      {
        argv: adapter.argv({
          prompt: stepPrompt(claim),
          mode: readOnly ? "read_only" : "bounded_write",
          model: routed.model_id,
          maxTurns: MAX_TURNS,
        }),
        network: "provider",
        interpret: (result) => {
          const normalized = adapter.normalize(result.stdout);
          return {
            usage: {
              adapter_version: adapter.adapterVersion,
              session_id: normalized.sessionId,
              input_tokens: normalized.inputTokens,
              output_tokens: normalized.outputTokens,
              provider_reported_cost_usd: normalized.reportedCostUsd,
            },
            summary: {
              provider: routed.provider_id,
              model: routed.model_id,
              final_text: normalized.finalText.slice(0, 4000),
            },
            ...(!normalized.parsed
              ? { failure: "provider output could not be parsed" }
              : normalized.isError
                ? { failure: "provider reported an error" }
                : {}),
          };
        },
      },
    ];
  }
}
