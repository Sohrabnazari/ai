import { execFileSync } from "node:child_process";
import { chmodSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { type ProviderStatus, type RoutingPolicy, route, routingPolicy } from "../src/domain/routing.js";
import { CommandStepHandler, HubClient, Worker } from "../src/worker/agent.js";
import { defaultPolicy } from "../src/worker/policy.js";
import { ClaudeCodeAdapter } from "../src/worker/providers/claudeCode.js";
import { ProviderStepHandler } from "../src/worker/providers/handler.js";
import { DockerSandbox, LocalSandbox } from "../src/worker/sandbox.js";
import { WorkspaceManager } from "../src/worker/workspace.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

const status = (provider_id: string, overrides: Partial<ProviderStatus> = {}): ProviderStatus => ({
  provider_id,
  healthy: true,
  authenticated: true,
  models: ["sonnet"],
  adapter_version: "test/1",
  cli_version: "1.0.0",
  ...overrides,
});

describe("routing", () => {
  test("picks the enabled subscription provider and records why others were rejected", () => {
    const decision = route({
      action: "implement",
      advertised: [status("codex-cli"), status("claude-code"), status("made-up")],
      apiSpendUsd: 0,
    });
    expect(decision.selected).toEqual({
      provider_id: "claude-code",
      model_id: "sonnet",
      auth_mode: "native_subscription",
      billing_mode: "subscription",
    });
    expect(decision.task_class).toBe("implementation");
    expect(decision.candidates.map((c) => [c.provider_id, c.rejected_by])).toEqual([
      ["codex-cli", "provider_enabled"],
      ["claude-code", null],
      ["made-up", "provider_enabled"],
    ]);
  });

  test.each([
    [{ healthy: false }, "provider_healthy"],
    [{ authenticated: false }, "authentication_valid"],
    [{ models: [] }, "model_available"],
  ])("rejects %p at %s", (overrides, gate) => {
    const decision = route({
      action: "plan",
      advertised: [status("claude-code", overrides)],
      apiSpendUsd: 0,
    });
    expect(decision.selected).toBeNull();
    expect(decision.candidates[0]?.rejected_by).toBe(gate);
  });

  test("task classes outside the provider's allowlist are refused (handoff is operations)", () => {
    const decision = route({ action: "handoff", advertised: [status("claude-code")], apiSpendUsd: 0 });
    expect(decision.candidates[0]).toMatchObject({ rejected_by: "required_capabilities_supported" });
  });

  test("an API-billed provider is refused at the USD 0 ceiling, and needs approval even under it", () => {
    const policy = structuredClone(routingPolicy) as RoutingPolicy;
    const codex = policy.providers.find((p) => p.provider_id === "codex-cli");
    if (!codex) throw new Error("fixture");
    Object.assign(codex, { enabled: true, billing_mode: "api", allowed_task_classes: ["implementation"] });
    const atCeiling = route({
      action: "implement",
      advertised: [status("codex-cli")],
      apiSpendUsd: 0,
      policy,
    });
    expect(atCeiling.candidates[0]?.rejected_by).toBe("budget_available");
    policy.max_external_api_spend_usd = 5;
    const underCeiling = route({
      action: "implement",
      advertised: [status("codex-cli")],
      apiSpendUsd: 1,
      policy,
    });
    expect(underCeiling.candidates[0]?.rejected_by).toBe("approval_present_when_required");
  });
});

describe("claude code adapter", () => {
  const adapter = new ClaudeCodeAdapter({ models: ["sonnet"], authenticated: true });

  test("uses the H0-01 conformance flags for each mode", () => {
    expect(adapter.argv({ prompt: "P", mode: "read_only", model: "sonnet", maxTurns: 6 })).toEqual([
      "claude",
      "-p",
      "P",
      "--output-format",
      "json",
      "--max-turns",
      "6",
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
      "--model",
      "sonnet",
    ]);
    expect(
      adapter.argv({ prompt: "P", mode: "bounded_write", model: "opus", maxTurns: 6, resumeSessionId: "s1" }),
    ).toEqual([
      "claude",
      "-p",
      "P",
      "--output-format",
      "json",
      "--max-turns",
      "6",
      "--permission-mode",
      "acceptEdits",
      "--allowedTools",
      "Read",
      "Write",
      "Edit",
      "--disallowedTools",
      "Bash",
      "--model",
      "opus",
      "--resume",
      "s1",
    ]);
  });

  test("normalizes the result object and treats anything else as unparsed", () => {
    const out = JSON.stringify({
      type: "result",
      is_error: false,
      result: "done",
      session_id: "abc",
      total_cost_usd: 0.12,
      usage: { input_tokens: 10, output_tokens: 5 },
    });
    expect(adapter.normalize(out)).toEqual({
      parsed: true,
      isError: false,
      finalText: "done",
      sessionId: "abc",
      inputTokens: 10,
      outputTokens: 5,
      reportedCostUsd: 0.12,
    });
    expect(adapter.normalize("Error: not logged in")).toMatchObject({ parsed: false, isError: true });
  });
});

describe("provider sandboxing", () => {
  const image = `img@sha256:${"b".repeat(64)}`;
  test("provider runs need an egress network; credential mounts are read-only and outside /workspace", () => {
    const bare = new DockerSandbox({ image, policy: defaultPolicy });
    expect(() =>
      bare.args({ argv: ["node"], workspace: "/w", timeoutMs: 1, network: "provider" }, "n"),
    ).toThrow("no provider network");
    expect(
      () =>
        new DockerSandbox({
          image,
          policy: defaultPolicy,
          providerMounts: [{ source: "/s", target: "/workspace/x" }],
        }),
    ).toThrow("outside /workspace");
    const sandbox = new DockerSandbox({
      image,
      policy: defaultPolicy,
      providerNetwork: "hub-egress",
      providerMounts: [{ source: "/srv/claude", target: "/home/agent" }],
      providerHome: "/home/agent",
    });
    const provider = sandbox
      .args({ argv: ["node"], workspace: "/w", timeoutMs: 1, network: "provider" }, "n")
      .join(" ");
    expect(provider).toContain("--network hub-egress");
    expect(provider).toContain("type=bind,source=/srv/claude,target=/home/agent,readonly");
    expect(provider).toContain("HOME=/home/agent");
    const plain = sandbox.args({ argv: ["node"], workspace: "/w", timeoutMs: 1 }, "n").join(" ");
    expect(plain).toContain("--network none");
    expect(plain).not.toContain("/srv/claude");
  });
});

describe("gateway end to end with a fake claude CLI", () => {
  let db: TestDb;
  let server: ReturnType<typeof appFor>;
  let call: Awaited<ReturnType<typeof listen>>;
  let base: string;
  let scratch: string;
  let origin: string;
  let n = 0;
  const key = (label: string) => `${label}-${++n}-idempotency`;
  const savedPath = process.env.PATH;

  beforeAll(async () => {
    db = await createTestDb();
    server = appFor(db.pool);
    call = await listen(server);
    base = `http://127.0.0.1:${(server.server.address() as { port: number }).port}`;
    scratch = mkdtempSync(join(tmpdir(), "hub-gateway-"));
    origin = join(scratch, "origin");
    mkdirSync(origin);
    const env = { ...process.env, GIT_CONFIG_GLOBAL: "/dev/null", GIT_CONFIG_NOSYSTEM: "1", HOME: scratch };
    const git = (...args: string[]) => execFileSync("git", args, { cwd: origin, env });
    git("init", "-q", "-b", "main");
    writeFileSync(join(origin, "README.md"), "hi\n");
    git("add", ".");
    git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init");

    // A stand-in for the claude CLI: same flags in, same JSON result shape out.
    const bin = join(scratch, "bin");
    mkdirSync(bin);
    writeFileSync(
      join(bin, "claude"),
      `#!/usr/bin/env node
const args = process.argv.slice(2);
if (args[0] === "--version") { console.log("9.9.9 (Claude Code)"); process.exit(0); }
if (args.includes("acceptEdits")) require("fs").writeFileSync("claude-edit.txt", "edited\\n");
const leaked = ["ANTHROPIC_API_KEY", "HUB_WORKER_TOKEN"].filter((k) => k in process.env);
console.log(JSON.stringify({ type: "result", is_error: require("fs").existsSync(${JSON.stringify(join(scratch, "fake-claude-error"))}), result: "leaked=" + leaked.join(","),
  session_id: "sess-" + args[args.indexOf("--model") + 1], total_cost_usd: 0.5,
  usage: { input_tokens: 100, output_tokens: 20 } }));
`,
    );
    chmodSync(join(bin, "claude"), 0o755);
    process.env.PATH = `${bin}:${savedPath}`;
    process.env.ANTHROPIC_API_KEY = "sk-should-never-reach-a-step";
  });
  afterAll(async () => {
    process.env.PATH = savedPath;
    delete process.env.ANTHROPIC_API_KEY;
    await server.close();
    await db.drop();
    rmSync(scratch, { recursive: true, force: true });
  });

  const makeWorker = (adapter: ClaudeCodeAdapter) => {
    const root = mkdtempSync(join(scratch, "w-"));
    const policy = { allow: { ...defaultPolicy.allow, claude: ["-p", "--version"] } };
    return new Worker({
      workerId: "wkr_gateway-1",
      hub: new HubClient(base, tokens.worker),
      workspaces: new WorkspaceManager({
        root: join(root, "git"),
        resolveRemote: () => `file://${origin}`,
        allowLocalRemotes: true,
      }),
      sandbox: new LocalSandbox(policy, "test"),
      providers: [adapter],
      handler: new ProviderStepHandler([adapter], new CommandStepHandler({})),
      artifactRoot: join(root, "artifacts"),
      heartbeatMs: 200,
    });
  };

  async function startRun() {
    const project = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, key("p")),
      payload: { organization_id: "org_acme", name: `G${n}`, repository_url: "https://example.test/g.git" },
    });
    const task = await call({
      method: "POST",
      url: `/api/v1/projects/${project.json().id}/tasks`,
      headers: auth(tokens.member, key("t")),
      payload: {
        title: "Add greeting",
        requested_outcome: "A greeting file exists",
        priority: "low",
        acceptance_criteria: [{ id: "a1", description: "file exists" }],
        owner_files: ["claude-edit.txt"],
        execution_policy: { autonomy: "supervised", write_mode: "worktree", timeout_seconds: 60 },
      },
    });
    const taskId = task.json().id as string;
    const run = await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/workflow-runs`,
      headers: auth(tokens.owner, key("r")),
      payload: { template_id: "feature-delivery", template_version: "1.0.0" },
    });
    return { taskId, runId: run.json().id as string };
  }

  const execution = async (id: string) =>
    (await call({ url: `/api/v1/executions/${id}`, headers: auth(tokens.viewer) })).json();

  test("an unauthenticated provider gets no work", async () => {
    const { runId } = await startRun();
    const worker = makeWorker(new ClaudeCodeAdapter({ models: ["sonnet"], authenticated: false }));
    expect(await worker.runOnce()).toBeNull();
    const run = (await call({ url: `/api/v1/workflow-runs/${runId}`, headers: auth(tokens.viewer) })).json();
    expect(run.executions.find((e: { step_id: string }) => e.step_id === "intake").status).toBe("ready");
    await db.pool.query(
      "UPDATE executions SET status = 'cancelled' WHERE workflow_run_id = $1 AND status = 'ready'",
      [runId],
    );
  });

  test("routes steps to the provider, records routing and usage, and never leaks secrets", async () => {
    const { taskId, runId } = await startRun();
    const worker = makeWorker(new ClaudeCodeAdapter({ models: ["sonnet"], authenticated: true }));
    const intakeId = await worker.runOnce();
    expect(intakeId).not.toBeNull();
    const intake = await execution(intakeId as string);
    expect(intake).toMatchObject({ status: "succeeded", provider_id: "claude-code", model_id: "sonnet" });
    expect(intake.routing).toHaveLength(1);
    expect(intake.routing[0]).toMatchObject({
      policy_id: "single-subscription-first",
      task_class: "discovery",
    });
    expect(intake.routing[0].candidates[0]).toMatchObject({
      provider_id: "claude-code",
      cli_version: "9.9.9 (Claude Code)",
    });
    expect(intake.usage).toHaveLength(1);
    expect(intake.usage[0]).toMatchObject({
      billing_mode: "subscription",
      auth_mode: "native_subscription",
      usage_status: "reported",
      api_cost_usd: null,
      provider_reported_cost_usd: "0.500000",
      input_tokens: "100",
      session_id: "sess-sonnet",
      cli_version: "9.9.9 (Claude Code)",
    });
    expect(intake.outputs.summaries[0].final_text).toBe("leaked=");

    await expect(db.pool.query("UPDATE usage_records SET input_tokens = 0")).rejects.toThrow("append-only");

    for (let i = 0; i < 2; i++) await worker.runOnce(); // explore, plan
    for (const action of ["start_preparation", "begin_exploration", "submit_plan"]) {
      await call({
        method: "POST",
        url: `/api/v1/tasks/${taskId}/transitions`,
        headers: auth(tokens.agent, key("tr")),
        payload: { action },
      });
    }
    await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/approve-plan`,
      headers: auth(tokens.owner, key("ap")),
      payload: {},
    });
    const implementId = await worker.runOnce();
    const implement = await execution(implementId as string);
    expect(implement.status).toBe("succeeded");
    expect(implement.outputs.changed_files).toEqual(["claude-edit.txt"]);
    for (let id = await worker.runOnce(); id; id = await worker.runOnce()) {
      // verify, review
    }
    const run = (await call({ url: `/api/v1/workflow-runs/${runId}`, headers: auth(tokens.viewer) })).json();
    const handoff = run.executions.find((e: { step_id: string }) => e.step_id === "handoff");
    expect(handoff.status).toBe("awaiting_approval");
  });

  test("a provider that reports an error fails the step even with exit code 0", async () => {
    const { runId } = await startRun();
    // The step's environment is scrubbed, so the fake CLI is switched by a marker file instead.
    writeFileSync(join(scratch, "fake-claude-error"), "");
    const worker = makeWorker(new ClaudeCodeAdapter({ models: ["sonnet"], authenticated: true }));
    await worker.runOnce();
    rmSync(join(scratch, "fake-claude-error"));
    const run = (await call({ url: `/api/v1/workflow-runs/${runId}`, headers: auth(tokens.viewer) })).json();
    const intake = run.executions.find((e: { step_id: string }) => e.step_id === "intake");
    expect(intake.status).toBe("failed");
    expect(intake.termination_reason).toBe("provider reported an error");
  });

  test("a dollar cost is refused for subscription usage", async () => {
    const { runId } = await startRun();
    const claim = await call({
      method: "POST",
      url: "/api/v1/worker/claims",
      headers: auth(tokens.worker),
      payload: { worker_id: "wkr_gateway-2", providers: [status("claude-code")] },
    });
    expect(claim.statusCode).toBe(201);
    const { execution: exe, lease_token } = claim.json();
    const res = await call({
      method: "POST",
      url: `/api/v1/worker/executions/${exe.id}/usage`,
      headers: { ...auth(tokens.worker), "lease-token": lease_token },
      payload: { adapter_version: "x", api_cost_usd: 1.5 },
    });
    expect(res.statusCode).toBe(422);
    expect(res.json().error.code).toBe("invalid_usage");
    expect(runId).toBeDefined();
  });
});
