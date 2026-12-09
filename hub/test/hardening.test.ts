import { execFileSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import pg from "pg";
import { StaticTokenAuthenticator } from "../src/auth/authenticator.js";
import { migrate } from "../src/db/migrate.js";
import { migrations } from "../src/db/migrations.js";
import { bootstrapOrganization } from "../src/domain/store.js";
import { buildApp } from "../src/http/app.js";
import { CommandStepHandler, HubClient, Worker } from "../src/worker/agent.js";
import { defaultPolicy } from "../src/worker/policy.js";
import { DockerSandbox, LocalSandbox } from "../src/worker/sandbox.js";
import { WorkspaceManager } from "../src/worker/workspace.js";
import { auth, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

const other = { owner: `other-owner-${"q".repeat(24)}`, worker: `other-worker-${"z".repeat(24)}` };
const principals = {
  [tokens.owner]: { id: "usr_owner", type: "user" as const },
  [tokens.viewer]: { id: "usr_viewer", type: "user" as const },
  [tokens.member]: { id: "usr_member", type: "user" as const },
  [tokens.worker]: { id: "svc_worker", type: "service" as const },
  [other.owner]: { id: "usr_other", type: "user" as const },
  [other.worker]: { id: "svc_other", type: "service" as const },
};
const appWith = (pool: pg.Pool) =>
  buildApp({ pool, authenticator: new StaticTokenAuthenticator(principals, "test") });

let db: TestDb;
let scratch: string;
let origin: string;
let n = 0;
const key = (label: string) => `${label}-${++n}-idempotency`;
const gitEnv = () => ({
  ...process.env,
  GIT_CONFIG_GLOBAL: "/dev/null",
  GIT_CONFIG_NOSYSTEM: "1",
  HOME: scratch,
});

beforeAll(async () => {
  db = await createTestDb();
  await bootstrapOrganization(
    db.pool,
    { id: "org_other", name: "Other" },
    { id: "usr_other", displayName: "Other" },
  );
  await db.pool.query(
    `INSERT INTO users (id, kind, display_name) VALUES ('svc_other', 'service', 'Other worker');
     INSERT INTO organization_memberships (organization_id, user_id, role) VALUES ('org_other', 'svc_other', 'maintainer');`,
  );
  scratch = mkdtempSync(join(tmpdir(), "hub-hard-"));
  origin = join(scratch, "origin");
  mkdirSync(origin);
  const git = (...args: string[]) => execFileSync("git", args, { cwd: origin, env: gitEnv() });
  git("init", "-q", "-b", "main");
  writeFileSync(join(origin, "README.md"), "hi\n");
  git("add", ".");
  git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init");
});
afterAll(async () => {
  await db.drop();
  rmSync(scratch, { recursive: true, force: true });
});

async function seedRun(
  call: Awaited<ReturnType<typeof listen>>,
  owner: string,
  org: string,
  owners: string[],
) {
  const project = await call({
    method: "POST",
    url: "/api/v1/projects",
    headers: auth(owner, key("p")),
    payload: { organization_id: org, name: `P${n}`, repository_url: "https://example.test/h.git" },
  });
  const task = await call({
    method: "POST",
    url: `/api/v1/projects/${project.json().id}/tasks`,
    headers: auth(owner, key("t")),
    payload: {
      title: "T",
      requested_outcome: "O",
      priority: "low",
      acceptance_criteria: [{ id: "a", description: "d" }],
      owner_files: owners,
      execution_policy: { autonomy: "supervised", write_mode: "worktree", timeout_seconds: 60 },
    },
  });
  const run = await call({
    method: "POST",
    url: `/api/v1/tasks/${task.json().id}/workflow-runs`,
    headers: auth(owner, key("r")),
    payload: { template_id: "feature-delivery", template_version: "1.0.0" },
  });
  return { projectId: project.json().id as string, taskId: task.json().id as string, run: run.json() };
}

describe("cross-organization isolation", () => {
  test("workers claim only their organization's work and people see only their own projects", async () => {
    const app = appWith(db.pool);
    const call = await listen(app);
    const theirs = await seedRun(call, other.owner, "org_other", ["x.txt"]);
    const claim = (token: string) =>
      call({
        method: "POST",
        url: "/api/v1/worker/claims",
        headers: auth(token),
        payload: { worker_id: "wkr_iso-1" },
      });

    expect((await claim(tokens.worker)).statusCode).toBe(204);
    const mine = await claim(other.worker);
    expect(mine.statusCode).toBe(201);
    const exe = mine.json().execution.id as string;

    for (const url of [
      `/api/v1/executions/${exe}`,
      `/api/v1/executions/${exe}/logs`,
      `/api/v1/executions/${exe}/events`,
      `/api/v1/workflow-runs/${theirs.run.id}`,
      `/api/v1/tasks/${theirs.taskId}/evidence`,
      `/api/v1/projects/${theirs.projectId}/overview`,
    ]) {
      expect({ url, status: (await call({ url, headers: auth(tokens.owner) })).statusCode }).toEqual({
        url,
        status: 404,
      });
    }
    expect(
      (await call({ url: "/api/v1/admin/overview?organization_id=org_other", headers: auth(tokens.owner) }))
        .statusCode,
    ).toBe(403);
    // Another organization's worker cannot drive this lease even with the token, unless it holds it.
    const stolen = await call({
      method: "POST",
      url: `/api/v1/worker/executions/${exe}/complete`,
      headers: { ...auth(tokens.worker), "lease-token": "y".repeat(32) },
      payload: { outcome: "succeeded" },
    });
    expect(stolen.statusCode).toBe(409);
    await app.close();
  });
});

describe("crash, restart and duplicate delivery", () => {
  test("a lease survives a Hub restart; a duplicated completion is applied once", async () => {
    let app = appWith(db.pool);
    let call = await listen(app);
    await db.pool.query(
      "UPDATE executions SET status = 'cancelled' WHERE status IN ('ready', 'pending', 'awaiting_approval')",
    );
    await seedRun(call, tokens.owner, "org_acme", ["r.txt"]);
    const claimed = await call({
      method: "POST",
      url: "/api/v1/worker/claims",
      headers: auth(tokens.worker),
      payload: { worker_id: "wkr_restart-1" },
    });
    const { execution, lease_token } = claimed.json();
    await app.close();

    app = appWith(db.pool);
    call = await listen(app);
    const done = () =>
      call({
        method: "POST",
        url: `/api/v1/worker/executions/${execution.id}/complete`,
        headers: { ...auth(tokens.worker), "lease-token": lease_token },
        payload: { outcome: "succeeded", outputs: {} },
      });
    const results = await Promise.all([done(), done(), done()]);
    expect(results.map((r) => r.statusCode).sort()).toEqual([200, 409, 409]);
    const attempts = await db.pool.query("SELECT outcome FROM execution_attempts WHERE execution_id = $1", [
      execution.id,
    ]);
    expect(attempts.rows).toEqual([{ outcome: "succeeded" }]);
    await app.close();
  });
});

describe("hostile repository content", () => {
  const manager = () =>
    new WorkspaceManager({
      root: join(mkdtempSync(join(scratch, "w-")), "git"),
      resolveRemote: () => `file://${origin}`,
      allowLocalRemotes: true,
    });

  test("git hooks never run on the host", async () => {
    const ws = manager();
    await ws.syncMirror("prj_hooks", "https://example.test/h.git");
    const marker = join(scratch, "hook-ran");
    const hook = join(ws.mirrorPath("prj_hooks"), "hooks", "post-checkout");
    writeFileSync(hook, `#!/bin/sh\ntouch ${marker}\n`);
    chmodSync(hook, 0o755);
    await ws.createWorktree("prj_hooks", "tsk_hooks", "exe_hooks0001", "main", true);
    expect(existsSync(marker)).toBe(false);
  });

  test("a step that plants a symlink to a host path fails before anything is committed", async () => {
    const app = appWith(db.pool);
    const call = await listen(app);
    await db.pool.query(
      "UPDATE executions SET status = 'cancelled' WHERE status IN ('ready', 'pending', 'awaiting_approval')",
    );
    const { taskId, run } = await seedRun(call, tokens.owner, "org_acme", ["leak"]);
    const ws = manager();
    const base = `http://127.0.0.1:${(app.server.address() as { port: number }).port}`;
    const worker = new Worker({
      workerId: "wkr_symlink-1",
      hub: new HubClient(base, tokens.worker),
      workspaces: ws,
      sandbox: new LocalSandbox(defaultPolicy, "test"),
      handler: new CommandStepHandler({
        implement: [["node", "-e", "require('fs').symlinkSync('/etc/passwd','leak')"]],
      }),
      artifactRoot: join(scratch, "artifacts"),
      heartbeatMs: 200,
    });
    for (let id = await worker.runOnce(); id; id = await worker.runOnce()) {
      // up to the plan gate
    }
    await call({
      method: "POST",
      url: `/api/v1/tasks/${taskId}/approve-plan`,
      headers: auth(tokens.owner, key("ap")),
      payload: {},
    });
    for (let id = await worker.runOnce(); id; id = await worker.runOnce()) {
      // implement, twice
    }
    const after = (
      await call({ url: `/api/v1/workflow-runs/${run.id}`, headers: auth(tokens.viewer) })
    ).json();
    const implement = after.executions.find((e: { step_id: string }) => e.step_id === "implement");
    expect(implement.status).toBe("failed");
    expect(implement.termination_reason).toContain("symlinks pointing outside the workspace: leak");
    const log = execFileSync("git", ["log", "--format=%s", `hub/${taskId}`], {
      cwd: ws.mirrorPath(run.project_id),
      env: gitEnv(),
    });
    expect(log.toString().trim()).toBe("init");
    await app.close();
  });
});

describe("upgrade rehearsal", () => {
  test("data written under an older schema survives migrating to the latest", async () => {
    const name = `hub_upgrade_${randomBytes(4).toString("hex")}`;
    await db.pool.query(`CREATE DATABASE ${name}`);
    const url = new URL(db.url);
    url.pathname = `/${name}`;
    const pool = new pg.Pool({ connectionString: url.toString() });
    try {
      expect(await migrate(pool, migrations.slice(0, 1))).toEqual([1]);
      // Plain SQL: today's bootstrapOrganization writes tables that schema 1 does not have yet.
      await pool.query(
        `INSERT INTO organizations (id, name) VALUES ('org_old', 'Old');
         INSERT INTO users (id, kind, display_name) VALUES ('usr_old', 'user', 'Old');
         INSERT INTO organization_memberships (organization_id, user_id, role) VALUES ('org_old', 'usr_old', 'owner');
         INSERT INTO projects (id, organization_id, name) VALUES ('prj_legacy', 'org_old', 'Legacy');
         INSERT INTO tasks (id, project_id, title, requested_outcome, priority, acceptance_criteria, execution_policy, created_by)
         VALUES ('tsk_legacy', 'prj_legacy', 'Old task', 'still here', 'low', '[{"id":"a","description":"d"}]',
                 '{"autonomy":"supervised","write_mode":"worktree","timeout_seconds":60}', 'usr_old');`,
      );
      expect(await migrate(pool)).toEqual(migrations.slice(1).map((m) => m.id));
      expect(await migrate(pool)).toEqual([]);
      const { rows } = await pool.query("SELECT title, status FROM tasks WHERE id = 'tsk_legacy'");
      expect(rows).toEqual([{ title: "Old task", status: "queued" }]);
      // Migration 6 gives organizations that predate autonomy policies the documented default.
      const policies = await pool.query("SELECT scope_id, version, body FROM autonomy_policies");
      expect(policies.rows).toEqual([
        {
          scope_id: "org_old",
          version: 1,
          body: expect.objectContaining({ operating_mode: "hybrid", autonomy_level: "supervised" }),
        },
      ]);
    } finally {
      await pool.end();
      await db.pool.query(`DROP DATABASE IF EXISTS ${name} WITH (FORCE)`);
    }
  });
});

const dockerImage = process.env.HUB_TEST_DOCKER_IMAGE;
(dockerImage ? describe : describe.skip)("resource exhaustion (live docker)", () => {
  test("a fork bomb hits the PID limit instead of the host", async () => {
    const sandbox = new DockerSandbox({
      image: dockerImage as string,
      policy: { allow: { sh: ["-c"] } },
      pidsLimit: 32,
    });
    const result = await sandbox.run({
      argv: [
        "sh",
        "-c",
        "i=0; while [ $i -lt 200 ]; do sleep 30 & i=$((i+1)); done 2>&1 | head -1; echo spawned",
      ],
      workspace: scratch,
      timeoutMs: 30_000,
    });
    expect(`${result.stdout}${result.stderr}`).toMatch(
      /can't fork|Resource temporarily unavailable|Cannot fork/i,
    );
  });
});
