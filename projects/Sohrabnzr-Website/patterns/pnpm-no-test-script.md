---
type: pattern
project: Sohrabnzr-Website
---

# pnpm, and no test script

`packageManager` is `pnpm@12.15.0`, so commands use `pnpm`. `lint` is `oxlint src`. `build` is `next build`. There is no `test` script and no `type-check` script. Typecheck is `pnpm exec tsc --noEmit` because TypeScript is installed. Evidence marks test as `not_run` until a test script exists.
