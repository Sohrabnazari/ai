import { execFileSync } from "node:child_process";
import {
  chmodSync,
  existsSync,
  mkdtempSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { CommandStepHandler, HubClient, Worker } from "../src/worker/agent.js";
import { checkCommand, defaultPolicy, PolicyError } from "../src/worker/policy.js";
import { DockerSandbox, LocalSandbox } from "../src/worker/sandbox.js";
import { WorkspaceManager } from "../src/worker/workspace.js";
import { appFor, auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

const REMOTE = "https://example.test/acme/app.git";
const git = (cwd: string, ...args: string[]) =>
  execFileSync("git", args, {
    cwd,
    env: {
      PATH: process.env.PATH,
      HOME: cwd,
      GIT_CONFIG_NOSYSTEM: "1",
      GIT_CONFIG_GLOBAL: "/dev/null",
      GIT_AUTHOR_NAME: "t",
      GIT_AUTHOR_EMAIL: "t@t",
      GIT_COMMITTER_NAME: "t",
      GIT_COMMITTER_EMAIL: "t@t",
    },
  })
    .toString()
    .trim();

let scratch: string;
let origin: string;
beforeAll(() => {
  scratch = mkdtempSync(join(tmpdir(), "hub-worker-"));
  origin = join(scratch, "origin");
  execFileSync("mkdir", ["-p", origin]);
  git(origin, "init", "-q", "-b", "main");
  writeFileSync(join(origin, "README.md"), "hello\n");
  git(origin, "add", ".");
  git(origin, "commit", "-q", "-m", "init");
});
afterAll(() => rmSync(scratch, { recursive: true, force: true }));

const manager = (root = join(scratch, `ws-${Math.random().toString(36).slice(2)}`)) =>
  new WorkspaceManager({ root, resolveRemote: () => `file://${origin}`, allowLocalRemotes: true });

const PRJ = "prj_demo";
const exe = (n: number) => `exe_${String(n).padStart(8, "0")}`;

describe("workspace manager", () => {
  test("refuses non-https remotes and ids that would escape the root", async () => {
    const strict = new WorkspaceManager({ root: join(scratch, "strict") });
    await expect(strict.syncMirror(PRJ, `file://${origin}`)).rejects.toThrow("only https");
    expect(() => strict.worktreePath("exe_../../etc")).toThrow();
    expect(() => strict.mirrorPath("prj_../x")).toThrow();
  });

  test("writing steps share the task branch; read-only steps get a detached checkout", async () => {
    const ws = manager();
    await ws.syncMirror(PRJ, REMOTE);
    const base = git(origin, "rev-parse", "HEAD");

    const writer = await ws.createWorktree(PRJ, "tsk_one", exe(1), "main", true);
    expect(writer).toMatchObject({ branch: "hub/tsk_one", baseSha: base });
    writeFileSync(join(writer.path, "feature.txt"), "x\n");
    const capture = await ws.capture(PRJ, writer, exe(1), "step");
    expect(capture.changedFiles).toEqual(["feature.txt"]);
    expect(capture.patch).toContain("+x");
    expect(await ws.release(PRJ, exe(1))).toBe("removed");

    const reader = await ws.createWorktree(PRJ, "tsk_one", exe(2), "main", false);
    expect(reader.branch).toBeNull();
    expect(reader.baseSha).toBe(capture.headSha);
    expect(readFileSync(join(reader.path, "feature.txt"), "utf8")).toBe("x\n");
    writeFileSync(join(reader.path, "sneaky.txt"), "y");
    expect((await ws.capture(PRJ, reader, exe(2), "step")).changedFiles).toEqual(["sneaky.txt"]);
    expect(await ws.release(PRJ, exe(2))).toBe("quarantined");

    // Upstream moving on does not prune or rewrite the task branch.
    writeFileSync(join(origin, "README.md"), "hello again\n");
    git(origin, "commit", "-qam", "upstream");
    await ws.syncMirror(PRJ, REMOTE);
    const again = await ws.createWorktree(PRJ, "tsk_one", exe(3), "main", true);
    expect(again.baseSha).toBe(capture.headSha);
    await ws.release(PRJ, exe(3));
  });

  test("a tampered .git pointer is detected and the worktree quarantined", async () => {
    const ws = manager();
    await ws.syncMirror(PRJ, REMOTE);
    const tree = await ws.createWorktree(PRJ, "tsk_two", exe(4), "main", true);
    writeFileSync(join(tree.path, ".git"), "gitdir: /tmp/elsewhere\n");
    await expect(ws.verify(PRJ, exe(4))).rejects.toThrow("points outside");
    await expect(ws.capture(PRJ, tree, exe(4), "m")).rejects.toThrow();
    expect(await ws.release(PRJ, exe(4))).toBe("quarantined");
    expect(existsSync(tree.path)).toBe(false);
  });
});

describe("command policy and sandboxes", () => {
  const policy = { allow: { ...defaultPolicy.allow, sleep: "*" as const } };
  const local = new LocalSandbox(policy, "test");

  test("only bare, allowlisted programs run", () => {
    expect(() => checkCommand(defaultPolicy, ["/bin/sh", "-c", "id"])).toThrow(PolicyError);
    expect(() => checkCommand(defaultPolicy, ["curl", "x"])).toThrow(PolicyError);
    expect(() => checkCommand(defaultPolicy, ["npm", "publish"])).toThrow(PolicyError);
    expect(() => checkCommand(defaultPolicy, ["npm", "test"])).not.toThrow();
  });

  test("steps never inherit the worker's environment", async () => {
    process.env.HUB_WORKER_TOKEN = "secret-should-not-leak";
    const result = await local.run({
      argv: ["node", "-e", "console.log(JSON.stringify(Object.keys(process.env).sort()))"],
      workspace: scratch,
      env: { CI: "1", AWS_SECRET_ACCESS_KEY: "nope" },
      timeoutMs: 10_000,
    });
    delete process.env.HUB_WORKER_TOKEN;
    expect(JSON.parse(result.stdout)).toEqual(["CI", "HOME", "PATH"]);
  });

  test("timeouts kill the process group and output is capped", async () => {
    const slow = await local.run({
      argv: [
        "node",
        "-e",
        "require('child_process').spawn('sleep',['30'],{stdio:'ignore'}); setTimeout(()=>{},30000)",
      ],
      workspace: scratch,
      timeoutMs: 300,
    });
    expect(slow.timedOut).toBe(true);
    expect(slow.durationMs).toBeLessThan(5000);
    const loud = await local.run({
      argv: ["node", "-e", "process.stdout.write('x'.repeat(100000))"],
      workspace: scratch,
      timeoutMs: 10_000,
      outputCapBytes: 1000,
    });
    expect(loud.stdout.length).toBe(1000);
    expect(loud.truncated).toBe(true);
  });

  test("abort cancels a running command", async () => {
    const controller = new AbortController();
    setTimeout(() => controller.abort(), 200);
    const result = await local.run({
      argv: ["sleep", "30"],
      workspace: scratch,
      timeoutMs: 30_000,
      signal: controller.signal,
    });
    expect(result.cancelled).toBe(true);
  });

  test("the docker sandbox requires a pinned image and applies the H0-02 isolation flags", () => {
    expect(() => new DockerSandbox({ image: "node:22", policy })).toThrow("pinned");
    const docker = new DockerSandbox({ image: `node@sha256:${"a".repeat(64)}`, policy });
    const args = docker.args({ argv: ["node", "-v"], workspace: "/w", timeoutMs: 1 }, "n");
    const joined = args.join(" ");
    for (const flag of [
      "--network none",
      "--read-only",
      "--user 1000:1000",
      "--cap-drop ALL",
      "--security-opt no-new-privileges:true",
      "--pids-limit 256",
      "type=bind,source=/w,target=/workspace",
    ]) {
      expect(joined).toContain(flag);
    }
    expect(args.slice(-4)).toEqual(["--entrypoint", "node", `node@sha256:${"a".repeat(64)}`, "-v"]);
  });
});

// Opt-in: needs a Docker daemon and a pinned image, e.g. HUB_TEST_DOCKER_IMAGE=busybox@sha256:<digest>.
const dockerImage = process.env.HUB_TEST_DOCKER_IMAGE;
(dockerImage ? describe : describe.skip)("docker sandbox (live)", () => {
  const policy = { allow: { sh: ["-c"] as const } };

  test("runs as non-root with no network, a read-only root and a writable workspace only", async () => {
    const dir = mkdtempSync(join(scratch, "docker-"));
    chmodSync(dir, 0o777);
    const sandbox = new DockerSandbox({ image: dockerImage as string, policy });
    const script = [
      "echo uid=$(id -u)",
      "ls /sys/class/net | tr '\\n' ' '; echo",
      "touch /rootfs-probe 2>/dev/null && echo root=writable || echo root=readonly",
      "echo ok > /workspace/out.txt && echo ws=writable",
    ].join("; ");
    const result = await sandbox.run({ argv: ["sh", "-c", script], workspace: dir, timeoutMs: 60_000 });
    expect(result.exitCode).toBe(0);
    expect(result.stdout).toContain("uid=1000");
    expect(result.stdout).toMatch(/^lo $/m);
    expect(result.stdout).toContain("root=readonly");
    expect(result.stdout).toContain("ws=writable");
    expect(readFileSync(join(dir, "out.txt"), "utf8")).toBe("ok\n");
  });

  test("a timeout removes the container", async () => {
    const sandbox = new DockerSandbox({ image: dockerImage as string, policy });
    const result = await sandbox.run({ argv: ["sh", "-c", "sleep 60"], workspace: scratch, timeoutMs: 1500 });
    expect(result.timedOut).toBe(true);
    await new Promise((r) => setTimeout(r, 1500));
    const left = execFileSync("docker", ["ps", "-aq", "--filter", "label=hub.worker=1"]).toString().trim();
    expect(left).toBe("");
  });
});

describe("worker against the hub", () => {
  let db: TestDb;
  let server: ReturnType<typeof appFor>;
  let call: Awaited<ReturnType<typeof listen>>;
  let base: string;
  let n = 0;
  const key = (label: string) => `${label}-${++n}-idempotency`;

  beforeAll(async () => {
    db = await createTestDb();
    server = appFor(db.pool);
    call = await listen(server);
    base = `http://127.0.0.1:${(server.server.address() as { port: number }).port}`;
  });
  afterAll(async () => {
    await server.close();
    await db.drop();
  });

  const write = "require('fs').writeFileSync('feature.txt','built\\n')";
  const check = "if(require('fs').readFileSync('feature.txt','utf8')!=='built\\n')process.exit(3)";
  const makeWorker = (handler: Record<string, string[][]>) => {
    const root = mkdtempSync(join(scratch, "agent-"));
    return {
      root,
      worker: new Worker({
        workerId: "wkr_test-1",
        hub: new HubClient(base, tokens.worker),
        workspaces: new WorkspaceManager({
          root: join(root, "git"),
          resolveRemote: () => `file://${origin}`,
          allowLocalRemotes: true,
        }),
        sandbox: new LocalSandbox(defaultPolicy, "test"),
        handler: new CommandStepHandler(handler),
        artifactRoot: join(root, "artifacts"),
        heartbeatMs: 200,
      }),
    };
  };

  async function taskWithRun() {
    const project = await call({
      method: "POST",
      url: "/api/v1/projects",
      headers: auth(tokens.owner, key("p")),
      payload: { organization_id: "org_acme", name: `W${n}`, repository_url: REMOTE },
    });
    const task = await call({
      method: "POST",
      url: `/api/v1/projects/${project.json().id}/tasks`,
      headers: auth(tokens.member, key("t")),
      payload: {
        title: "T",
        requested_outcome: "O",
        priority: "low",
        acceptance_criteria: [{ id: "a", description: "d" }],
        owner_files: ["feature.txt"],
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

  async function approvePlan(taskId: string) {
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
      payload: { reason: "ok" },
    });
  }

  const runOf = async (runId: string) =>
    (await call({ url: `/api/v1/workflow-runs/${runId}`, headers: auth(tokens.viewer) })).json();

  test("clones, runs allowlisted commands, returns artifacts and cleans up", async () => {
    const { taskId, runId } = await taskWithRun();
    const { root, worker } = makeWorker({
      intake: [["node", "-e", "console.log('intake')"]],
      implement: [["node", "-e", write]],
      verify: [["node", "-e", check]],
    });
    const done: string[] = [];
    for (let id = await worker.runOnce(); id; id = await worker.runOnce()) done.push(id);
    expect(done).toHaveLength(3); // intake, explore, plan; implement waits for plan approval

    await approvePlan(taskId);
    for (let id = await worker.runOnce(); id; id = await worker.runOnce()) done.push(id);
    const run = await runOf(runId);
    const steps = Object.fromEntries(
      run.executions.map((e: { step_id: string }) => [e.step_id, e]),
    ) as Record<string, { status: string; outputs: Record<string, unknown> }>;
    expect(steps.implement?.status).toBe("succeeded");
    expect(steps.implement?.outputs).toMatchObject({
      branch: `hub/${taskId}`,
      changed_files: ["feature.txt"],
    });
    expect(steps.verify?.status).toBe("succeeded");
    expect(steps.review?.status).toBe("succeeded");
    expect(steps.handoff?.status).toBe("awaiting_approval");

    const implementId = run.executions.find((e: { step_id: string }) => e.step_id === "implement").id;
    const patch = readFileSync(join(root, "artifacts", implementId, "changes.patch"), "utf8");
    expect(patch).toContain("+built");
    expect(readdirSync(join(root, "git", "worktrees"))).toEqual([]);

    const events = await call({
      url: `/api/v1/executions/${implementId}/events`,
      headers: auth(tokens.viewer),
    });
    expect(events.json().items.map((e: { event_type: string }) => e.event_type)).toEqual([
      "step.started",
      "workspace.ready",
      "command.finished",
      "step.finished",
    ]);
  });

  test("a disallowed command or a read-only step that writes fails the step", async () => {
    const first = await taskWithRun();
    const blocked = makeWorker({ intake: [["curl", "https://example.com"]] }).worker;
    await blocked.runOnce();
    const failed = await runOf(first.runId);
    expect(failed.status).toBe("failed");
    expect(
      failed.executions.find((e: { step_id: string }) => e.step_id === "intake").termination_reason,
    ).toContain("not allowlisted");

    const second = await taskWithRun();
    const writer = makeWorker({ intake: [["node", "-e", write]] });
    await writer.worker.runOnce();
    const run = await runOf(second.runId);
    expect(
      run.executions.find((e: { step_id: string }) => e.step_id === "intake").termination_reason,
    ).toContain("read-only step changed files");
    expect(readdirSync(join(writer.root, "git", "quarantine"))).toHaveLength(1);
  });

  test("a cancel request stops the running command and reports cancelled", async () => {
    const { runId } = await taskWithRun();
    const { worker } = makeWorker({ intake: [["node", "-e", "setTimeout(()=>{},30000)"]] });
    const running = worker.runOnce();
    let exeId: string | undefined;
    for (let i = 0; i < 50 && !exeId; i++) {
      await new Promise((r) => setTimeout(r, 50));
      const run = await runOf(runId);
      exeId = run.executions.find((e: { status: string }) => e.status === "leased")?.id;
    }
    await call({
      method: "POST",
      url: `/api/v1/executions/${exeId}/cancel`,
      headers: auth(tokens.owner, key("c")),
      payload: {},
    });
    await running;
    const run = await runOf(runId);
    expect(run.status).toBe("cancelled");
  });
});
