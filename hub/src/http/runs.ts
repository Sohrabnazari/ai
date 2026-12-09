import type { FastifyInstance, FastifyRequest } from "fastify";
import type pg from "pg";
import { z } from "zod";
import { onRunStarted, onStepCompleted } from "../domain/orchestrator.js";
import {
  appendEvents,
  cancelExecution,
  claim,
  complete,
  createRun,
  type ExecutionRow,
  getRun,
  heartbeat,
  LEASE_SECONDS,
  reapExpiredLeases,
  recordUsage,
  resumeExecution,
  serializeExecution,
  verifyExecution,
} from "../domain/runs.js";
import { HubError, requireProjectPermission, withTx } from "../domain/store.js";
import { idempotent, parse } from "./util.js";

const createRunBody = z.strictObject({
  template_id: z.string().regex(/^[a-z][a-z0-9-]{1,63}$/),
  template_version: z.string().regex(/^\d+\.\d+\.\d+$/),
});

const leaseSeconds = z
  .number()
  .int()
  .min(LEASE_SECONDS.min)
  .max(LEASE_SECONDS.max)
  .default(LEASE_SECONDS.default);

const claimBody = z.strictObject({
  worker_id: z.string().regex(/^wkr_[a-z0-9][a-z0-9-]{2,63}$/),
  providers: z
    .array(
      z.strictObject({
        provider_id: z.string().regex(/^[a-z][a-z0-9-]{1,63}$/),
        healthy: z.boolean(),
        authenticated: z.boolean(),
        models: z.array(z.string().regex(/^[A-Za-z0-9._:@/-]{1,128}$/)).max(32),
        adapter_version: z.string().min(1).max(64),
        cli_version: z.string().max(128).nullable(),
      }),
    )
    .max(16)
    .default([]),
  lease_seconds: leaseSeconds,
});

const eventsBody = z.strictObject({
  events: z
    .array(
      z.strictObject({
        sequence: z.number().int().min(1),
        event_type: z.string().regex(/^[a-z][a-z0-9_.]{0,63}$/),
        payload: z.record(z.string(), z.unknown()),
        occurred_at: z.iso.datetime({ offset: true }),
      }),
    )
    .min(1)
    .max(500),
});

const usageBody = z.strictObject({
  adapter_version: z.string().min(1).max(64),
  cli_version: z.string().max(128).nullable().default(null),
  session_id: z.string().max(200).nullable().default(null),
  input_tokens: z.number().int().min(0).nullable().default(null),
  output_tokens: z.number().int().min(0).nullable().default(null),
  api_cost_usd: z.number().min(0).nullable().default(null),
  provider_reported_cost_usd: z.number().min(0).nullable().default(null),
});

const completeBody = z.strictObject({
  outcome: z.enum(["succeeded", "failed", "cancelled"]),
  outputs: z.record(z.string(), z.unknown()).optional(),
  reason: z.string().max(2000).optional(),
});

function leaseToken(request: FastifyRequest): string {
  const value = request.headers["lease-token"];
  if (typeof value !== "string" || value.length < 16 || value.length > 128) {
    throw new HubError(400, "lease_token_required", "Lease-Token header is required");
  }
  return value;
}

/** Worker endpoints are for service principals only; users and agents use the dispatch API. */
function requireService(request: FastifyRequest): void {
  if (request.principal.type !== "service") {
    throw new HubError(403, "forbidden", "worker endpoints require a service principal");
  }
}

async function visibleExecution(pool: pg.Pool, request: FastifyRequest, executionId: string) {
  const { rows } = await pool.query<ExecutionRow>("SELECT * FROM executions WHERE id = $1", [executionId]);
  const row = rows[0];
  if (!row) throw new HubError(404, "not_found", "execution not found");
  await requireProjectPermission(pool, request.principal, row.project_id, "project.read");
  return row;
}

