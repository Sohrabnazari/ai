import Fastify, { type FastifyInstance } from "fastify";
import { randomUUID } from "node:crypto";
import { z } from "zod";
import type { Pool, PoolClient } from "pg";
import { pool as defaultPool, inTransaction } from "./db.js";
import { runIdempotent } from "./idempotency.js";
import { DomainError } from "./errors.js";

const uuid = z.string().uuid();
const createOrderSchema = z.object({
  customerId: uuid,
  lines: z.array(z.object({ productId: uuid, quantity: z.number().int().positive() }).strict()).min(1)
}).strict();

type OrderRow = { id:string; customer_id:string; status:string; currency:string; total_minor:string; reservation_released_at:Date|null; created_at:Date };
type LineRow = { product_id:string; sku_snapshot:string; name_snapshot:string; unit_price_minor:string; quantity:number; line_total_minor:string };

function orderDto(order: OrderRow, lines: LineRow[]) {
  return {
    id: order.id,
    customerId: order.customer_id,
    status: order.status,
    currency: order.currency.trim(),
    totalMinor: Number(order.total_minor),
    createdAt: order.created_at,
    lines: lines.map(line => ({
      productId: line.product_id,
      sku: line.sku_snapshot,
      name: line.name_snapshot,
      unitPriceMinor: Number(line.unit_price_minor),
      quantity: line.quantity,
      lineTotalMinor: Number(line.line_total_minor)
    }))
  };
}

async function loadOrder(client: Pool | PoolClient, orderId: string) {
  const orderResult = await client.query("SELECT * FROM orders WHERE id=$1", [orderId]);
  const order = orderResult.rows[0] as OrderRow | undefined;
  if (!order) return null;
  const lineResult = await client.query("SELECT * FROM order_lines WHERE order_id=$1 ORDER BY id", [orderId]);
  return orderDto(order, lineResult.rows as LineRow[]);
}

function requiredKey(value: string | undefined): string {
  if (!value || value.length < 8 || value.length > 128) {
    throw new DomainError(400,"VALIDATION_ERROR","Idempotency-Key header must contain 8–128 characters");
  }
  return value;
}

function paymentOutcome(value: string | undefined, allowed: string[]): string {
  const outcome = value ?? "success";
  if (!allowed.includes(outcome)) throw new DomainError(400,"VALIDATION_ERROR","Unsupported fake payment outcome");
  return outcome;
}

