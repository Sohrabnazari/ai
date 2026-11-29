# Sohrabnzr-Website

Source: `Code/Sohrabnzr-Website` on branch `develop`. Remote `git@github.com:Sohrabnazari/Sohrabnzr-Website.git`.

No `ai.config.json`, no `.mcp.json`, and no `.claude/settings.json`.

`AGENTS.md` at the repo root has two blocks:

- A Next.js block, rewritten by `next dev`, telling the agent to read `node_modules/next/dist/docs/` before writing Next.js code.
- An antislop block. For UI, copy, people, mobile layout, or code comments, read the antislop skill that matches the task. The paths in that file point at `/home/sadad/.claude/skills/antislop*.md`. Usage mode recorded there is `during`.

Commands are in `PROJECT.md`. There is no test script.
