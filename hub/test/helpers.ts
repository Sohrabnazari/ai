import { randomBytes } from "node:crypto";
import pg from "pg";
import type { Principal } from "../src/auth/authenticator.js";
import { StaticTokenAuthenticator } from "../src/auth/authenticator.js";
import { migrate } from "../src/db/migrate.js";
import { bootstrapOrganization } from "../src/domain/store.js";
import { buildApp } from "../src/http/app.js";

const ADMIN_URL = process.env.TEST_DATABASE_URL ?? "postgres://postgres@localhost:5432/postgres";

export const tokens = {
  owner: `owner-${"o".repeat(24)}`,
  member: `member-${"m".repeat(24)}`,
  viewer: `viewer-${"v".repeat(24)}`,
  outsider: `outsider-${"x".repeat(24)}`,
  agent: `agent-${"a".repeat(24)}`,
  worker: `worker-${"w".repeat(24)}`,
};
const principals: Record<string, Principal> = {
  [tokens.owner]: { id: "usr_owner", type: "user" },
  [tokens.member]: { id: "usr_member", type: "user" },
  [tokens.viewer]: { id: "usr_viewer", type: "user" },
  [tokens.outsider]: { id: "usr_outsider", type: "user" },
  [tokens.agent]: { id: "agt_worker", type: "agent" },
  [tokens.worker]: { id: "svc_worker", type: "service" },
};

export interface TestDb {
  url: string;
  pool: pg.Pool;
  drop(): Promise<void>;
}

/** A fresh, migrated database per test file. */
export async function createTestDb(): Promise<TestDb> {
  const name = `hub_test_${randomBytes(6).toString("hex")}`;
  const admin = new pg.Client({ connectionString: ADMIN_URL });
  await admin.connect();
  await admin.query(`CREATE DATABASE ${name}`);
  await admin.end();
  const url = new URL(ADMIN_URL);
  url.pathname = `/${name}`;
  const pool = new pg.Pool({ connectionString: url.toString(), max: 10 });
  // DROP ... WITH (FORCE) at teardown terminates any connection still open (57P01); that is expected
  // there, and an unhandled pool error would otherwise fail the whole suite after its tests passed.
  pool.on("error", (error: Error & { code?: string }) => {
    if (error.code !== "57P01") throw error;
  });
  await migrate(pool);
  await bootstrapOrganization(
    pool,
    { id: "org_acme", name: "Acme" },
    { id: "usr_owner", displayName: "Owner" },
  );
  await pool.query(
    `INSERT INTO users (id, kind, display_name) VALUES
       ('usr_member','user','Member'), ('usr_viewer','user','Viewer'), ('usr_outsider','user','Outsider'),
       ('agt_worker','agent','Worker'), ('svc_worker','service','Worker service');
     INSERT INTO organization_memberships (organization_id, user_id, role) VALUES
       ('org_acme','usr_member','member'), ('org_acme','usr_viewer','viewer'), ('org_acme','agt_worker','member'),
       ('org_acme','svc_worker','maintainer');`,
  );
  return {
    url: url.toString(),
    pool,
    async drop() {
      await pool.end();
      const cleanup = new pg.Client({ connectionString: ADMIN_URL });
      await cleanup.connect();
      await cleanup.query(`DROP DATABASE IF EXISTS ${name} WITH (FORCE)`);
      await cleanup.end();
    },
  };
}

export const integrationKey = Buffer.alloc(32, 7);

export function appFor(pool: pg.Pool) {
  return buildApp({ pool, authenticator: new StaticTokenAuthenticator(principals, "test"), integrationKey });
}

export function auth(token: string, key?: string): Record<string, string> {
  return { authorization: `Bearer ${token}`, ...(key ? { "idempotency-key": key } : {}) };
}

export interface Res {
  statusCode: number;
  headers: Record<string, string>;
  // biome-ignore lint/suspicious/noExplicitAny: test responses are asserted field by field
  json(): any;
}
export interface Req {
  method?: string;
  url: string;
  headers?: Record<string, string>;
  payload?: unknown;
}

/**
 * Real HTTP against a listening server. Fastify's inject() pulls in an ESM-only dependency that
 * Jest's CommonJS runtime cannot load on Node 22, and a socket round trip is closer to production anyway.
 */
export async function listen(app: ReturnType<typeof appFor>) {
  const address = await app.listen({ host: "127.0.0.1", port: 0 });
  return async (request: Req | string): Promise<Res> => {
    const req = typeof request === "string" ? { url: request } : request;
    const headers: Record<string, string> = { ...(req.headers ?? {}) };
    if (req.payload !== undefined) {
      headers["content-type"] = "application/json";
    }
    const response = await fetch(`${address}${req.url}`, {
      method: req.method ?? "GET",
      headers,
      ...(req.payload !== undefined ? { body: JSON.stringify(req.payload) } : {}),
    });
    const text = await response.text();
    return {
      statusCode: response.status,
      headers: Object.fromEntries(response.headers.entries()),
      json: () => JSON.parse(text),
    };
  };
}
