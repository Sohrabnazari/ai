import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { Pool } from "pg";

const connectionString = process.env.DATABASE_URL;
if (!connectionString) throw new Error("DATABASE_URL is required");
const pool = new Pool({ connectionString });

try {
  const sql = await readFile(resolve("db/migrations/001_initial.sql"), "utf8");
  await pool.query(sql);
  process.stdout.write("Database migration completed.\n");
} finally {
  await pool.end();
}
