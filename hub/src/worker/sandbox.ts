import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { type CommandPolicy, checkCommand } from "./policy.js";

export interface RunSpec {
  argv: readonly string[];
  /** Host path of the worktree; mounted at /workspace inside a container. */
  workspace: string;
  env?: Record<string, string>;
  timeoutMs: number;
  outputCapBytes?: number;
  signal?: AbortSignal;
  /**
   * "none" (default) for project commands. "provider" for a model CLI: it gets the operator's
   * provider egress network and read-only credential mounts, which plain commands never see.
   */
  network?: "none" | "provider";
}

export interface RunResult {
  exitCode: number | null;
  timedOut: boolean;
  cancelled: boolean;
  stdout: string;
  stderr: string;
  truncated: boolean;
  durationMs: number;
}

export interface Sandbox {
  run(spec: RunSpec): Promise<RunResult>;
}

/** Only these variables ever reach a step; the worker's own environment (tokens included) never does. */
const ENV_ALLOW = /^(LANG|LC_[A-Z]+|TZ|CI|HUB_[A-Z_]+)$/;
const DEFAULT_CAP = 1024 * 1024;

function cleanEnv(env: Record<string, string> | undefined): Record<string, string> {
  const result: Record<string, string> = {};
  for (const [key, value] of Object.entries(env ?? {})) {
    if (ENV_ALLOW.test(key)) result[key] = value;
  }
  return result;
}

/** Spawns a process group, caps output, and kills the whole group on timeout or cancel. */
function supervise(
  command: string,
  args: string[],
  options: { cwd: string; env: Record<string, string>; spec: RunSpec; onKill?: () => void },
): Promise<RunResult> {
  const { spec } = options;
  const cap = spec.outputCapBytes ?? DEFAULT_CAP;
  const started = Date.now();
  return new Promise((resolvePromise, reject) => {
    const child = spawn(command, args, {
      cwd: options.cwd,
      env: options.env,
      detached: true,
      stdio: ["ignore", "pipe", "pipe"],
    });
    const out: Buffer[] = [];
    const err: Buffer[] = [];
    let size = 0;
    let truncated = false;
    let timedOut = false;
    let cancelled = false;
    const collect = (sink: Buffer[]) => (chunk: Buffer) => {
      if (size >= cap) {
        truncated = true;
        return;
      }
      const room = cap - size;
      if (chunk.length > room) truncated = true;
      const kept = chunk.subarray(0, room);
      sink.push(kept);
      size += kept.length;
    };
    child.stdout.on("data", collect(out));
    child.stderr.on("data", collect(err));
    const kill = () => {
      options.onKill?.();
      try {
        if (child.pid) process.kill(-child.pid, "SIGKILL");
      } catch {
        // already gone
      }
    };
    const timer = setTimeout(() => {
      timedOut = true;
      kill();
    }, spec.timeoutMs);
    const onAbort = () => {
      cancelled = true;
      kill();
    };
    if (spec.signal?.aborted) onAbort();
    spec.signal?.addEventListener("abort", onAbort, { once: true });
    child.on("error", (error) => {
      clearTimeout(timer);
      reject(error);
    });
    child.on("close", (code) => {
      clearTimeout(timer);
      spec.signal?.removeEventListener("abort", onAbort);
      resolvePromise({
        exitCode: code,
        timedOut,
        cancelled,
        stdout: Buffer.concat(out).toString("utf8"),
        stderr: Buffer.concat(err).toString("utf8"),
        truncated,
        durationMs: Date.now() - started,
      });
    });
  });
}

/**
 * Runs the command on the host, in the worktree, with a scrubbed environment. No isolation beyond
 * that: for tests and local development only, and refused in production.
 */
export class LocalSandbox implements Sandbox {
  constructor(
    private readonly policy: CommandPolicy,
    environment = process.env.NODE_ENV,
  ) {
    if (environment === "production")
      throw new Error("LocalSandbox is not an isolation boundary; use DockerSandbox");
  }

  run(spec: RunSpec): Promise<RunResult> {
    checkCommand(this.policy, spec.argv);
    const [program, ...args] = spec.argv as [string, ...string[]];
    return supervise(program, args, {
      cwd: spec.workspace,
      env: { PATH: process.env.PATH ?? "/usr/bin:/bin", HOME: spec.workspace, ...cleanEnv(spec.env) },
      spec,
    });
  }
}

