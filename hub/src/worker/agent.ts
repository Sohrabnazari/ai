import { createHash } from "node:crypto";
import { mkdir, writeFile } from "node:fs/promises";
import { join, resolve } from "node:path";
import type { ProviderStatus } from "../domain/routing.js";
import { inScope } from "../domain/scope.js";
import { type Claim, claimResponse } from "./envelope.js";
import { PolicyError } from "./policy.js";
import type { ProviderAdapter } from "./providers/adapter.js";
import type { RunResult, Sandbox } from "./sandbox.js";
import { WorkspaceError, type WorkspaceManager, type Worktree } from "./workspace.js";

/** Minimal Hub client for the worker lease API. The token is a service principal's credential. */
export class HubClient {
  constructor(
    private readonly baseUrl: string,
    private readonly token: string,
  ) {}

  private async post(
    path: string,
    body: unknown,
    leaseToken?: string,
  ): Promise<{ status: number; body: unknown }> {
    const response = await fetch(`${this.baseUrl}/api/v1${path}`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${this.token}`,
        "content-type": "application/json",
        ...(leaseToken ? { "lease-token": leaseToken } : {}),
      },
      body: JSON.stringify(body),
    });
    const text = await response.text();
    return { status: response.status, body: text ? JSON.parse(text) : null };
  }

  async claim(workerId: string, providers: ProviderStatus[], leaseSeconds: number): Promise<Claim | null> {
    const res = await this.post("/worker/claims", {
      worker_id: workerId,
      providers,
      lease_seconds: leaseSeconds,
    });
    if (res.status === 204) return null;
    if (res.status !== 201) throw new Error(`claim failed: ${res.status} ${JSON.stringify(res.body)}`);
    return claimResponse.parse(res.body);
  }

  async heartbeat(
    id: string,
    lease: string,
    leaseSeconds: number,
  ): Promise<{ cancel_requested: boolean; granted_capabilities?: string[] }> {
    const res = await this.post(`/worker/executions/${id}/heartbeat`, { lease_seconds: leaseSeconds }, lease);
    if (res.status !== 200) throw new Error(`heartbeat failed: ${res.status}`);
    return res.body as { cancel_requested: boolean; granted_capabilities?: string[] };
  }

  /** Asks the Hub for a capability the attempt's policy gates. One request per attempt and capability. */
  async requestPermission(
    id: string,
    attempt: number,
    capability: string,
    reason: string,
  ): Promise<{ decision: string; granted: boolean; approval_request_id?: string }> {
    const response = await fetch(`${this.baseUrl}/api/v1/executions/${id}/request-permission`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${this.token}`,
        "content-type": "application/json",
        "idempotency-key": `perm-${id}-${attempt}-${capability}`,
      },
      body: JSON.stringify({ capability, reason }),
    });
    const body = (await response.json()) as Record<string, unknown>;
    if (response.status === 403) return { decision: "deny", granted: false };
    if (response.status !== 200 && response.status !== 202) {
      throw new Error(`request-permission failed: ${response.status} ${JSON.stringify(body)}`);
    }
    return body as { decision: string; granted: boolean; approval_request_id?: string };
  }

  async events(id: string, lease: string, events: unknown[]): Promise<void> {
    const res = await this.post(`/worker/executions/${id}/events`, { events }, lease);
    if (res.status !== 200) throw new Error(`events failed: ${res.status}`);
  }

  async usage(id: string, lease: string, report: Record<string, unknown>): Promise<void> {
    const res = await this.post(`/worker/executions/${id}/usage`, report, lease);
    if (res.status !== 200) throw new Error(`usage failed: ${res.status} ${JSON.stringify(res.body)}`);
  }

  async complete(
    id: string,
    lease: string,
    outcome: "succeeded" | "failed" | "cancelled",
    outputs: Record<string, unknown>,
    reason?: string,
  ): Promise<void> {
    const res = await this.post(
      `/worker/executions/${id}/complete`,
      { outcome, outputs, ...(reason ? { reason } : {}) },
      lease,
    );
    if (res.status !== 200) throw new Error(`complete failed: ${res.status} ${JSON.stringify(res.body)}`);
  }
}

