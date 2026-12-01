---
description: Run the Claude-led, subscription-only multi-model engineering workflow
argument-hint: [task description]
---

Use the Claude-led subscription multi-model workflow installed in this repository.

Task: $ARGUMENTS

1. Stay the sole orchestrator. Read `.ai/multi-model.json` and `tools/ai/multi_model.py` before routing.
2. Run `python3 tools/ai/multi_model.py doctor`. Treat installed, authenticated, entitled, model-available, and quota-available as separate states. Never inspect credentials.
3. Analyze the repository and produce a bounded implementation plan with acceptance criteria and explicit file ownership.
4. Record a fresh quota snapshot from the provider's official usage UI, then run `python3 tools/ai/multi_model.py route --task-type <implementation|review|debugging>`. Respect the selected provider and fallback order. If routing is blocked, stop and request fresh evidence; never bypass the gate.
5. Create one Git worktree per writer using `python3 tools/ai/multi_model.py worktree create --task <slug>`. Never assign overlapping writable files.
6. Read the matching provider profile under `.ai/worker-profiles/` and include its applicable implementation or review instructions in the bounded prompt. These profiles describe external CLI workers; they are not Claude-native subagents.
7. If Codex is selected, use `python3 tools/ai/multi_model.py run codex --mode review|implement --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. Review uses a read-only sandbox; implementation uses workspace-write with on-request approvals.
8. If Cursor is selected, use `python3 tools/ai/multi_model.py run cursor --mode review|implement --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. Review uses Ask mode; implementation is interactive and preserves normal approval prompts. Never use API keys, custom endpoints, `--force`, or `--yolo`.
9. If Gemini is selected, use its headless default-approval adapter for read-only review. For implementation, run the guarded wrapper from an interactive terminal. Never use YOLO mode.
10. GLM-5.4 may be used only as a manual ZCode handoff after the owner confirms an active Z.ai Coding Plan and fresh quota evidence. Do not assume the desktop app can be driven headlessly.
11. DeepSeek is disabled in subscription-only mode. Do not route to an API key or paid API endpoint.
12. Require every worker to return changed paths, rationale, test commands, exit codes, and unresolved risks.
13. Review the diff independently using the read-only reviewer. Run project tests in the integration checkout.
14. Integrate only after review and tests. Do not push, create a PR, merge, or deploy without explicit user approval.
15. Record usage metadata with `python3 tools/ai/multi_model.py quota report`. Never record prompt text or credentials.
16. A failed provider route remains blocked unless another verified subscription route is available. Do not silently downgrade safety or billing mode.
