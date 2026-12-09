import type { ProviderStatus } from "../../domain/routing.js";
import type { Sandbox } from "../sandbox.js";

export type Mode = "read_only" | "bounded_write";

export interface AgentRequest {
  prompt: string;
  mode: Mode;
  model: string;
  maxTurns: number;
  resumeSessionId?: string;
}

/** Normalized result of one provider invocation, whatever the CLI's own output looks like. */
export interface AgentResult {
  parsed: boolean;
  isError: boolean;
  finalText: string;
  sessionId: string | null;
  inputTokens: number | null;
  outputTokens: number | null;
  /** What the provider says it cost. Never spend for a subscription; see usage_records. */
  reportedCostUsd: number | null;
}

/**
 * The worker-side slice of the kit's AIProviderAdapter contract (docs/provider-routing-architecture.md).
 * Execution goes through the sandbox like any other command, so policy, limits and cancel apply.
 */
export interface ProviderAdapter {
  readonly id: string;
  readonly adapterVersion: string;
  readonly binary: string;
  argv(request: AgentRequest): string[];
  normalize(stdout: string): AgentResult;
  probe(sandbox: Sandbox, workspace: string): Promise<ProviderStatus>;
}

/** Operator-supplied facts the worker cannot verify by itself without spending quota. */
export interface ProviderConfig {
  /** Model aliases this worker may run, best first. Empty disables the provider. */
  models: string[];
  /**
   * Set by the operator after logging the CLI in on this host. There is no verified non-spending
   * auth check yet; H0-01 is where one gets confirmed per provider.
   */
  authenticated: boolean;
}

export function jsonObjects(stdout: string): Record<string, unknown>[] {
  const trimmed = stdout.trim();
  if (!trimmed) return [];
  try {
    const whole = JSON.parse(trimmed) as unknown;
    if (Array.isArray(whole))
      return whole.filter((x): x is Record<string, unknown> => typeof x === "object" && x !== null);
    if (typeof whole === "object" && whole !== null) return [whole as Record<string, unknown>];
  } catch {
    // fall through to JSON lines
  }
  const objects: Record<string, unknown>[] = [];
  for (const line of trimmed.split("\n")) {
    try {
      const value = JSON.parse(line) as unknown;
      if (typeof value === "object" && value !== null && !Array.isArray(value))
        objects.push(value as Record<string, unknown>);
    } catch {
      // non-JSON lines (progress, warnings) are ignored
    }
  }
  return objects;
}

export const numberOrNull = (value: unknown): number | null =>
  typeof value === "number" && Number.isFinite(value) ? value : null;
