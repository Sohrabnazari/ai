import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type pg from "pg";
import { createTestDb, type TestDb } from "./helpers.js";

let source: TestDb;
let target: TestDb;
const dir = mkdtempSync(join(tmpdir(), "hub-backup-"));

beforeAll(async () => {
  source = await createTestDb();
  target = await createTestDb();
  // The target must start empty: drop everything the helper created.
  await target.pool.query("DROP SCHEMA public CASCADE; CREATE SCHEMA public;");
});
afterAll(async () => {
  await source.drop();
  await target.drop();
  rmSync(dir, { recursive: true, force: true });
});

const run = (script: string, url: string, arg: string) =>
  execFileSync(join("scripts", script), [arg], {
    env: {
      PATH: process.env.PATH ?? "",
      DATABASE_URL: url,
      ...(process.env.PG_BIN ? { PG_BIN: process.env.PG_BIN } : {}),
    },
  })
    .toString()
    .trim();

it("round-trips the database through backup and restore, audit trigger included", async () => {
  const archive = run("backup.sh", source.url, dir);
  expect(run("restore.sh", target.url, archive)).toMatch(/restored/);
  const count = async (pool: pg.Pool, table: string) =>
    (await pool.query(`SELECT count(*)::int AS n FROM ${table}`)).rows[0].n;
  for (const table of ["organizations", "organization_memberships", "audit_events", "schema_migrations"]) {
    expect(await count(target.pool, table)).toBe(await count(source.pool, table));
  }
  await expect(target.pool.query("DELETE FROM audit_events")).rejects.toThrow(/append-only/);
  expect(() => run("restore.sh", target.url, archive)).toThrow();
});

it("refuses to run with client tools of a different major version", () => {
  const fakeBin = mkdtempSync(join(tmpdir(), "hub-fake-pg-"));
  writeFileSync(join(fakeBin, "pg_dump"), "#!/bin/sh\necho 'pg_dump (PostgreSQL) 99.0'\n", { mode: 0o755 });
  writeFileSync(join(fakeBin, "psql"), "#!/bin/sh\necho 160000\n", { mode: 0o755 });
  expect(() =>
    execFileSync(join("scripts", "backup.sh"), [dir], {
      env: { PATH: process.env.PATH ?? "", DATABASE_URL: source.url, PG_BIN: fakeBin },
      stdio: "pipe",
    }),
  ).toThrow(/does not match/);
  rmSync(fakeBin, { recursive: true, force: true });
});
