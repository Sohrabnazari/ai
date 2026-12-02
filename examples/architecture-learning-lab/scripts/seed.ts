import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { Pool } from "pg";

const connectionString = process.env.DATABASE_URL;
if (!connectionString) throw new Error("DATABASE_URL is required");
const pool = new Pool({ connectionString });
const fixture = JSON.parse(await readFile(resolve("fixtures/products.json"), "utf8")) as {
  products: Array<{id:string;sku:string;name:string;currency:string;unitPriceMinor:number;active:boolean;onHand:number}>;
};

try {
  await pool.query("BEGIN");
  await pool.query("TRUNCATE payment_attempts, order_lines, orders, idempotency_keys, inventory, products RESTART IDENTITY CASCADE");
  for (const p of fixture.products) {
    await pool.query(
      "INSERT INTO products (id, sku, name, currency, unit_price_minor, active) VALUES ($1,$2,$3,$4,$5,$6)",
      [p.id,p.sku,p.name,p.currency,p.unitPriceMinor,p.active]
    );
    await pool.query("INSERT INTO inventory (product_id, on_hand, reserved) VALUES ($1,$2,0)", [p.id,p.onHand]);
  }
  await pool.query("COMMIT");
  process.stdout.write(`Seeded ${fixture.products.length} products.\n`);
} catch (error) {
  await pool.query("ROLLBACK");
  throw error;
} finally {
  await pool.end();
}
