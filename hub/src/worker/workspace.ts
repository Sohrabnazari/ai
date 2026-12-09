import { execFile } from "node:child_process";
import { createHash } from "node:crypto";
import { lstat, mkdir, readFile, readlink, realpath, rename } from "node:fs/promises";
import { dirname, isAbsolute, join, relative, resolve, sep } from "node:path";
import { promisify } from "node:util";
import { executionId, projectId, taskId } from "./envelope.js";

const run = promisify(execFile);

export class WorkspaceError extends Error {}

export interface WorkspaceOptions {
  root: string;
  /** Maps a project's repository URL to the URL to fetch. Tests map https URLs to local fixtures. */
  resolveRemote?: (url: string) => string;
  /** Only https remotes are accepted unless this is set (tests and local fixtures). */
  allowLocalRemotes?: boolean;
  /**
   * Extra `git -c` settings used for pushes only, e.g. a credential helper reading the secret store
   * (an H0-03 decision). Fetches never get them.
   */
  pushConfig?: string[];
}

export interface Worktree {
  path: string;
  /** The task branch when the step may write; null for a detached, read-only checkout. */
  branch: string | null;
  baseSha: string;
}

export interface Capture {
  headSha: string;
  changedFiles: string[];
  patch: string;
  patchSha256: string;
}

/**
 * Persistent per-project mirrors plus one worktree per execution, laid out as
 *   <root>/mirrors/<project>.git, <root>/worktrees/<execution>, <root>/quarantine/<execution>-<ts>.
 * Git runs on the host with system and global config disabled; worker processes never see the mirror.
 */
export class WorkspaceManager {
  private readonly root: string;

  constructor(private readonly options: WorkspaceOptions) {
    this.root = resolve(options.root);
  }

  private async git(cwd: string, ...args: string[]): Promise<string> {
    return this.gitWith([], cwd, ...args);
  }

  private async gitWith(config: string[], cwd: string, ...args: string[]): Promise<string> {
    const { stdout } = await run(
      "git",
      [
        "-c",
        "core.hooksPath=/dev/null",
        "-c",
        "core.symlinks=false",
        ...config.flatMap((c) => ["-c", c]),
        ...args,
      ],
      {
        cwd,
        env: {
          PATH: process.env.PATH ?? "/usr/bin:/bin",
          HOME: this.root,
          GIT_CONFIG_NOSYSTEM: "1",
          GIT_CONFIG_GLOBAL: "/dev/null",
          GIT_TERMINAL_PROMPT: "0",
          GIT_AUTHOR_NAME: "hub-worker",
          GIT_AUTHOR_EMAIL: "hub-worker@localhost",
          GIT_COMMITTER_NAME: "hub-worker",
          GIT_COMMITTER_EMAIL: "hub-worker@localhost",
        },
        maxBuffer: 64 * 1024 * 1024,
      },
    );
    return stdout;
  }

  /** Resolves a child of root and refuses anything that escapes it. */
  private inside(...parts: string[]): string {
    const path = resolve(this.root, ...parts);
    const rel = relative(this.root, path);
    if (rel === "" || rel.startsWith("..") || rel.split(sep).includes("..")) {
      throw new WorkspaceError(`path escapes workspace root: ${parts.join("/")}`);
    }
    return path;
  }

  private remote(url: string): string {
    const resolved = this.options.resolveRemote?.(url) ?? url;
    if (resolved.startsWith("https://")) return resolved;
    if (this.options.allowLocalRemotes && resolved.startsWith("file://")) return resolved;
    throw new WorkspaceError(`refusing remote ${resolved}: only https is allowed`);
  }

  mirrorPath(project: string): string {
    return this.inside("mirrors", `${projectId.parse(project)}.git`);
  }

  worktreePath(execution: string): string {
    return this.inside("worktrees", executionId.parse(execution));
  }