export interface Interpretation {
  failure?: string;
  usage?: Record<string, unknown>;
  summary?: Record<string, unknown>;
}

export interface StepCommand {
  argv: readonly string[];
  network?: "none" | "provider";
  /** Reads the command's result: a provider run reports usage and can fail even with exit code 0. */
  interpret?: (result: RunResult) => Interpretation;
  /**
   * A capability the command needs beyond the step itself (for example `secrets.request_scoped`).
   * The worker runs it only if the attempt's policy allows it or a human granted it.
   */
  requires?: string;
}

/** What a step runs: deterministic commands (H2) or a provider invocation (H3). */
export interface StepHandler {
  commands(claim: Claim): readonly StepCommand[];
}

export class CommandStepHandler implements StepHandler {
  constructor(private readonly byAction: Record<string, readonly (readonly string[])[]>) {}
  commands(claim: Claim): StepCommand[] {
    return (this.byAction[claim.execution.action] ?? []).map((argv) => ({ argv }));
  }
}

export interface WorkerOptions {
  workerId: string;
  /** Provider adapters this worker can run; probed and advertised on every claim. */
  providers?: ProviderAdapter[];
  hub: HubClient;
  workspaces: WorkspaceManager;
  sandbox: Sandbox;
  handler: StepHandler;
  artifactRoot: string;
  leaseSeconds?: number;
  heartbeatMs?: number;
}

const tail = (text: string, max = 4000) => (text.length > max ? text.slice(-max) : text);
const sha = (text: string) => createHash("sha256").update(text).digest("hex");

export class Worker {
  constructor(private readonly options: WorkerOptions) {}

