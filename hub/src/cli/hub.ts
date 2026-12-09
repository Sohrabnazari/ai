import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { parseArgs } from "node:util";

/**
 * Operator CLI. Every command is a thin call to the /api/v1 HTTP API with the caller's own
 * credentials, so the CLI can do nothing the API would not let that person do.
 *
 *   HUB_URL=https://hub.example  HUB_TOKEN_FILE=~/.hub-token  hub <command> [args]
 */
const USAGE = `usage: hub <command>

  projects                                   list projects
  project-create <org_id> <name> [--repo URL] [--branch main]
  overview <project_id>                      task counts, running runs, failures
  tasks <project_id>                         list tasks
  task-create <project_id> --title T --outcome O --criteria "id:text" [--criteria ...]
              [--owner FILE ...] [--priority medium] [--timeout 3600]
  task <task_id>                             task with transitions
  run <task_id> [--template feature-delivery@1.0.0]
  status <run_id>                            run and its steps
  logs <execution_id>                        execution log
  evidence <task_id>                         attempts, routing, usage, approvals, transitions
  approvals [--project P] [--state pending]
  approve <approval_id> [--reason R]
  reject <approval_id> [--reason R]
  approve-plan <task_id> [--reason R]
  cancel <execution_id>
  admin <org_id>                             workers, queue, failures (org admins)

  --json prints raw responses.`;

export interface Io {
  fetch: typeof fetch;
  out: (line: string) => void;
  err: (line: string) => void;
  env: Record<string, string | undefined>;
}

class CliError extends Error {}

export async function main(argv: string[], io: Io): Promise<number> {
  let parsed: ReturnType<typeof parse>;
  try {
    parsed = parse(argv);
  } catch (error) {
    io.err((error as Error).message);
    io.err(USAGE);
    return 2;
  }
  const { values, positionals } = parsed;
  const [command, ...args] = positionals;
  if (!command || values.help) {
    io.out(USAGE);
    return command ? 0 : 2;
  }
  try {
    const client = clientFrom(io);
    const result = await run(client, command, args, values);
    if (typeof result === "string") io.out(result.trimEnd());
    else io.out(values.json ? JSON.stringify(result, null, 2) : render(command, result));
    return 0;
  } catch (error) {
    io.err(error instanceof CliError ? error.message : `error: ${(error as Error).message}`);
    return 1;
  }
}

function parse(argv: string[]) {
  return parseArgs({
    args: argv,
    allowPositionals: true,
    options: {
      json: { type: "boolean" },
      help: { type: "boolean", short: "h" },
      repo: { type: "string" },
      branch: { type: "string" },
      title: { type: "string" },
      outcome: { type: "string" },
      criteria: { type: "string", multiple: true },
      owner: { type: "string", multiple: true },
      priority: { type: "string" },
      timeout: { type: "string" },
      template: { type: "string" },
      project: { type: "string" },
      state: { type: "string" },
      reason: { type: "string" },
    },
  });
}
type Values = ReturnType<typeof parse>["values"];

interface Client {
  get(path: string, accept?: string): Promise<unknown>;
  post(path: string, body: unknown): Promise<unknown>;
}

