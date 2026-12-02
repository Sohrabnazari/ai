# Worktrees

One ticket uses one checkout. Two tickets run at the same time only when their `owner_files` lists do not overlap.

A normal clone starts each ticket with `claude --worktree <branch>`. The template sets `worktree.baseRef` to `head`, so the new worktree starts from the current commit.

A checkout that is already a linked worktree opens `claude` in that directory. Do not create a second worktree inside it.

`ticket-worker` sets `isolation: worktree`, so a normal clone gets one directory per ticket under `.claude/worktrees/`. Add that path to `.gitignore`. Do not use that directory when the checkout is already a linked worktree.