export function buildApp(options: { dbPool?: Pool } = {}): FastifyInstance {
  const dbPool = options.dbPool ?? defaultPool;
  const app = Fastify({ logger: false });

  app.setErrorHandler((error, _request, reply) => {
    if (error instanceof DomainError) {
      void reply.code(error.statusCode).send({ error: { code: error.code, message: error.message } });
      return;
    }
    if (error instanceof z.ZodError) {
      void reply.code(400).send({ error: { code: "VALIDATION_ERROR", message: "Request validation failed", details: error.issues } });
      return;
    }
    app.log.error(error);
    void reply.code(500).send({ error: { code: "INTERNAL_ERROR", message: "Unexpected server error" } });
  });

  app.get("/health", async (_request, reply) => {
    await dbPool.query("SELECT 1");
    return reply.code(200).send({ status: "ok" });
  });

  app.get("/products", async () => {
    const result = await dbPool.query(
      "SELECT p.id,p.sku,p.name,p.currency,p.unit_price_minor,i.on_hand,i.reserved,(i.on_hand-i.reserved) AS available FROM products p JOIN inventory i ON i.product_id=p.id WHERE p.active=true ORDER BY p.sku"
    );
    return result.rows.map((p: Record<string,unknown>) => ({
      id:p.id, sku:p.sku, name:p.name, currency:String(p.currency).trim(),
      unitPriceMinor:Number(p.unit_price_minor), onHand:p.on_hand,
      reserved:p.reserved, available:p.available
    }));
  });

  app.post("/orders", async (request, reply) => {
    const input = createOrderSchema.parse(request.body);
    const key = requiredKey(request.headers["idempotency-key"] as string | undefined);
    const result = await inTransaction(async client => runIdempotent(
      client, `create-order:${input.customerId}`, key, input, async () => {
        const ids = [...new Set(input.lines.map(line => line.productId))].sort();
        const productRows = await client.query(
          "SELECT p.id,p.sku,p.name,p.currency,p.unit_price_minor,p.active,i.on_hand,i.reserved FROM products p JOIN inventory i ON i.product_id=p.id WHERE p.id = ANY($1::uuid[]) ORDER BY p.id FOR UPDATE OF i,p",
          [ids]
        );
        const products = new Map<string, Record<string,unknown>>(
          productRows.rows.map((p: Record<string,unknown>) => [String(p.id),p] as const)
        );
        const quantities = new Map<string,number>();
        for (const line of input.lines) quantities.set(line.productId,(quantities.get(line.productId) ?? 0)+line.quantity);
        for (const [productId,quantity] of quantities) {
          const product = products.get(productId);
          if (!product) throw new DomainError(404,"PRODUCT_NOT_FOUND","One or more products do not exist");
          if (product.active !== true) throw new DomainError(409,"PRODUCT_INACTIVE","Inactive products cannot be ordered");
          const available = Number(product.on_hand)-Number(product.reserved);
          if (available < quantity) throw new DomainError(409,"INSUFFICIENT_STOCK","Insufficient inventory for one or more order lines");
        }
        const currencies = new Set([...products.values()].map(p => String(p.currency).trim()));
        if (currencies.size !== 1) throw new DomainError(400,"VALIDATION_ERROR","An order must contain products in one currency");
        const currency = [...currencies][0]!;
        const orderId = randomUUID();
        const totalMinor = input.lines.reduce((sum,line) => {
          const product = products.get(line.productId)!;
          return sum + Number(product.unit_price_minor)*line.quantity;
        },0);
        if (!Number.isSafeInteger(totalMinor)) throw new DomainError(400,"VALIDATION_ERROR","Order total exceeds the supported integer range");
        await client.query(
          "INSERT INTO orders(id,customer_id,status,currency,total_minor) VALUES($1,$2,'PENDING_PAYMENT',$3,$4)",
          [orderId,input.customerId,currency,totalMinor]
        );
        for (const line of input.lines) {
          const product = products.get(line.productId)!;
          const lineTotal = Number(product.unit_price_minor)*line.quantity;
          if (!Number.isSafeInteger(lineTotal)) throw new DomainError(400,"VALIDATION_ERROR","Order line total exceeds the supported integer range");
          await client.query(
            "INSERT INTO order_lines(order_id,product_id,sku_snapshot,name_snapshot,unit_price_minor,quantity,line_total_minor) VALUES($1,$2,$3,$4,$5,$6,$7)",
            [orderId,line.productId,product.sku,product.name,product.unit_price_minor,line.quantity,lineTotal]
          );
        }
        for (const [productId,quantity] of quantities) {
          await client.query(
            "UPDATE inventory SET reserved=reserved+$2,updated_at=NOW() WHERE product_id=$1",
            [productId,quantity]
          );
        }
        const body = await loadOrder(client,orderId);
        return {statusCode:201,body};
      }
    ), dbPool);
    return reply.code(result.statusCode).send(result.body);
  });

  app.get("/orders/:orderId", async (request, reply) => {
    const params = z.object({orderId:uuid}).parse(request.params);
    const order = await loadOrder(dbPool,params.orderId);
    if (!order) throw new DomainError(404,"ORDER_NOT_FOUND","Order was not found");
    return reply.code(200).send(order);
  });

  app.post("/orders/:orderId/authorize-payment", async (request, reply) => {
    const {orderId} = z.object({orderId:uuid}).parse(request.params);
    const key = requiredKey(request.headers["idempotency-key"] as string | undefined);
    const outcome = paymentOutcome(request.headers["x-payment-outcome"] as string | undefined,["success","decline"]);
    const result = await inTransaction(async client => runIdempotent(
      client,`authorize:${orderId}`,key,{orderId,outcome},async () => {
        const selected = await client.query("SELECT * FROM orders WHERE id=$1 FOR UPDATE",[orderId]);
        const order = selected.rows[0] as OrderRow|undefined;
        if (!order) throw new DomainError(404,"ORDER_NOT_FOUND","Order was not found");
        if (order.status !== "PENDING_PAYMENT") throw new DomainError(409,"ORDER_STATE_CONFLICT","Order cannot be authorized in its current state");
        if (outcome === "decline") {
          await client.query("UPDATE orders SET status='PAYMENT_FAILED',reservation_released_at=NOW(),updated_at=NOW() WHERE id=$1",[orderId]);
          await client.query("UPDATE inventory i SET reserved=i.reserved-l.quantity FROM (SELECT product_id,SUM(quantity)::int quantity FROM order_lines WHERE order_id=$1 GROUP BY product_id) l WHERE i.product_id=l.product_id",[orderId]);
          await client.query("INSERT INTO payment_attempts(order_id,operation,outcome,amount_minor,currency) VALUES($1,'AUTHORIZE','DECLINED',$2,$3)",[orderId,order.total_minor,order.currency]);
          return {statusCode:422,body:{error:{code:"PAYMENT_DECLINED",message:"Fake payment authorization was declined"}}};
        }
        await client.query("UPDATE orders SET status='PAYMENT_AUTHORIZED',updated_at=NOW() WHERE id=$1",[orderId]);
        await client.query("INSERT INTO payment_attempts(order_id,operation,outcome,amount_minor,currency) VALUES($1,'AUTHORIZE','AUTHORIZED',$2,$3)",[orderId,order.total_minor,order.currency]);
        return {statusCode:200,body:{orderId,status:"PAYMENT_AUTHORIZED"}};
      }
    ), dbPool);
    return reply.code(result.statusCode).send(result.body);
  });

  app.post("/orders/:orderId/capture-payment", async (request, reply) => {
    const {orderId} = z.object({orderId:uuid}).parse(request.params);
    const key = requiredKey(request.headers["idempotency-key"] as string | undefined);
    const outcome = paymentOutcome(request.headers["x-payment-outcome"] as string | undefined,["success","capture_failure"]);
    const result = await inTransaction(async client => runIdempotent(
      client,`capture:${orderId}`,key,{orderId,outcome},async () => {
        const selected = await client.query("SELECT * FROM orders WHERE id=$1 FOR UPDATE",[orderId]);
        const order = selected.rows[0] as OrderRow|undefined;
        if (!order) throw new DomainError(404,"ORDER_NOT_FOUND","Order was not found");
        if (order.status !== "PAYMENT_AUTHORIZED") throw new DomainError(409,"ORDER_STATE_CONFLICT","Order cannot be captured in its current state");
        if (outcome === "capture_failure") {
          await client.query("INSERT INTO payment_attempts(order_id,operation,outcome,amount_minor,currency) VALUES($1,'CAPTURE','FAILED',$2,$3)",[orderId,order.total_minor,order.currency]);
          return {statusCode:503,body:{error:{code:"PAYMENT_CAPTURE_FAILED",message:"Fake capture failed; retry is allowed"}}};
        }
        await client.query("UPDATE orders SET status='PAID',updated_at=NOW() WHERE id=$1",[orderId]);
        await client.query("INSERT INTO payment_attempts(order_id,operation,outcome,amount_minor,currency) VALUES($1,'CAPTURE','CAPTURED',$2,$3)",[orderId,order.total_minor,order.currency]);
        return {statusCode:200,body:{orderId,status:"PAID"}};
      }
    ), dbPool);
    return reply.code(result.statusCode).send(result.body);
  });

  app.post("/orders/:orderId/cancel", async (request, reply) => {
    const {orderId} = z.object({orderId:uuid}).parse(request.params);
    const key = requiredKey(request.headers["idempotency-key"] as string | undefined);
    const result = await inTransaction(async client => runIdempotent(
      client,`cancel:${orderId}`,key,{orderId},async () => {
        const selected = await client.query("SELECT * FROM orders WHERE id=$1 FOR UPDATE",[orderId]);
        const order = selected.rows[0] as OrderRow|undefined;
        if (!order) throw new DomainError(404,"ORDER_NOT_FOUND","Order was not found");
        if (!["PENDING_PAYMENT","PAYMENT_AUTHORIZED"].includes(order.status)) {
          throw new DomainError(409,"ORDER_STATE_CONFLICT","Only unpaid orders can be cancelled");
        }
        if (order.status === "PAYMENT_AUTHORIZED") {
          await client.query("INSERT INTO payment_attempts(order_id,operation,outcome,amount_minor,currency) VALUES($1,'VOID','VOIDED',$2,$3)",[orderId,order.total_minor,order.currency]);
        }
        if (order.reservation_released_at === null) {
          await client.query("UPDATE inventory i SET reserved=i.reserved-l.quantity FROM (SELECT product_id,SUM(quantity)::int quantity FROM order_lines WHERE order_id=$1 GROUP BY product_id) l WHERE i.product_id=l.product_id",[orderId]);
        }
        await client.query("UPDATE orders SET status='CANCELLED',reservation_released_at=COALESCE(reservation_released_at,NOW()),updated_at=NOW() WHERE id=$1",[orderId]);
        return {statusCode:200,body:{orderId,status:"CANCELLED"}};
      }
    ), dbPool);
    return reply.code(result.statusCode).send(result.body);
  });

  app.get("/reports/sales", async (request) => {
    const query = z.object({from:z.string().datetime(),to:z.string().datetime()}).parse(request.query);
    if (new Date(query.from) >= new Date(query.to)) {
      throw new DomainError(400,"VALIDATION_ERROR","from must be earlier than to");
    }
    const result = await dbPool.query(
      "SELECT currency,COUNT(*)::int AS paid_order_count,SUM(total_minor)::bigint AS total_minor,DATE_TRUNC('day',created_at) AS day FROM orders WHERE status='PAID' AND created_at >= $1 AND created_at < $2 GROUP BY currency,DATE_TRUNC('day',created_at) ORDER BY day,currency",
      [query.from,query.to]
    );
    const currencies = new Map<string,{currency:string;paidOrderCount:number;totalMinor:number;daily:Array<{date:string;paidOrderCount:number;totalMinor:number}>}>();
    for (const row of result.rows as Array<{currency:string;paid_order_count:number;total_minor:string;day:Date}>) {
      const currency = row.currency.trim();
      const summary = currencies.get(currency) ?? {currency,paidOrderCount:0,totalMinor:0,daily:[]};
      summary.paidOrderCount += row.paid_order_count;
      summary.totalMinor += Number(row.total_minor);
      summary.daily.push({date:row.day.toISOString(),paidOrderCount:row.paid_order_count,totalMinor:Number(row.total_minor)});
      currencies.set(currency,summary);
    }
    return {from:query.from,to:query.to,currencies:[...currencies.values()]};
  });

  return app;
}