export interface DockerOptions {
  /** Must be pinned by digest: name@sha256:<64 hex>. */
  image: string;
  policy: CommandPolicy;
  uid?: number;
  gid?: number;
  pidsLimit?: number;
  memoryMb?: number;
  cpus?: number;
  tmpfsMb?: number;
  nofile?: number;
  docker?: string;
  /** Docker network with egress limited to the provider (an H0-03 decision); unset means no provider runs. */
  providerNetwork?: string;
  /** Read-only credential mounts for provider runs, e.g. the CLI's auth directory. Never under /workspace. */
  providerMounts?: { source: string; target: string }[];
  /** HOME for provider runs, so the CLI finds its mounted config. Whether it must be writable is an open H0-01 finding. */
  providerHome?: string;
}

/**
 * The isolation flags proven by the H0-02 worker suite (tools/h0_worker_suite.py): no network,
 * read-only root, non-root user, all capabilities dropped, no-new-privileges, PID, memory, CPU and
 * file-descriptor limits, and a small noexec tmpfs. Only the worktree is writable.
 */
export class DockerSandbox implements Sandbox {
  constructor(private readonly options: DockerOptions) {
    if (!/^[a-z0-9./_:-]+@sha256:[a-f0-9]{64}$/.test(options.image)) {
      throw new Error("worker image must be pinned as name@sha256:<digest>");
    }
    for (const mount of options.providerMounts ?? []) {
      const target = mount.target.replace(/\/+$/, "");
      if (
        !target.startsWith("/") ||
        target === "/workspace" ||
        target.startsWith("/workspace/") ||
        target.includes("..")
      ) {
        throw new Error(`provider mount target ${mount.target} must be absolute and outside /workspace`);
      }
      if (mount.source.includes(",") || target.includes(","))
        throw new Error("mount paths may not contain commas");
    }
  }

  args(spec: RunSpec, name: string): string[] {
    const o = this.options;
    const env = Object.entries(cleanEnv(spec.env)).flatMap(([key, value]) => ["--env", `${key}=${value}`]);
    let network = ["--network", "none"];
    let mounts: string[] = [];
    if (spec.network === "provider") {
      if (!o.providerNetwork) throw new Error("no provider network configured; provider runs are disabled");
      network = ["--network", o.providerNetwork];
      mounts = (o.providerMounts ?? []).flatMap((m) => [
        "--mount",
        `type=bind,source=${m.source},target=${m.target},readonly`,
      ]);
    }
    return [
      "run",
      "--rm",
      "--name",
      name,
      "--label",
      "hub.worker=1",
      ...network,
      "--read-only",
      "--user",
      `${o.uid ?? 1000}:${o.gid ?? 1000}`,
      "--cap-drop",
      "ALL",
      "--security-opt",
      "no-new-privileges:true",
      "--pids-limit",
      String(o.pidsLimit ?? 256),
      "--memory",
      `${o.memoryMb ?? 2048}m`,
      "--memory-swap",
      `${o.memoryMb ?? 2048}m`,
      "--cpus",
      String(o.cpus ?? 2),
      "--ulimit",
      `nofile=${o.nofile ?? 1024}:${o.nofile ?? 1024}`,
      "--tmpfs",
      `/tmp:rw,noexec,nosuid,nodev,size=${o.tmpfsMb ?? 256}m`,
      "--mount",
      `type=bind,source=${spec.workspace},target=/workspace`,
      ...mounts,
      "--workdir",
      "/workspace",
      "--env",
      `HOME=${spec.network === "provider" && o.providerHome ? o.providerHome : "/tmp"}`,
      ...env,
      "--entrypoint",
      spec.argv[0] as string,
      o.image,
      ...spec.argv.slice(1),
    ];
  }

  run(spec: RunSpec): Promise<RunResult> {
    checkCommand(this.options.policy, spec.argv);
    const docker = this.options.docker ?? "docker";
    const name = `hub-step-${randomBytes(6).toString("hex")}`;
    return supervise(docker, this.args(spec, name), {
      cwd: spec.workspace,
      env: { PATH: process.env.PATH ?? "/usr/bin:/bin" },
      spec,
      // Killing the docker CLI does not stop the container; remove it explicitly.
      onKill: () => {
        spawn(docker, ["rm", "--force", name], { stdio: "ignore" }).on("error", () => undefined);
      },
    });
  }
}
