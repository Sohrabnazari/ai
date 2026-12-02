import { beforeAll, beforeEach, afterAll, describe, expect, it } from "vitest";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { Pool } from "pg";
import { buildApp } from "../src/app.js";

const databaseUrl = process.env.DATABASE_URL;
if (!databaseUrl) throw new Error("DATABASE_URL is required for integration tests");
const db = new Pool({connectionString:databaseUrl});
const app = buildApp({dbPool:db});
const keyboard = "11111111-1111-4111-8111-111111111111";
const mouse = "22222222-2222-4222-8222-222222222222";
const inactive = "33333333-3333-4333-8333-333333333333";
const customer = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa";
const orderBody = {customerId:customer,lines:[{productId:keyboard,quantity:1},{productId:mouse,quantity:2}]};
let sequence = 0;
const key = (prefix:string) => `${prefix}-key-${++sequence}`;

async function reset() {
  await db.query("TRUNCATE payment_attempts,order_lines,orders,idempotency_keys,inventory,products RESTART IDENTITY CASCADE");
  const fixture = JSON.parse(await readFile(resolve("fixtures/products.json"),"utf8")) as {products:Array<{id:string;sku:string;name:string;currency:string;unitPriceMinor:number;active:boolean;onHand:number}>};
  for (const p of fixture.products) {
    await db.query("INSERT INTO products(id,sku,name,currency,unit_price_minor,active) VALUES($1,$2,$3,$4,$5,$6)",[p.id,p.sku,p.name,p.currency,p.unitPriceMinor,p.active]);
    await db.query("INSERT INTO inventory(product_id,on_hand,reserved) VALUES($1,$2,0)",[p.id,p.onHand]);
  }
}
async function createOrder(body:unknown = orderBody, idem = key("create")) {
  return app.inject({method:"POST",url:"/orders",headers:{"idempotency-key":idem},payload:body});
}
async function inventory(productId:string) {
  const r=await db.query("SELECT on_hand,reserved FROM inventory WHERE product_id=$1",[productId]);
  return r.rows[0] as {on_hand:number;reserved:number};
}
async function paidOrder() {
  const created=await createOrder();
  const id=created.json().id as string;
  await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":key("auth")}});
  await app.inject({method:"POST",url:`/orders/${id}/capture-payment`,headers:{"idempotency-key":key("capture")}});
  return id;
}

beforeAll(async () => {
  const sql=await readFile(resolve("db/migrations/001_initial.sql"),"utf8");
  await db.query(sql);
});
beforeEach(reset);
afterAll(async () => { await app.close(); await db.end(); });