export function registerRunRoutes(api: FastifyInstance, pool: pg.Pool): void {
  api.post<{ Params: { taskId: string } }>("/tasks/:taskId/workflow-runs", async (request, reply) => {
    const body = parse(createRunBody, request.body);
    return idempotent(pool, request, reply, "create_workflow_run", async (tx) => {
      const run = await createRun(
        tx,
        request.principal,
        request.params.taskId,
        body.template_id,
        body.template_version,
        request.correlationId,
      );
      await onRunStarted(
        tx,
        request.principal,
        request.params.taskId,
        run.id as string,
        request.correlationId,
      );
      return { status: 201, body: await getRun(tx, run.id as string) };
    });
  });

  api.get<{ Params: { workflowRunId: string } }>("/workflow-runs/:workflowRunId", async (request) => {
    const { rows } = await pool.query<{ project_id: string }>(
      "SELECT project_id FROM workflow_runs WHERE id = $1",
      [request.params.workflowRunId],
    );
    const run = rows[0];
    if (!run) throw new HubError(404, "not_found", "workflow run not found");
    await requireProjectPermission(pool, request.principal, run.project_id, "project.read");
    return getRun(pool, request.params.workflowRunId);
  });

  api.get<{ Params: { executionId: string } }>("/executions/:executionId", async (request) => {
    const execution = await visibleExecution(pool, request, request.params.executionId);
    const [routing, usage] = await Promise.all([
      pool.query("SELECT * FROM routing_decisions WHERE execution_id = $1 ORDER BY attempt", [execution.id]),
      pool.query("SELECT * FROM usage_records WHERE execution_id = $1 ORDER BY id", [execution.id]),
    ]);
    return { ...serializeExecution(execution), routing: routing.rows, usage: usage.rows };
  });

  /**
   * JSON by default, paged by `after`. With Accept: text/event-stream it sends the stored events as
   * SSE (id = sequence, honouring Last-Event-ID) and closes; clients reconnect to tail. A held-open
   * live stream needs LISTEN/NOTIFY fan-out, which lands with the worker manager (H2).
   */
  api.get<{ Params: { executionId: string }; Querystring: { after?: string } }>(
    "/executions/:executionId/events",
    async (request, reply) => {
      await visibleExecution(pool, request, request.params.executionId);
      const lastEventId = request.headers["last-event-id"];
      const after = Number(typeof lastEventId === "string" ? lastEventId : (request.query.after ?? 0));
      if (!Number.isInteger(after) || after < 0) {
        throw new HubError(400, "invalid_request", "after must be a non-negative integer");
      }
      const { rows } = await pool.query<{
        sequence: number;
        attempt: number;
        event_type: string;
        payload: unknown;
        occurred_at: Date;
      }>(
        `SELECT sequence, attempt, event_type, payload, occurred_at FROM execution_events
          WHERE execution_id = $1 AND sequence > $2 ORDER BY sequence LIMIT 500`,
        [request.params.executionId, after],
      );
      const items = rows.map((row) => ({ ...row, occurred_at: row.occurred_at.toISOString() }));
      if ((request.headers.accept ?? "").includes("text/event-stream")) {
        const frames = items.map(
          (item) => `id: ${item.sequence}\nevent: ${item.event_type}\ndata: ${JSON.stringify(item)}\n\n`,
        );
        return reply
          .header("content-type", "text/event-stream; charset=utf-8")
          .header("cache-control", "no-store")
          .send(`retry: 2000\n\n${frames.join("")}`);
      }
      return { items, next_after: items.at(-1)?.sequence ?? after };
    },
  );

  api.post<{ Params: { executionId: string } }>("/executions/:executionId/cancel", async (request, reply) => {
    parse(z.strictObject({}), request.body);
    return idempotent(pool, request, reply, "cancel_execution", async (tx) => ({
      status: 200,
      body: await cancelExecution(tx, request.principal, request.params.executionId, request.correlationId),
    }));
  });

  api.post<{ Params: { executionId: string } }>("/executions/:executionId/resume", async (request, reply) => {
    parse(z.strictObject({}), request.body);
    return idempotent(pool, request, reply, "post_executions_by_executionid_resume", async (tx) => ({
      status: 200,
      body: await resumeExecution(tx, request.principal, request.params.executionId, request.correlationId),
    }));
  });

  api.post<{ Params: { executionId: string } }>("/executions/:executionId/verify", async (request, reply) => {
    const body = parse(
      z.strictObject({ verification_id: z.string().regex(/^[a-z][a-z0-9_-]{0,63}$/) }),
      request.body,
    );
    return idempotent(pool, request, reply, "post_executions_by_executionid_verify", async (tx) => ({
      status: 202,
      body: await verifyExecution(
        tx,
        request.principal,
        request.params.executionId,
        body.verification_id,
        request.correlationId,
      ),
    }));
  });

  // ------------------------------------------------------------------ workers
  // Proposed catalog additions: the kit catalog does not yet describe the worker-facing lease API.

  api.post("/worker/claims", async (request, reply) => {
    requireService(request);
    const body = parse(claimBody, request.body);
    const claimed = await withTx(pool, async (tx) => {
      await reapExpiredLeases(tx);
      return claim(tx, request.principal, body.worker_id, body.providers, body.lease_seconds);
    });
    if (!claimed) return reply.code(204).send();
    return reply.code(201).send(claimed);
  });

  api.post<{ Params: { executionId: string } }>(
    "/worker/executions/:executionId/heartbeat",
    async (request) => {
      requireService(request);
      const body = parse(z.strictObject({ lease_seconds: leaseSeconds }), request.body);
      return withTx(pool, (tx) =>
        heartbeat(tx, request.params.executionId, leaseToken(request), body.lease_seconds),
      );
    },
  );

  api.post<{ Params: { executionId: string } }>("/worker/executions/:executionId/events", async (request) => {
    requireService(request);
    const body = parse(eventsBody, request.body);
    return withTx(pool, (tx) =>
      appendEvents(tx, request.params.executionId, leaseToken(request), body.events),
    );
  });

  api.post<{ Params: { executionId: string } }>("/worker/executions/:executionId/usage", async (request) => {
    requireService(request);
    const body = parse(usageBody, request.body);
    return withTx(pool, (tx) => recordUsage(tx, request.params.executionId, leaseToken(request), body));
  });

  api.post<{ Params: { executionId: string } }>(
    "/worker/executions/:executionId/complete",
    async (request) => {
      requireService(request);
      const body = parse(completeBody, request.body);
      return withTx(pool, async (tx) => {
        const result = await complete(
          tx,
          request.params.executionId,
          leaseToken(request),
          body.outcome,
          body.outputs,
          body.reason,
        );
        const { rows } = await tx.query<ExecutionRow>("SELECT * FROM executions WHERE id = $1", [
          request.params.executionId,
        ]);
        await onStepCompleted(
          tx,
          request.principal,
          rows[0] as ExecutionRow,
          body.outputs,
          request.correlationId,
        );
        return result;
      });
    },
  );
}