  /** Claims and finishes at most one execution. Returns its id, or null when the queue is empty. */
  async runOnce(): Promise<string | null> {
    const o = this.options;
    const leaseSeconds = o.leaseSeconds ?? 120;
    const claim = await o.hub.claim(o.workerId, await this.advertise(), leaseSeconds);
    if (!claim) return null;
    const { execution, lease_token: lease, job } = claim;

    let sequence = 0;
    const emit = (event_type: string, payload: Record<string, unknown>) =>
      o.hub.events(execution.id, lease, [
        { sequence: ++sequence, event_type, payload, occurred_at: new Date().toISOString() },
      ]);

    const abort = new AbortController();
    const granted = new Set(job.policy?.granted ?? []);
    let leaseLost = false;
    const beat = setInterval(
      () => {
        o.hub.heartbeat(execution.id, lease, leaseSeconds).then(
          (state) => {
            for (const capability of state.granted_capabilities ?? []) granted.add(capability);
            if (state.cancel_requested) abort.abort();
          },
          () => {
            // Lost or expired lease: stop working, the Hub has already given the step to someone else.
            leaseLost = true;
            abort.abort();
          },
        );
      },
      o.heartbeatMs ?? Math.max(1000, (leaseSeconds * 1000) / 3),
    );

    let worktree: Worktree | null = null;
    const results: (RunResult & { argv: readonly string[] })[] = [];
    const summaries: Record<string, unknown>[] = [];
    try {
      await emit("step.started", { step_id: execution.step_id, attempt: execution.attempt });
      if (job.effect) {
        // An action-bound step performs the approved effect and nothing else: no commands, no model.
        const published = await o.workspaces.publish(execution.project_id, job.effect);
        await emit("effect.published", { ...published, approval_id: job.effect.approval_id });
        await o.hub.complete(execution.id, lease, "succeeded", { published });
        return execution.id;
      }
      if (execution.approval_before === "action_bound_human")
        throw new StepFailure("action-bound step without an approved effect");
      if (!job.repository_url) throw new StepFailure("project has no repository_url");
      await o.workspaces.syncMirror(execution.project_id, job.repository_url);
      const writable = execution.write_scope !== "none" && job.execution_policy.write_mode !== "none";
      worktree = await o.workspaces.createWorktree(
        execution.project_id,
        execution.task_id,
        execution.id,
        job.base_ref,
        writable,
      );
      await emit("workspace.ready", { base_sha: worktree.baseSha, branch: worktree.branch, writable });

      const deadline = Date.now() + job.execution_policy.timeout_seconds * 1000;
      for (const command of o.handler.commands(claim)) {
        const { argv } = command;
        if (command.requires) await this.authorize(claim, command.requires, granted, emit);
        const remaining = deadline - Date.now();
        if (remaining <= 0) throw new StepFailure("step timeout");
        const result = await o.sandbox.run({
          argv,
          workspace: worktree.path,
          timeoutMs: remaining,
          signal: abort.signal,
          network: command.network ?? "none",
        });
        results.push({ ...result, argv });
        const meaning =
          command.interpret && !result.cancelled && !result.timedOut ? command.interpret(result) : {};
        if (meaning.usage) {
          const probed = this.probed?.statuses.find((p) => p.provider_id === claim.job.provider?.provider_id);
          await o.hub.usage(execution.id, lease, {
            cli_version: probed?.cli_version ?? null,
            ...meaning.usage,
          });
        }
        if (meaning.summary) summaries.push(meaning.summary);
        await emit("command.finished", {
          // Provider prompts can be long and are already in the envelope; log the program only.
          argv: command.network === "provider" ? [argv[0]] : argv,
          exit_code: result.exitCode,
          timed_out: result.timedOut,
          cancelled: result.cancelled,
          duration_ms: result.durationMs,
          truncated: result.truncated,
        });
        if (result.cancelled) break;
        if (result.timedOut) throw new StepFailure(`command timed out: ${argv[0]}`);
        if (result.exitCode !== 0) throw new StepFailure(`command exited ${result.exitCode}: ${argv[0]}`);
        if (meaning.failure) throw new StepFailure(meaning.failure);
      }

      // Scope is checked before anything is committed, so out-of-scope edits never reach the task branch.
      const changed = writable ? await o.workspaces.pending(execution.project_id, execution.id) : [];
      const escaping = await o.workspaces.escapingSymlinks(execution.id, changed);
      if (escaping.length > 0) {
        throw new StepFailure(`symlinks pointing outside the workspace: ${escaping.slice(0, 20).join(", ")}`);
      }
      if (writable && execution.write_scope === "task_owner_files") {
        const outside = changed.filter((file) => !inScope(file, job.task.owner_files));
        if (outside.length > 0) {
          throw new StepFailure(`changed files outside owner_files: ${outside.slice(0, 20).join(", ")}`);
        }
      }

      const capture = await o.workspaces.capture(
        execution.project_id,
        worktree,
        execution.id,
        `hub: ${execution.step_id} (${execution.id})`,
      );
      if (!writable && capture.changedFiles.length > 0) {
        throw new StepFailure(
          `read-only step changed files: ${capture.changedFiles.slice(0, 20).join(", ")}`,
        );
      }
      const artifacts = await this.store(execution.id, capture.patch, results);
      const outputs = {
        base_sha: worktree.baseSha,
        head_sha: capture.headSha,
        branch: worktree.branch,
        changed_files: capture.changedFiles,
        patch_sha256: capture.patchSha256,
        artifacts,
        commands: results.map((r) => ({
          program: r.argv[0],
          exit_code: r.exitCode,
          duration_ms: r.durationMs,
        })),
        provider: claim.job.provider,
        summaries,
      };
      if (abort.signal.aborted && !leaseLost) {
        await o.hub.complete(execution.id, lease, "cancelled", outputs, "cancel requested");
      } else if (!leaseLost) {
        await emit("step.finished", {
          head_sha: capture.headSha,
          changed_files: capture.changedFiles.length,
        });
        await o.hub.complete(execution.id, lease, "succeeded", outputs);
      }
    } catch (error) {
      if (!leaseLost) {
        const reason =
          error instanceof StepFailure || error instanceof PolicyError || error instanceof WorkspaceError
            ? error.message
            : "worker error";
        const last = results.at(-1);
        const outputs = last ? { stderr_tail: tail(last.stderr), stdout_tail: tail(last.stdout) } : {};
        if (abort.signal.aborted) {
          await o.hub.complete(execution.id, lease, "cancelled", outputs, reason).catch(() => undefined);
        } else {
          await o.hub.complete(execution.id, lease, "failed", outputs, reason).catch(() => undefined);
        }
      }
      if (!(error instanceof StepFailure || error instanceof PolicyError || error instanceof WorkspaceError))
        throw error;
    } finally {
      clearInterval(beat);
      if (worktree) await o.workspaces.release(execution.project_id, execution.id);
    }
    return execution.id;
  }

