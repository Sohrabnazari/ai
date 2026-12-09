import type { FastifyReply, FastifyRequest } from "fastify";
import type pg from "pg";
import { z } from "zod";
import { HubError, sha256, type Tx, withTx } from "../domain/store.js";

export const CORRELATION = /^[A-Za-z0-9_.:-]{1,128}$/;

export function parse<T>(schema: z.ZodType<T>, value: unknown): T {
  const result = schema.safeParse(value ?? {});
  if (!result.success) {
    throw new HubError(400, "invalid_request", z.prettifyError(result.error));
  }
  return result.data;
}

/**
 * Runs a write in one transaction with Idempotency-Key semantics: the same key and body replay the
 * stored response; the same key with a different body is rejected. Keys are scoped per actor and operation.
 */
export async function idempotent(
  pool: pg.Pool,
  request: FastifyRequest,
  reply: FastifyReply,
  operationId: string,
  work: (tx: Tx) => Promise<{ status: number; body: Record<string, unknown> }>,
): Promise<Record<string, unknown>> {
  const key = request.headers["idempotency-key"];
  if (typeof key !== "string" || key.length < 8 || key.length > 128) {
    throw new HubError(400, "idempotency_key_required", "Idempotency-Key header (8-128 chars) is required");
  }
  const requestSha = sha256({ params: request.params, body: request.body ?? null });
  const lookup = async () => {
    const { rows } = await pool.query<{
      request_sha256: string;
      status_code: number;
      response: Record<string, unknown>;
    }>(
      "SELECT request_sha256, status_code, response FROM idempotency_keys WHERE actor_id=$1 AND operation_id=$2 AND key=$3",
      [request.principal.id, operationId, key],
    );
    const row = rows[0];
    if (!row) {
      return null;
    }
    if (row.request_sha256 !== requestSha) {
      throw new HubError(422, "idempotency_key_reused", "Idempotency-Key was used with a different request");
    }
    reply.header("idempotent-replay", "true").code(row.status_code);
    return row.response;
  };
  const replay = await lookup();
  if (replay) {
    return replay;
  }
  try {
    const result = await withTx(pool, async (tx) => {
      const outcome = await work(tx);
      await tx.query(
        `INSERT INTO idempotency_keys (key, actor_id, operation_id, request_sha256, status_code, response)
         VALUES ($1,$2,$3,$4,$5,$6)`,
        [key, request.principal.id, operationId, requestSha, outcome.status, outcome.body],
      );
      return outcome;
    });
    reply.code(result.status);
    return result.body;
  } catch (error) {
    // A concurrent request with the same key won the race: return its stored result.
    if ((error as { code?: string }).code === "23505") {
      const raced = await lookup();
      if (raced) {
        return raced;
      }
    }
    throw error;
  }
}
