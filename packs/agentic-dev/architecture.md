# Architecture

T3 Code is the control plane. This pack does not start a second orchestrator.

```mermaid
flowchart LR
  lead["T3 lead thread"] --> builders["Builder threads"]
  lead --> reviewer["Review thread"]
  builders --> worktrees["One git worktree each"]
  reviewer --> lead
  worktrees --> draft["Draft pull request"]
  tmux["tmux peer team"] -.-> lead
```

The solid path is the default. A builder edits only its own worktree. The reviewer returns findings and does not edit. The lead integrates and, when asked, opens a draft pull request.

The dotted path is the Claude peer team. Those teammates share a task list and message each other inside tmux. Use it only for that runtime. cmux on macOS is a view over the same tmux contract. On Linux, tmux is enough. The cmux TUI is optional and is not required for the pack to work.

Docker is an optional cage around one builder. The pack does not start a container.

Account discovery writes a matrix of installed commands. Model choice reads that matrix. A missing subscription skips that model and uses the next installed provider.