describe("Phase 2 — traditional monolith shared scenarios", () => {
  it("ORD-001 creates an order and reserves inventory atomically", async () => {
    const response=await createOrder();
    expect(response.statusCode).toBe(201);
    expect(response.json().status).toBe("PENDING_PAYMENT");
    expect(response.json().totalMinor).toBe(15997);
    expect((await inventory(keyboard)).reserved).toBe(1);
    expect((await inventory(mouse)).reserved).toBe(2);
  });
  it("ORD-002 rejects an empty order without side effects", async () => {
    const response=await createOrder({customerId:customer,lines:[]});
    expect(response.statusCode).toBe(400);
    expect((await db.query("SELECT COUNT(*)::int n FROM orders")).rows[0].n).toBe(0);
  });
  it("ORD-003 rejects zero and negative quantities", async () => {
    const response=await createOrder({customerId:customer,lines:[{productId:keyboard,quantity:0}]});
    expect(response.statusCode).toBe(400);
    expect((await inventory(keyboard)).reserved).toBe(0);
  });
  it("ORD-004 rejects inactive products", async () => {
    const response=await createOrder({customerId:customer,lines:[{productId:inactive,quantity:1}]});
    expect(response.statusCode).toBe(409);
    expect(response.json().error.code).toBe("PRODUCT_INACTIVE");
  });
  it("ORD-005 rolls back all reservations when any line is short", async () => {
    await db.query("UPDATE inventory SET on_hand=1 WHERE product_id=$1",[mouse]);
    const response=await createOrder();
    expect(response.statusCode).toBe(409);
    expect((await db.query("SELECT COUNT(*)::int n FROM orders")).rows[0].n).toBe(0);
    expect((await inventory(keyboard)).reserved).toBe(0);
    expect((await inventory(mouse)).reserved).toBe(0);
  });
  it("ORD-006 keeps immutable price and name snapshots", async () => {
    const created=await createOrder();
    await db.query("UPDATE products SET unit_price_minor=1,name='Changed' WHERE id=$1",[keyboard]);
    const fetched=await app.inject({method:"GET",url:`/orders/${created.json().id}`});
    expect(fetched.json().lines[0].unitPriceMinor).toBe(8999);
    expect(fetched.json().lines[0].name).toBe("Mechanical Keyboard");
    expect(fetched.json().totalMinor).toBe(15997);
  });
  it("ORD-007 returns the original result for same-key same-payload retry", async () => {
    const idem=key("same");
    const first=await createOrder(orderBody,idem);
    const second=await createOrder(orderBody,idem);
    expect(first.json().id).toBe(second.json().id);
    expect((await db.query("SELECT COUNT(*)::int n FROM orders")).rows[0].n).toBe(1);
  });
  it("ORD-008 rejects same key with a different payload", async () => {
    const idem=key("conflict");
    await createOrder(orderBody,idem);
    const second=await createOrder({customerId:customer,lines:[{productId:keyboard,quantity:2}]},idem);
    expect(second.statusCode).toBe(409);
    expect(second.json().error.code).toBe("IDEMPOTENCY_KEY_REUSED");
  });
  it("PAY-001 completes authorization and capture", async () => {
    const created=await createOrder(); const id=created.json().id as string;
    const auth=await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":key("auth")}});
    const capture=await app.inject({method:"POST",url:`/orders/${id}/capture-payment`,headers:{"idempotency-key":key("capture")}});
    expect(auth.json().status).toBe("PAYMENT_AUTHORIZED");
    expect(capture.json().status).toBe("PAID");
    expect((await inventory(keyboard)).reserved).toBe(1);
  });
  it("PAY-002 releases inventory exactly once after authorization decline", async () => {
    const created=await createOrder(); const id=created.json().id as string;
    const declineKey=key("decline");
    const response=await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":declineKey,"x-payment-outcome":"decline"}});
    expect(response.statusCode).toBe(422);
    expect((await app.inject({method:"GET",url:`/orders/${id}`})).json().status).toBe("PAYMENT_FAILED");
    const replay=await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":declineKey,"x-payment-outcome":"decline"}});
    expect(replay.statusCode).toBe(422);
    expect((await inventory(keyboard)).reserved).toBe(0);
  });
  it("PAY-003 keeps authorization and reservation on capture failure, then permits retry", async () => {
    const created=await createOrder(); const id=created.json().id as string;
    await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":key("auth")}});
    const failed=await app.inject({method:"POST",url:`/orders/${id}/capture-payment`,headers:{"idempotency-key":key("capture-fail"),"x-payment-outcome":"capture_failure"}});
    expect(failed.statusCode).toBe(503);
    expect((await app.inject({method:"GET",url:`/orders/${id}`})).json().status).toBe("PAYMENT_AUTHORIZED");
    expect((await inventory(keyboard)).reserved).toBe(1);
    const retry=await app.inject({method:"POST",url:`/orders/${id}/capture-payment`,headers:{"idempotency-key":key("capture-retry")}});
    expect(retry.json().status).toBe("PAID");
  });
  it("ORD-009 cancels a pending order and releases stock", async () => {
    const created=await createOrder(); const id=created.json().id as string;
    const cancelled=await app.inject({method:"POST",url:`/orders/${id}/cancel`,headers:{"idempotency-key":key("cancel")}});
    expect(cancelled.json().status).toBe("CANCELLED");
    expect((await inventory(keyboard)).reserved).toBe(0);
  });
  it("ORD-010 voids authorization and releases stock on authorized cancellation", async () => {
    const created=await createOrder(); const id=created.json().id as string;
    await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":key("auth")}});
    await app.inject({method:"POST",url:`/orders/${id}/cancel`,headers:{"idempotency-key":key("cancel")}});
    expect((await inventory(keyboard)).reserved).toBe(0);
    const duplicate=await app.inject({method:"POST",url:`/orders/${id}/cancel`,headers:{"idempotency-key":key("cancel-again")}});
    expect(duplicate.statusCode).toBe(409);
    expect((await inventory(keyboard)).reserved).toBe(0);
    expect((await db.query("SELECT COUNT(*)::int n FROM payment_attempts WHERE order_id=$1 AND operation='VOID'",[id])).rows[0].n).toBe(1);
  });
  it("ORD-011 rejects authorization and capture after cancellation", async () => {
    const created=await createOrder(); const id=created.json().id as string;
    await app.inject({method:"POST",url:`/orders/${id}/cancel`,headers:{"idempotency-key":key("cancel")}});
    const auth=await app.inject({method:"POST",url:`/orders/${id}/authorize-payment`,headers:{"idempotency-key":key("auth")}});
    const capture=await app.inject({method:"POST",url:`/orders/${id}/capture-payment`,headers:{"idempotency-key":key("capture")}});
    expect(auth.statusCode).toBe(409);
    expect(capture.statusCode).toBe(409);
  });
  it("ORD-012 rejects cancellation after payment", async () => {
    const id=await paidOrder();
    const response=await app.inject({method:"POST",url:`/orders/${id}/cancel`,headers:{"idempotency-key":key("cancel")}});
    expect(response.statusCode).toBe(409);
  });
  it("RPT-001 aggregates paid orders only", async () => {
    await paidOrder();
    await createOrder();
    const report=await app.inject({method:"GET",url:"/reports/sales?from=2020-01-01T00%3A00%3A00.000Z&to=2035-01-01T00%3A00%3A00.000Z"});
    expect(report.statusCode).toBe(200);
    expect(report.json().currencies[0].paidOrderCount).toBe(1);
    expect(report.json().currencies[0].totalMinor).toBe(15997);
  });
  it("GET /products excludes inactive products and GET /health checks the database", async () => {
    const products=await app.inject({method:"GET",url:"/products"});
    expect(products.json().every((p:{id:string})=>p.id!==inactive)).toBe(true);
    expect((await app.inject({method:"GET",url:"/health"})).statusCode).toBe(200);
  });
});
