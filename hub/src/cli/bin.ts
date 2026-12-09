import { main } from "./hub.js";

process.exitCode = await main(process.argv.slice(2), {
  fetch,
  out: (line) => process.stdout.write(`${line}\n`),
  err: (line) => process.stderr.write(`${line}\n`),
  env: process.env,
});
