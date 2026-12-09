import pg from "pg";
import { type Principal, StaticTokenAuthenticator } from "./auth/authenticator.js";
import { loadConfig } from "./config.js";
import { reapExpiredLeases } from "./domain/runs.js";
import { withTx } from "./domain/store.js";
import { buildApp } from "./http/app.js";

const config = loadConfig();
if (config.NODE_ENV === "production") {
  // OIDC depends on the identity provider chosen in H0-03; until then there is no production auth.
  throw new Error("production mode needs the OIDC authenticator, which waits on the H0-03 identity decision");
}
const tokens = JSON.parse(config.HUB_DEV_TOKENS ?? "{}") as Record<string, Principal>;
const pool = new pg.Pool({ connectionString: config.DATABASE_URL, max: 10 });
const app = buildApp({
  pool,
  authenticator: new StaticTokenAuthenticator(tokens, config.NODE_ENV),
  logger: true,
  ...(config.HUB_INTEGRATION_KEY
    ? { integrationKey: Buffer.from(config.HUB_INTEGRATION_KEY, "base64") }
    : {}),
});

// Claims also reap, but an idle fleet would otherwise leave dead leases blocking run settlement.
const reaper = setInterval(() => {
  withTx(pool, reapExpiredLeases).catch((error: unknown) =>
    app.log.error({ err: error }, "lease reaper failed"),
  );
}, 30_000);

const shutdown = async () => {
  clearInterval(reaper);
  await app.close();
  await pool.end();
  process.exit(0);
};
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);

await app.listen({ host: config.HOST, port: config.PORT });
