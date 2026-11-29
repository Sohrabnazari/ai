# Worktrees

One ticket uses one checkout. Two tickets run at the same time only when their `owner_files` lists do not overlap.

A normal clone starts each ticket with `claude --worktree <branch>`. The template sets `worktree.baseRef` to `head`, so the new worktree starts from the current commit.

A checkout that is already a linked worktree opens `claude` in that directory. Do not create a second worktree inside it.
