import { buildApp } from "./app.js";
import { pool } from "./db.js";

const app = buildApp();
const port = Number(process.env.PORT ?? 3000);

try {
  await app.listen({host:"0.0.0.0",port});
} catch (error) {
  app.log.error(error);
  await pool.end();
  process.exit(1);
}

const shutdown = async () => {
  await app.close();
  await pool.end();
};
process.on("SIGINT",() => void shutdown());
process.on("SIGTERM",() => void shutdown());
