---
name: validate-repo
description: Run this repository's CI checks locally before a commit or PR. Runs the steps of .github/workflows/validate.yml (Python suite) and, for hub/ changes, the Hub workflow commands. Use after any change to tools, tests, registry, skills, packs, providers or hub.
---

# Validate this repository

CI is the source of truth for what must pass. This skill runs the same steps locally instead of keeping a second list.

## Python suite

```bash
python3 .claude/skills/validate-repo/scripts/ci_steps.py list                 # what CI runs
python3 .claude/skills/validate-repo/scripts/ci_steps.py run --keep-going     # all steps, about 45 s
python3 .claude/skills/validate-repo/scripts/ci_steps.py run --match skill    # only matching steps
```

The script parses `.github/workflows/validate.yml`, skips steps that need the GitHub runner (checkout, `$GITHUB_*`, docker services) and reports them as skipped, and exits 1 if any step failed. It prints the last 40 lines of each failure.

While fixing, re-run only the failing step with `--match`. Run the whole suite once more before the PR.

## Hub (only when hub/ or the registry files listed in .github/workflows/hub.yml changed)

```bash
cd hub
corepack pnpm@10.28.0 install --frozen-lockfile
node scripts/check-contracts.mjs
corepack pnpm@10.28.0 run lint
corepack pnpm@10.28.0 run type-check && corepack pnpm@10.28.0 exec tsc -p tsconfig.test.json --noEmit
TEST_DATABASE_URL=postgres://... corepack pnpm@10.28.0 test   # disposable Postgres 16 only
corepack pnpm@10.28.0 run build
```

If no Postgres is available, say that the DB tests did not run. Do not report them as passed.

## Report

Give the exact commands, the pass/fail/skip counts the script printed, and any step you could not run and why.