function clientFrom(io: Io): Client {
  const base = io.env.HUB_URL;
  if (!base) throw new CliError("HUB_URL is not set");
  const tokenFile = io.env.HUB_TOKEN_FILE;
  if (!tokenFile)
    throw new CliError("HUB_TOKEN_FILE is not set (the token is read from a file, not the environment)");
  const token = readFileSync(tokenFile, "utf8").trim();
  const request = async (method: string, path: string, body?: unknown, accept?: string) => {
    const response = await io.fetch(`${base.replace(/\/$/, "")}/api/v1${path}`, {
      method,
      headers: {
        authorization: `Bearer ${token}`,
        ...(accept ? { accept } : {}),
        ...(body !== undefined
          ? { "content-type": "application/json", "idempotency-key": `cli-${randomUUID()}` }
          : {}),
      },
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
    const text = await response.text();
    if (!response.ok) {
      let message = text;
      try {
        const parsed = JSON.parse(text) as { error?: { code?: string; message?: string } };
        message = `${parsed.error?.code}: ${parsed.error?.message}`;
      } catch {
        // keep the raw body
      }
      throw new CliError(`HTTP ${response.status} ${message}`);
    }
    if ((response.headers.get("content-type") ?? "").startsWith("text/plain")) return text;
    return text ? JSON.parse(text) : null;
  };
  return {
    get: (path, accept) => request("GET", path, undefined, accept),
    post: (path, body) => request("POST", path, body),
  };
}

const need = (value: string | undefined, name: string): string => {
  if (!value) throw new CliError(`missing ${name}`);
  return encodeURIComponent(value);
};

async function run(client: Client, command: string, args: string[], v: Values): Promise<unknown> {
  switch (command) {
    case "projects":
      return client.get("/projects");
    case "project-create":
      return client.post("/projects", {
        organization_id: args[0],
        name: args[1],
        ...(v.repo ? { repository_url: v.repo } : {}),
        ...(v.branch ? { default_branch: v.branch } : {}),
      });
    case "overview":
      return client.get(`/projects/${need(args[0], "project_id")}/overview`);
    case "tasks":
      return client.get(`/projects/${need(args[0], "project_id")}/tasks`);
    case "task-create": {
      const criteria = (v.criteria ?? []).map((entry) => {
        const at = entry.indexOf(":");
        if (at < 1) throw new CliError(`--criteria must be "id:description", got ${entry}`);
        return { id: entry.slice(0, at), description: entry.slice(at + 1) };
      });
      return client.post(`/projects/${need(args[0], "project_id")}/tasks`, {
        title: v.title,
        requested_outcome: v.outcome,
        priority: v.priority ?? "medium",
        acceptance_criteria: criteria,
        owner_files: v.owner ?? [],
        execution_policy: {
          autonomy: "supervised",
          write_mode: "worktree",
          timeout_seconds: Number(v.timeout ?? 3600),
        },
      });
    }
    case "task":
      return client.get(`/tasks/${need(args[0], "task_id")}`);
    case "run": {
      const [id, version] = (v.template ?? "feature-delivery@1.0.0").split("@");
      return client.post(`/tasks/${need(args[0], "task_id")}/workflow-runs`, {
        template_id: id,
        template_version: version,
      });
    }
    case "status":
      return client.get(`/workflow-runs/${need(args[0], "run_id")}`);
    case "logs":
      return client.get(`/executions/${need(args[0], "execution_id")}/logs`);
    case "evidence":
      return client.get(`/tasks/${need(args[0], "task_id")}/evidence`);
    case "approvals": {
      const query = new URLSearchParams({
        state: v.state ?? "pending",
        ...(v.project ? { project_id: v.project } : {}),
      });
      return client.get(`/approvals?${query}`);
    }
    case "approve":
    case "reject":
      return client.post(
        `/approvals/${need(args[0], "approval_id")}/${command}`,
        v.reason ? { reason: v.reason } : {},
      );
    case "approve-plan":
      return client.post(
        `/tasks/${need(args[0], "task_id")}/approve-plan`,
        v.reason ? { reason: v.reason } : {},
      );
    case "cancel":
      return client.post(`/executions/${need(args[0], "execution_id")}/cancel`, {});
    case "admin":
      return client.get(`/admin/overview?organization_id=${need(args[0], "org_id")}`);
    default:
      throw new CliError(`unknown command ${command}\n${USAGE}`);
  }
}

type Row = Record<string, unknown>;
const table = (rows: Row[], columns: string[]): string => {
  if (rows.length === 0) return "(none)";
  const cells = rows.map((row) => columns.map((c) => String(row[c] ?? "")));
  const widths = columns.map((c, i) => Math.max(c.length, ...cells.map((r) => (r[i] as string).length)));
  const line = (values: string[]) =>
    values
      .map((value, i) => value.padEnd(widths[i] as number))
      .join("  ")
      .trimEnd();
  return [line(columns), ...cells.map(line)].join("\n");
};

/** Human-readable output for the common commands; anything else prints as JSON. */
function render(command: string, result: unknown): string {
  const r = result as Row & { items?: Row[]; executions?: Row[] };
  switch (command) {
    case "projects":
      return table(r.items ?? [], ["id", "name", "status", "default_branch"]);
    case "tasks":
      return table(r.items ?? [], ["id", "status", "priority", "title"]);
    case "approvals":
      return table(r.items ?? [], ["id", "task_id", "capability", "state", "expires_at"]);
    case "status":
      return [
        `run ${r.id}  ${r.status}  task ${r.task_id}`,
        table(r.executions ?? [], ["step_id", "status", "attempt", "provider_id", "termination_reason"]),
      ].join("\n");
    case "overview": {
      const o = r as Row & {
        tasks_by_status: Row;
        running_runs: Row[];
        recent_failures: Row[];
        external_sessions?: Row[];
      };
      return [
        `tasks: ${
          Object.entries(o.tasks_by_status)
            .map(([k, n]) => `${k}=${n}`)
            .join(" ") || "none"
        }`,
        `pending approvals: ${o.pending_approvals}`,
        "running runs:",
        table(o.running_runs, ["id", "task_id", "created_at"]),
        "recent failures:",
        table(o.recent_failures, ["id", "step_id", "status", "termination_reason"]),
        "external sessions:",
        table(o.external_sessions ?? [], ["provider_id", "control_mode", "active", "last_event_at"]),
      ].join("\n");
    }
    case "admin": {
      const a = r as Row & { workers: Row[]; queue: Row; failures_24h: Row[] };
      return [
        "workers:",
        table(a.workers, ["id", "last_seen", "stale", "leased"]),
        `queue: ${
          Object.entries(a.queue)
            .map(([k, n]) => `${k}=${n}`)
            .join(" ") || "empty"
        }`,
        `oldest ready run age: ${a.oldest_ready_run_age_seconds ?? "-"}s`,
        `approvals expiring in 24h: ${a.approvals_expiring_24h}`,
        "failures (24h):",
        table(a.failures_24h, ["id", "step_id", "status", "termination_reason"]),
      ].join("\n");
    }
    default:
      return JSON.stringify(result, null, 2);
  }
}
