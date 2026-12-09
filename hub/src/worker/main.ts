import { readFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
import { z } from "zod";
import { CommandStepHandler, HubClient, Worker } from "./agent.js";
import { defaultPolicy } from "./policy.js";
import { DockerSandbox, LocalSandbox } from "./sandbox.js";
import { WorkspaceManager } from "./workspace.js";

const schema = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  HUB_URL: z.url(),
  HUB_WORKER_TOKEN_FILE: z.string().min(1),
  WORKER_ID: z.string().regex(/^wkr_[a-z0-9][a-z0-9-]{2,63}$/),
  WORKSPACE_ROOT: z.string().min(1),
  SANDBOX: z.enum(["docker", "local"]).default("docker"),
  WORKER_IMAGE: z.string().optional(),
  /** JSON map of step action -> argv[][]; the deterministic H2 handler. */
  STEP_COMMANDS_FILE: z.string().min(1),
  POLL_MS: z.coerce.number().int().min(250).default(5000),
});

const config = schema.parse(process.env);
// The token is read from a file so it never sits in the process environment that steps could inherit.
const token = readFileSync(config.HUB_WORKER_TOKEN_FILE, "utf8").trim();
const commands = z
  .record(z.string(), z.array(z.array(z.string()).min(1)))
  .parse(JSON.parse(readFileSync(config.STEP_COMMANDS_FILE, "utf8")));

const sandbox =
  config.SANDBOX === "docker"
    ? new DockerSandbox({ image: config.WORKER_IMAGE ?? "", policy: defaultPolicy })
    : new LocalSandbox(defaultPolicy, config.NODE_ENV);

const worker = new Worker({
  workerId: config.WORKER_ID,
  hub: new HubClient(config.HUB_URL, token),
  workspaces: new WorkspaceManager({ root: `${config.WORKSPACE_ROOT}/git` }),
  sandbox,
  handler: new CommandStepHandler(commands),
  artifactRoot: `${config.WORKSPACE_ROOT}/artifacts`,
});

let stopping = false;
process.on("SIGTERM", () => {
  stopping = true;
});
process.on("SIGINT", () => {
  stopping = true;
});

while (!stopping) {
  try {
    if ((await worker.runOnce()) === null) await sleep(config.POLL_MS);
  } catch (error) {
    console.error("worker iteration failed", error);
    await sleep(config.POLL_MS);
  }
}
