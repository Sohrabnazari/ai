import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { main } from "../src/cli/hub.js";
import { CommandStepHandler, HubClient, Worker } from "../src/worker/agent.js";
import { defaultPolicy } from "../src/worker/policy.js";
import { LocalSandbox } from "../src/worker/sandbox.js";
import { WorkspaceManager } from "../src/worker/workspace.js";
import { appFor, createTestDb, listen, type TestDb, tokens } from "./helpers.js";

let db: TestDb;
let server: ReturnType<typeof appFor>;
let base: string;
let scratch: string;
let origin: string;

beforeAll(async () => {
  db = await createTestDb();
  server = appFor(db.pool);
  await listen(server);
  base = `http://127.0.0.1:${(server.server.address() as { port: number }).port}`;
  scratch = mkdtempSync(join(tmpdir(), "hub-cli-"));
  origin = join(scratch, "origin");
  mkdirSync(origin);
  const env = { ...process.env, GIT_CONFIG_GLOBAL: "/dev/null", GIT_CONFIG_NOSYSTEM: "1", HOME: scratch };
  const git = (...args: string[]) => execFileSync("git", args, { cwd: origin, env });
  git("init", "-q", "-b", "main");
  writeFileSync(join(origin, "README.md"), "hi\n");
  git("add", ".");
  git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init");
});
afterAll(async () => {
  await server.close();
  await db.drop();
  rmSync(scratch, { recursive: true, force: true });
});

/** Runs the CLI in-process against the test server with the given person's token file. */
async function hub(token: string, ...argv: string[]) {
  const file = join(scratch, `token-${token.slice(0, 6)}`);
  writeFileSync(file, `${token}\n`);
  const out: string[] = [];
  const err: string[] = [];
  const code = await main(argv, {
    fetch,
    out: (line) => out.push(line),
    err: (line) => err.push(line),
    env: { HUB_URL: base, HUB_TOKEN_FILE: file },
  });
  return { code, out: out.join("\n"), err: err.join("\n") };
}
const json = async (token: string, ...argv: string[]) => {
  const result = await hub(token, ...argv, "--json");
  if (result.code !== 0) throw new Error(result.err);
  return JSON.parse(result.out);
};

test("an operator runs a task end to end from the CLI, without shell access to the Hub", async () => {
  const project = await json(
    tokens.owner,
    "project-create",
    "org_acme",
    "CLI",
    "--repo",
    "https://example.test/c.git",
  );
  const task = await json(
    tokens.member,
    "task-create",
    project.id,
    "--title",
    "Add file",
    "--outcome",
    "file exists",
    "--criteria",
    "a1:file exists",
    "--owner",
    "out.txt",
  );
  const run = await json(tokens.owner, "run", task.id);
  expect(run.status).toBe("running");

  const worker = new Worker({
    workerId: "wkr_cli-1",
    hub: new HubClient(base, tokens.worker),
    workspaces: new WorkspaceManager({
      root: join(scratch, "ws"),
      resolveRemote: () => `file://${origin}`,
      allowLocalRemotes: true,
    }),
    sandbox: new LocalSandbox(defaultPolicy, "test"),
    handler: new CommandStepHandler({
      implement: [["node", "-e", "require('fs').writeFileSync('out.txt','x')"]],
      verify: [["node", "-e", "process.exit(7)"]],
    }),
    artifactRoot: join(scratch, "artifacts"),
    heartbeatMs: 200,
  });
  for (let id = await worker.runOnce(); id; id = await worker.runOnce()) {
    // intake, explore, plan
  }

  const approvals = await hub(tokens.viewer, "approvals", "--project", project.id);
  expect(approvals.out).toContain("approve_plan");
  expect((await hub(tokens.member, "approve-plan", task.id)).code).toBe(1); // members cannot decide
  expect((await json(tokens.owner, "approve-plan", task.id, "--reason", "fine")).status).toBe("implementing");
  for (let id = await worker.runOnce(); id; id = await worker.runOnce()) {
    // implement, then verify fails (max_attempts 1)
  }

  const status = await hub(tokens.viewer, "status", run.id);
  expect(status.out).toMatch(/verify\s+failed/);
  const failed = (await json(tokens.viewer, "status", run.id)).executions.find(
    (e: { step_id: string }) => e.step_id === "verify",
  );
  const logs = await hub(tokens.viewer, "logs", failed.id);
  expect(logs.out).toContain("command.finished");
  expect(logs.out).toContain("termination: command exited 7: node");

  const overview = await hub(tokens.viewer, "overview", project.id);
  expect(overview.out).toContain("tasks: verifying=1");
  expect(overview.out).toContain("command exited 7");

  const evidence = await json(tokens.viewer, "evidence", task.id);
  expect(
    evidence.attempts.map((a: { step_id: string; outcome: string }) => `${a.step_id}:${a.outcome}`),
  ).toEqual([
    "intake:succeeded",
    "explore:succeeded",
    "plan:succeeded",
    "implement:succeeded",
    "verify:failed",
  ]);
  expect(evidence.transitions.map((t: { action: string }) => t.action)).toEqual([
    "start_preparation",
    "begin_exploration",
    "submit_plan",
    "approve_plan",
    "submit_for_verification",
  ]);

  const admin = await hub(tokens.owner, "admin", "org_acme");
  expect(admin.code).toBe(0);
  expect(admin.out).toContain("wkr_cli-1");
  expect(admin.out).toContain("failures (24h):");
  expect((await hub(tokens.member, "admin", "org_acme")).err).toContain("HTTP 403");
  expect((await hub(tokens.outsider, "overview", project.id)).err).toContain("HTTP 404");
});

test("usage errors and configuration problems exit non-zero with a message", async () => {
  expect((await hub(tokens.owner)).code).toBe(2);
  expect((await hub(tokens.owner, "nope")).err).toContain("unknown command nope");
  const out: string[] = [];
  const code = await main(["projects"], { fetch, out: (l) => out.push(l), err: (l) => out.push(l), env: {} });
  expect(code).toBe(1);
  expect(out.join("")).toContain("HUB_URL is not set");
});
