// Fails when the vendored kit contracts drift from ../registry, and lists catalog coverage.
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const hub = join(dirname(fileURLToPath(import.meta.url)), "..");
const kit = join(hub, "..");
let failed = false;
for (const name of ["task-state-machine.json", "h1-control-plane-api.json"]) {
  const vendored = readFileSync(join(hub, "src", "contracts", name), "utf8");
  const source = readFileSync(join(kit, "registry", name), "utf8");
  if (JSON.stringify(JSON.parse(vendored)) !== JSON.stringify(JSON.parse(source))) {
    console.error(
      `drift: hub/src/contracts/${name} differs from registry/${name}; copy it over and re-run tests`,
    );
    failed = true;
  }
}
const appSource = readFileSync(join(hub, "src", "http", "app.ts"), "utf8");
const catalog = JSON.parse(readFileSync(join(kit, "registry", "h1-control-plane-api.json"), "utf8"));
const implemented = catalog.operations.filter((op) => {
  const route = op.path.replace(/\{(\w+)\}/g, ":$1");
  const pattern = new RegExp(
    `api\\.${op.method.toLowerCase()}(<[^>]*>)?\\(\\s*"${route.replaceAll("/", "\\/")}"`,
  );
  return pattern.test(appSource);
});
console.log(`H1 catalog coverage: ${implemented.length}/${catalog.operations.length} operations`);
for (const op of implemented) console.log(`  ${op.method} ${op.path}`);
process.exit(failed ? 1 : 0);
