// Fails when the vendored kit contracts drift from ../registry, and lists catalog coverage.
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const hub = join(dirname(fileURLToPath(import.meta.url)), "..");
const kit = join(hub, "..");
let failed = false;
const pairs = [
  ["task-state-machine.json", "registry/task-state-machine.json"],
  ["h1-control-plane-api.json", "registry/h1-control-plane-api.json"],
  ["agent-workflows.json", "registry/agent-workflows.json"],
  ["provider-routing.json", "registry/provider-routing.json"],
  ["execution-profiles.json", "registry/execution-profiles.json"],
  ["workflows/feature-delivery.json", "packs/agent-intelligence/workflows/feature-delivery.json"],
];
for (const [name, sourcePath] of pairs) {
  const vendored = readFileSync(join(hub, "src", "contracts", name), "utf8");
  const source = readFileSync(join(kit, sourcePath), "utf8");
  if (JSON.stringify(JSON.parse(vendored)) !== JSON.stringify(JSON.parse(source))) {
    console.error(
      `drift: hub/src/contracts/${name} differs from ${sourcePath}; copy it over and re-run tests`,
    );
    failed = true;
  }
}
const httpDir = join(hub, "src", "http");
const appSource = readdirSync(httpDir)
  .filter((file) => file.endsWith(".ts"))
  .map((file) => readFileSync(join(httpDir, file), "utf8"))
  .join("\n");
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