  private probed: { at: number; statuses: ProviderStatus[] } | null = null;

  /** Probes providers at most every five minutes; a probe runs the CLI's --version in the sandbox. */
  /**
   * Gates a command on a capability. Allowed or already granted: run. Denied: fail. Needs approval:
   * ask once, then fail this attempt with the approval id; after a human approves, resuming the
   * execution re-runs it with the grant (valid while the policy snapshot is unchanged).
   */
  private async authorize(
    claim: Claim,
    capability: string,
    granted: Set<string>,
    emit: (type: string, payload: Record<string, unknown>) => Promise<void>,
  ): Promise<void> {
    const decision = claim.job.policy?.decisions[capability] ?? "deny";
    if (decision === "allow" || (decision === "approval" && granted.has(capability))) return;
    if (decision === "deny") throw new StepFailure(`policy denies ${capability}`);
    const { execution } = claim;
    const answer = await this.options.hub.requestPermission(
      execution.id,
      execution.attempt,
      capability,
      `step ${execution.step_id} runs a command that needs ${capability}`,
    );
    if (answer.granted) {
      granted.add(capability);
      return;
    }
    await emit("permission.requested", {
      capability,
      approval_request_id: answer.approval_request_id ?? null,
    });
    throw new StepFailure(
      answer.decision === "deny"
        ? `policy denies ${capability}`
        : `waiting for approval of ${capability} (${answer.approval_request_id ?? "no request"}); resume after it is approved`,
    );
  }

  private async advertise(): Promise<ProviderStatus[]> {
    const adapters = this.options.providers ?? [];
    if (adapters.length === 0) return [];
    if (this.probed && Date.now() - this.probed.at < 300_000) return this.probed.statuses;
    await mkdir(this.options.artifactRoot, { recursive: true });
    const statuses = await Promise.all(
      adapters.map((adapter) => adapter.probe(this.options.sandbox, this.options.artifactRoot)),
    );
    this.probed = { at: Date.now(), statuses };
    return statuses;
  }

  /** Local artifact store keyed by execution; a remote store arrives with the H5 evidence work. */
  private async store(
    executionId: string,
    patch: string,
    results: (RunResult & { argv: readonly string[] })[],
  ) {
    const dir = resolve(this.options.artifactRoot, executionId);
    await mkdir(dir, { recursive: true });
    const files: Record<string, string> = { "changes.patch": patch };
    results.forEach((r, i) => {
      files[`command-${i + 1}.stdout.log`] = r.stdout;
      files[`command-${i + 1}.stderr.log`] = r.stderr;
    });
    const manifest = [];
    for (const [name, content] of Object.entries(files)) {
      await writeFile(join(dir, name), content);
      manifest.push({ name, bytes: Buffer.byteLength(content), sha256: sha(content) });
    }
    return manifest;
  }
}

export class StepFailure extends Error {}