  /** Clones the project mirror once, then fetches. Serialized per project by the caller's lease. */
  async syncMirror(project: string, repositoryUrl: string): Promise<string> {
    const mirror = this.mirrorPath(project);
    const url = this.remote(repositoryUrl);
    await mkdir(this.inside("mirrors"), { recursive: true });
    const exists = await lstat(mirror).then(
      (stat) => stat.isDirectory(),
      () => false,
    );
    if (!exists) {
      await this.git(this.root, "clone", "--bare", "--", url, mirror);
    }
    // Upstream lands in refs/remotes/origin so pruning never touches the hub/* task branches.
    await this.git(mirror, "fetch", "--prune", "--", url, "+refs/heads/*:refs/remotes/origin/*");
    return mirror;
  }

  /**
   * One branch per task (hub/<task>), created from the upstream base on the first step, so later
   * steps see earlier commits. Writing steps check the branch out; read-only steps get a detached
   * checkout of its head. The SHA the step started from is recorded before any work happens.
   */
  async createWorktree(
    project: string,
    task: string,
    execution: string,
    baseRef: string,
    writable: boolean,
  ): Promise<Worktree> {
    const mirror = this.mirrorPath(project);
    const path = this.worktreePath(execution);
    const branch = `hub/${taskId.parse(task)}`;
    const exists = await this.git(mirror, "rev-parse", "--verify", "--quiet", `refs/heads/${branch}`).then(
      () => true,
      () => false,
    );
    if (!exists) {
      const upstream = (
        await this.git(mirror, "rev-parse", "--verify", `refs/remotes/origin/${baseRef}^{commit}`)
      ).trim();
      await this.git(mirror, "branch", "--", branch, upstream);
    }
    const baseSha = (await this.git(mirror, "rev-parse", "--verify", `refs/heads/${branch}^{commit}`)).trim();
    await mkdir(this.inside("worktrees"), { recursive: true });
    if (writable) {
      await this.git(mirror, "worktree", "add", "--", path, branch);
    } else {
      await this.git(mirror, "worktree", "add", "--detach", "--", path, baseSha);
    }
    return { path, branch: writable ? branch : null, baseSha };
  }

  /**
   * The worktree's .git must be a regular file pointing at this mirror's worktree metadata.
   * Anything else (a symlink, a directory, a pointer elsewhere) means the sandbox tampered with it.
   */
  async verify(project: string, execution: string): Promise<void> {
    const path = this.worktreePath(execution);
    const pointer = join(path, ".git");
    const stat = await lstat(pointer).catch(() => null);
    if (!stat?.isFile()) throw new WorkspaceError(".git is not a regular file");
    const match = /^gitdir: (.+)\n?$/.exec(await readFile(pointer, "utf8"));
    const expected = join(await realpath(this.mirrorPath(project)), "worktrees", execution);
    if (!match?.[1] || resolve(path, match[1]) !== expected) {
      throw new WorkspaceError(".git points outside this execution's worktree metadata");
    }
  }

  /**
   * For a writing step, commits what it left on the task branch. For a read-only step nothing is
   * committed: any change shows up in changedFiles as a violation and the worktree is quarantined.
   */
  async capture(project: string, worktree: Worktree, execution: string, message: string): Promise<Capture> {
    await this.verify(project, execution);
    const path = this.worktreePath(execution);
    const baseSha = worktree.baseSha;
    if (!worktree.branch) {
      const dirty = (await this.git(path, "status", "--porcelain", "-z", "--untracked-files=all"))
        .split("\0")
        .filter(Boolean)
        .map((line) => line.slice(3));
      return {
        headSha: baseSha,
        changedFiles: dirty,
        patch: "",
        patchSha256: createHash("sha256").digest("hex"),
      };
    }
    await this.git(path, "add", "--all");
    const staged = await this.git(path, "diff", "--cached", "--name-only", "-z");
    if (staged.length > 0) {
      await this.git(path, "commit", "--no-verify", "--no-gpg-sign", "-m", message);
    }
    const headSha = (await this.git(path, "rev-parse", "HEAD")).trim();
    const changedFiles = (await this.git(path, "diff", "--name-only", "-z", baseSha, headSha))
      .split("\0")
      .filter(Boolean);
    const patch = await this.git(path, "diff", "--binary", baseSha, headSha);
    return {
      headSha,
      changedFiles,
      patch,
      patchSha256: createHash("sha256").update(patch).digest("hex"),
    };
  }

