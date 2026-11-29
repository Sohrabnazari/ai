---
type: pattern
project: sepandar-front
---

# Root scripts

`package.json` at the repo root is the command list. `npm test` runs `nx test`. `npm run lint` runs `nx run-many -t lint eslint`. `npm run type-check` runs `nx run-many -t type-check`. `npm run build` runs `node tools/portal-cli.mjs build --select`. `npm run check` runs Biome.
