import { createHash } from "node:crypto";
import type pg from "pg";
import { type Migration, migrations } from "./migrations.js";

const LOCK_KEY = 0x41_49_48_42; // "AIHB": one migrator at a time across processes

function checksum(sql: string): string {
  return createHash("sha256").update(sql).digest("hex");
}

/**
 * Applies pending migrations in order, each in its own transaction, under an advisory lock.
 * Refuses to run if a previously applied migration was edited.
 */
/** Applies pending migrations in order. `list` exists for upgrade rehearsals in tests. */
export async function migrate(pool: pg.Pool, list: readonly Migration[] = migrations): Promise<number[]> {
  const client = await pool.connect();
  const applied: number[] = [];
  try {
    await client.query("SELECT pg_advisory_lock($1)", [LOCK_KEY]);
    await client.query(`CREATE TABLE IF NOT EXISTS schema_migrations (
      id integer PRIMARY KEY, name text NOT NULL, checksum text NOT NULL,
      applied_at timestamptz NOT NULL DEFAULT now())`);
    const { rows } = await client.query<{ id: number; checksum: string }>(
      "SELECT id, checksum FROM schema_migrations ORDER BY id",
    );
    const done = new Map(rows.map((row) => [row.id, row.checksum]));
    for (const migration of list) {
      const sum = checksum(migration.sql);
      const existing = done.get(migration.id);
      if (existing !== undefined) {
        if (existing !== sum) {
          throw new Error(`migration ${migration.id} (${migration.name}) changed after it was applied`);
        }
        continue;
      }
      await client.query("BEGIN");
      try {
        await client.query(migration.sql);
        await client.query("INSERT INTO schema_migrations (id, name, checksum) VALUES ($1, $2, $3)", [
          migration.id,
          migration.name,
          sum,
        ]);
        await client.query("COMMIT");
        applied.push(migration.id);
      } catch (error) {
        await client.query("ROLLBACK");
        throw error;
      }
    }
    return applied;
  } finally {
    await client.query("SELECT pg_advisory_unlock($1)", [LOCK_KEY]).catch(() => undefined);
    client.release();
  }
}
