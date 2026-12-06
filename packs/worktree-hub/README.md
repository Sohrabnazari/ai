# Worktree hub pack

Optional. For a repository kept as a bare hub with one folder per branch, where the folder path under the hub is the branch name (`feat/login/` is branch `feat/login` and no other).

`tools/worktree-branch-guard.mjs` stops an agent before it edits when the open folder and its checked-out branch are different names. It exits 0 when they match, and 2 when they do not; on 2, the agent asks you to pick another folder or to continue in the folder that already has that branch name. It applies a choice only with `--yes`, and it never creates a checkout under `.claude/worktrees`, `.bare.worktrees` or `copilot-worktrees`, or a branch that starts with `claude/` or `agents/`.

Use it only if you want that convention. A normal clone does not need it.

## Use

Copy `tools/worktree-branch-guard.mjs` into your project (for example `tools/ai/`), then add an npm script or run it directly:

```bash
node tools/ai/worktree-branch-guard.mjs
```

Add one line to your `AGENTS.md`: run the guard before editing, and stop on exit 2.

Run its tests with `node --test packs/worktree-hub/tools/worktree-branch-guard.test.mjs` (Node 20 or later).

## Provenance

Taken unchanged from a project that uses this layout. The file and its tests contain no project names, hosts or domain content.
