import { createHash } from "node:crypto";
import type { PoolClient } from "pg";
import { DomainError } from "./errors.js";

export type MutationResult = { statusCode: number; body: unknown };

export async function runIdempotent(
  client: PoolClient,
  scope: string,
  key: string,
  payload: unknown,
  work: () => Promise<MutationResult>
): Promise<MutationResult> {
  const requestHash = createHash("sha256").update(JSON.stringify(payload)).digest("hex");
  await client.query(
    "INSERT INTO idempotency_keys(scope,key,request_hash) VALUES($1,$2,$3) ON CONFLICT(scope,key) DO NOTHING",
    [scope,key,requestHash]
  );
  const existing = await client.query(
    "SELECT request_hash,status_code,response_json FROM idempotency_keys WHERE scope=$1 AND key=$2 FOR UPDATE",
    [scope,key]
  );
  const row = existing.rows[0] as {request_hash:string;status_code:number|null;response_json:unknown}|undefined;
  if (!row) throw new Error("Idempotency row disappeared");
  if (row.request_hash !== requestHash) {
    throw new DomainError(409,"IDEMPOTENCY_KEY_REUSED","Idempotency key was already used with a different payload");
  }
  if (row.status_code !== null && row.response_json !== null) {
    return { statusCode: row.status_code, body: row.response_json };
  }
  const result = await work();
  await client.query(
    "UPDATE idempotency_keys SET status_code=$3,response_json=$4::jsonb WHERE scope=$1 AND key=$2",
    [scope,key,result.statusCode,JSON.stringify(result.body)]
  );
  return result;
}
