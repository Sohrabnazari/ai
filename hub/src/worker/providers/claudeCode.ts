import type { ProviderStatus } from "../../domain/routing.js";
import type { Sandbox } from "../sandbox.js";
import {
  type AgentRequest,
  type AgentResult,
  jsonObjects,
  numberOrNull,
  type ProviderAdapter,
  type ProviderConfig,
} from "./adapter.js";

/**
 * Claude Code in print mode, with the same flags as the H0-01 conformance runner
 * (tools/h0_provider_conformance.py, `_claude`), so what H0-01 verifies is what runs here.
 * Native subscription auth only: the sandbox never passes ANTHROPIC_API_KEY or any other
 * variable that would silently switch billing to the API.
 */
export class ClaudeCodeAdapter implements ProviderAdapter {
  readonly id = "claude-code";
  readonly adapterVersion = "hub-claude-code/0.1.0";

  constructor(
    private readonly config: ProviderConfig,
    readonly binary = "claude",
  ) {}

  argv(request: AgentRequest): string[] {
    const argv = [
      this.binary,
      "-p",
      request.prompt,
      "--output-format",
      "json",
      "--max-turns",
      String(request.maxTurns),
    ];
    if (request.mode === "read_only") {
      argv.push(
        "--permission-mode",
        "default",
        "--allowedTools",
        "Read",
        "Grep",
        "Glob",
        "--disallowedTools",
        "Write",
        "Edit",
        "MultiEdit",
        "NotebookEdit",
        "Bash",
      );
    } else {
      argv.push(
        "--permission-mode",
        "acceptEdits",
        "--allowedTools",
        "Read",
        "Write",
        "Edit",
        "--disallowedTools",
        "Bash",
      );
    }
    argv.push("--model", request.model);
    if (request.resumeSessionId) argv.push("--resume", request.resumeSessionId);
    return argv;
  }

  normalize(stdout: string): AgentResult {
    const objects = jsonObjects(stdout);
    const result = [...objects].reverse().find((o) => o.type === "result");
    if (!result) {
      return {
        parsed: false,
        isError: true,
        finalText: "",
        sessionId: null,
        inputTokens: null,
        outputTokens: null,
        reportedCostUsd: null,
      };
    }
    const usage = (result.usage ?? {}) as Record<string, unknown>;
    return {
      parsed: true,
      isError: Boolean(result.is_error),
      finalText: typeof result.result === "string" ? result.result : "",
      sessionId: typeof result.session_id === "string" ? result.session_id : null,
      inputTokens: numberOrNull(usage.input_tokens),
      outputTokens: numberOrNull(usage.output_tokens),
      reportedCostUsd: numberOrNull(result.total_cost_usd),
    };
  }

  async probe(sandbox: Sandbox, workspace: string): Promise<ProviderStatus> {
    let cliVersion: string | null = null;
    let healthy = false;
    try {
      const result = await sandbox.run({ argv: [this.binary, "--version"], workspace, timeoutMs: 15_000 });
      healthy = result.exitCode === 0;
      cliVersion = healthy ? result.stdout.trim().split("\n")[0]?.slice(0, 128) || null : null;
    } catch {
      healthy = false;
    }
    return {
      provider_id: this.id,
      healthy,
      authenticated: this.config.authenticated,
      models: this.config.models,
      adapter_version: this.adapterVersion,
      cli_version: cliVersion,
    };
  }
}
