import { readFileSync } from "node:fs";
import { setTimeout as sleep } from "node:timers/promises";
import { z } from "zod";
import { CommandStepHandler, HubClient, Worker } from "./agent.js";
import { defaultPolicy } from "./policy.js";
import { ClaudeCodeAdapter } from "./providers/claudeCode.js";
import { ProviderStepHandler } from "./providers/handler.js";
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
  /** JSON: {"claude-code": {"models": ["sonnet"], "authenticated": true, "binary": "claude"}}. Optional. */
  PROVIDERS_FILE: z.string().min(1).optional(),
  /** Docker network whose egress is limited to provider endpoints (H0-03). Required for provider runs. */
  PROVIDER_NETWORK: z.string().min(1).optional(),
  /** JSON: [{"source": "/srv/hub/claude-home", "target": "/home/agent"}]. */
  PROVIDER_MOUNTS: z.string().optional(),
  PROVIDER_HOME: z.string().optional(),
});

const config = schema.parse(process.env);
// The token is read from a file so it never sits in the process environment that steps could inherit.
const token = readFileSync(config.HUB_WORKER_TOKEN_FILE, "utf8").trim();
const commands = z
  .record(z.string(), z.array(z.array(z.string()).min(1)))
  .parse(JSON.parse(readFileSync(config.STEP_COMMANDS_FILE, "utf8")));

const providerConfig = z
  .record(
    z.enum(["claude-code"]),
    z.object({
      models: z.array(z.string()),
      authenticated: z.boolean(),
      binary: z.string().default("claude"),
    }),
  )
  .parse(config.PROVIDERS_FILE ? JSON.parse(readFileSync(config.PROVIDERS_FILE, "utf8")) : {});
const adapters = Object.entries(providerConfig).map(
  ([, entry]) =>
    new ClaudeCodeAdapter({ models: entry.models, authenticated: entry.authenticated }, entry.binary),
);
// Provider CLIs may run only in print mode or to report their version.
const policy = {
  allow: {
    ...defaultPolicy.allow,
    ...Object.fromEntries(adapters.map((a) => [a.binary, ["-p", "--version"]])),
  },
};
const mounts = z
  .array(z.object({ source: z.string(), target: z.string() }))
  .parse(config.PROVIDER_MOUNTS ? JSON.parse(config.PROVIDER_MOUNTS) : []);

const sandbox =
  config.SANDBOX === "docker"
    ? new DockerSandbox({
        image: config.WORKER_IMAGE ?? "",
        policy,
        ...(config.PROVIDER_NETWORK ? { providerNetwork: config.PROVIDER_NETWORK } : {}),
        providerMounts: mounts,
        ...(config.PROVIDER_HOME ? { providerHome: config.PROVIDER_HOME } : {}),
      })
    : new LocalSandbox(policy, config.NODE_ENV);

const worker = new Worker({
  workerId: config.WORKER_ID,
  hub: new HubClient(config.HUB_URL, token),
  workspaces: new WorkspaceManager({ root: `${config.WORKSPACE_ROOT}/git` }),
  sandbox,
  providers: adapters,
  handler: new ProviderStepHandler(adapters, new CommandStepHandler(commands)),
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