  /** Paths the step changed (tracked or untracked), before anything is committed. */
  async pending(project: string, execution: string): Promise<string[]> {
    await this.verify(project, execution);
    const status = await this.git(
      this.worktreePath(execution),
      "status",
      "--porcelain",
      "-z",
      "--untracked-files=all",
    );
    const entries = status.split("\0").filter(Boolean);
    const paths: string[] = [];
    for (let i = 0; i < entries.length; i++) {
      const entry = entries[i] as string;
      paths.push(entry.slice(3));
      // A rename or copy is followed by its source path; both count as touched.
      if (entry[0] === "R" || entry[0] === "C") paths.push(entries[++i] as string);
    }
    return paths;
  }

  /**
   * Changed paths that are symlinks pointing outside the worktree. Git would store them as links, but
   * a later step, reviewer or consumer of the branch could follow them, so they are refused.
   */
  async escapingSymlinks(execution: string, paths: string[]): Promise<string[]> {
    const root = this.worktreePath(execution);
    const escaping: string[] = [];
    for (const file of paths) {
      const full = join(root, file);
      const stat = await lstat(full).catch(() => null);
      if (!stat?.isSymbolicLink()) continue;
      const target = resolve(dirname(full), await readlink(full));
      const rel = relative(root, target);
      if (rel === "" || rel.startsWith("..") || isAbsolute(rel)) escaping.push(file);
    }
    return escaping;
  }

  /**
   * Pushes the task branch at exactly the approved commit, without force. Refuses if the branch has
   * moved since approval, and confirms the remote ref afterwards.
   */
  async publish(project: string, effect: { repository_url: string; branch: string; head_sha: string }) {
    const mirror = this.mirrorPath(project);
    const local = (
      await this.git(mirror, "rev-parse", "--verify", `refs/heads/${effect.branch}^{commit}`)
    ).trim();
    if (local !== effect.head_sha) {
      throw new WorkspaceError(`branch ${effect.branch} is at ${local}, not the approved ${effect.head_sha}`);
    }
    const url = this.remote(effect.repository_url);
    const config = this.options.pushConfig ?? [];
    await this.gitWith(
      config,
      mirror,
      "push",
      "--no-verify",
      "--",
      url,
      `${effect.head_sha}:refs/heads/${effect.branch}`,
    );
    const remote = (
      await this.gitWith(config, mirror, "ls-remote", "--", url, `refs/heads/${effect.branch}`)
    ).split("\t")[0];
    if (remote !== effect.head_sha)
      throw new WorkspaceError("remote branch does not match the approved commit");
    return { repository_url: effect.repository_url, branch: effect.branch, head_sha: effect.head_sha };
  }

  /**
   * Removes a worktree; the task branch stays for later steps and the handoff. A dirty or tampered worktree is moved to quarantine instead
   * of deleted, so a failed or cancelled run never silently loses work or evidence.
   */
  async release(project: string, execution: string): Promise<"removed" | "quarantined"> {
    const path = this.worktreePath(execution);
    const mirror = this.mirrorPath(project);
    let clean = false;
    try {
      await this.verify(project, execution);
      clean = (await this.git(path, "status", "--porcelain")).trim() === "";
    } catch {
      clean = false;
    }
    if (clean) {
      await this.git(mirror, "worktree", "remove", "--", path);
      return "removed";
    }
    await mkdir(this.inside("quarantine"), { recursive: true });
    await rename(path, this.inside("quarantine", `${execution}-${Date.now()}`));
    await this.git(mirror, "worktree", "prune");
    return "quarantined";
  }
}
