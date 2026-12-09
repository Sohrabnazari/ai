import pg from "pg";
import { bootstrapOrganization } from "../domain/store.js";
import { migrate } from "./migrate.js";

const [command, ...args] = process.argv.slice(2);
const url = process.env.DATABASE_URL;
if (!url) {
  throw new Error("DATABASE_URL is required");
}
const pool = new pg.Pool({ connectionString: url, max: 2 });
try {
  if (command === "migrate") {
    const applied = await migrate(pool);
    console.log(JSON.stringify({ applied }));
  } else if (command === "bootstrap") {
    const [orgId, orgName, ownerId] = args;
    if (!orgId || !orgName || !ownerId) {
      throw new Error("usage: bootstrap <org_id> <org name> <owner_user_id>");
    }
    await bootstrapOrganization(pool, { id: orgId, name: orgName }, { id: ownerId, displayName: ownerId });
    console.log(JSON.stringify({ organization: orgId, owner: ownerId }));
  } else {
    throw new Error("usage: cli.js migrate | bootstrap <org_id> <org name> <owner_user_id>");
  }
} finally {
  await pool.end();
}
