# Claude Code gated SDLC pipeline

This is an opt-in execution-control layer for the existing AI kit. It does not replace the shared workflow in `CONTEXT.md`, the review-loop ticket board, or provider-specific model routing.

## Lifecycle: 14 ordered stages

1. Discovery
2. Requirements
3. Feasibility
4. Architecture
5. UX/UI
6. Planning
7. Environment setup
8. Implementation
9. Code review
10. QA
11. Release
12. Deployment
13. Maintenance
14. Retrospective

Stages are sequential. Parallel workers are allowed only inside the active stage and only for independent tasks with non-overlapping `owner_files`. A stage can be skipped only with a recorded reason. The pipeline never silently jumps forward.

## Quick start

From the target project root, copy this directory to `.claude/pipeline/`, then copy `settings.pipeline.example.json` into the target's `.claude/settings.local.json` (merge the `hooks` key rather than replacing existing settings).

```bash
python3 .claude/pipeline/pipeline.py init
python3 .claude/pipeline/pipeline.py status
python3 .claude/pipeline/pipeline.py advance --evidence "Discovery notes: docs and existing implementation reviewed"
python3 .claude/pipeline/pipeline.py skip --reason "No user interface is part of this change"
```

Run `advance` once per stage. It requires non-empty evidence for the stage being closed. `skip` records a reason and advances exactly one stage. State is stored in `.claude/pipeline/state.json` in the target checkout, not in this template repository.

## Control model

- `pipeline.json` is the ordered lifecycle definition.
- `pipeline.py` is the deterministic state-transition CLI. It rejects out-of-order transitions and missing evidence/reasons.
- `pipeline-guard.sh` is a Claude Code `PreToolUse` hook for Bash. It blocks pushes/PR creation before Release and deployment commands before Deployment.
- `settings.pipeline.example.json` is an opt-in hook example. Merge it into an existing settings file; do not overwrite other hooks or permissions.
- `tests/test_pipeline.py` exercises the state machine with Python's standard library.

## Progress

Progress is calculated from persisted stage records, not model-reported estimates:

`completed stages (done or explicitly skipped) / 14 × 100`

The status command also reports completed, skipped, pending, and current stage. This is lifecycle progress, not a claim that software quality or task completion is 100%.

## Safety and limitations

- Keep the existing destructive-command hook and permission rules. This hook adds lifecycle gates; it does not replace sandboxing or permissions.
- The hook is a guardrail, not a security boundary. It only sees matching Claude Code tool calls; direct shell access, other tools, MCP servers, aliases, and obfuscated commands need separate controls.
- Do not enable unattended permission bypass to make the pipeline "automatic". Human approval remains required for push, PR creation, release, and deployment.
- State is local to a checkout. Each worktree gets its own `.claude/pipeline/state.json`; initialize it separately and do not share one mutable state file between concurrent worktrees.
- The pipeline is opt-in. No existing provider or pack settings are silently changed by this template.
