---
description: Run the Claude-led, subscription-only multi-model engineering workflow
argument-hint: [task description]
---

Use the Claude-led subscription multi-model workflow installed in this repository.

Task: $ARGUMENTS

1. Stay the sole orchestrator. Read `.ai/multi-model.json` and `tools/ai/multi_model.py` before routing.
2. Run `python3 tools/ai/multi_model.py doctor`. Treat installed, authenticated, entitled, model-available, and quota-available as separate states. Never inspect credential stores.
3. Analyze the repository and produce a bounded implementation plan with acceptance criteria and explicit file ownership.
4. Record a fresh quota snapshot from the provider's official usage UI, then run `python3 tools/ai/multi_model.py route --task-type <implementation|review|debugging>`. Respect the selected provider and fallback order. If routing is blocked, stop and request fresh evidence; never bypass the gate.
5. Create one Git worktree per writer using `python3 tools/ai/multi_model.py worktree create --task <slug>`. Never assign overlapping writable files.
6. Read the matching provider profile under `.ai/worker-profiles/` and include its applicable implementation or review instructions in the bounded prompt. These profiles describe external CLI workers; they are not Claude-native subagents.
7. If Codex is selected, dispatch with `python3 tools/ai/multi_model.py run codex --mode review --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. For implementation, rerun with `--mode implement`; it uses workspace-write with on-request approvals.
8. If Cursor is selected, first verify that the account is on a legacy plan with an included Other Models pool. Record that quota, then dispatch with `python3 tools/ai/multi_model.py run cursor --mode review --model-alias "Carbon High" --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. For implementation, use `--mode implement --model-alias "Neon High"`. Use `--model-alias "Carbon High"` for a review model. The adapter selects the Cursor model ID; high effort still needs UI confirmation where supported. On The X Subscription, third-party models are prepaid-credit usage and must not be routed as included subscription capacity. Never use API keys, custom endpoints, `--force`, or `--yolo`.
9. If Gemini is selected, use its headless default-approval adapter for read-only review. For implementation, run the guarded wrapper from an interactive terminal. Never use YOLO mode.
10. If Z.ai GLM-5.4 is selected, read `.ai/worker-profiles/glm-zai-plan.md`, confirm a Z.ai Coding Plan-specific key, export it as `ZAI_CODING_PLAN_API_KEY`, and run `python3 tools/ai/multi_model.py run zai --mode review --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. For implementation, rerun with `--mode implement`. Never use a general prepaid/API key. If only ZCode browser sign-in is available, use the manual `zai-manual` handoff and `.ai/worker-profiles/glm-zcode.md`.
11. DeepSeek is disabled in subscription-only mode. Do not route to an API key or paid API endpoint.
12. Require every worker to return changed paths, rationale, test commands, exit codes, and unresolved risks.
13. Review the diff independently using the read-only reviewer. Run project tests in the integration checkout.
14. Integrate only after review and tests. Do not push, create a PR, merge, or deploy without explicit user approval.
15. Record usage metadata with `python3 tools/ai/multi_model.py quota report`. Never record prompt text or credentials.
16. A failed provider route remains blocked unless another verified subscription route is available. Do not silently downgrade safety or billing mode.
