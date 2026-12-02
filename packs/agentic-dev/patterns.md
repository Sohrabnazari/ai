# Collaboration patterns

## Lead and specialists

The T3 lead names the outcome, the files, and the checks. Each specialist is a child thread with its own worktree. The lead does not edit those files while the child is writing.

## Map-reduce

Split the job into disjoint areas. Launch the builders together. The lead merges only after every builder returns. Shared files, lockfiles, and generated indexes stay with the lead.

## Maker-checker

The builder implements. A second thread, on another provider when one is installed, receives the diff and the requirement and returns findings. The checker does not share the builder's conversation. The lead applies findings at confidence 75 or above, then runs the project checks.

## Recovery

A child that stops without a diff stays unfinished. The lead reads its last report, keeps the same worktree, and sends a smaller brief. The lead does not start a second writer on the same files.

## Peer team

Claude Code agent teams that message each other run in tmux. The T3 thread supervises the outcome. It does not reimplement the teammate mailbox.
