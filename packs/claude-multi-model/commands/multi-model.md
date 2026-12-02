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
7. If Grok Build is selected, read `.ai/worker-profiles/grok-build.md`. This route is allowed only on a legacy Cursor plan with an included Other Models pool; do not use it on The X Subscription. For read-only review, run `python3 tools/ai/multi_model.py run grok-build --mode review --model-alias "Carbon High" --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. Carbon High applies `--effort high`. For implementation, run `python3 tools/ai/multi_model.py run grok-build --mode implement --model-alias "Neon High" --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md` from an interactive terminal and paste the approved prompt into the TUI. Do not set `XAI_API_KEY` or use `--always-approve` / `--yolo`.
8. If Cursor CLI is selected, verify the account has an included legacy Other Models pool. Its Carbon High alias is UI-only and blocked by the CLI adapter; use the Cursor UI handoff and explicitly select High effort. Never use API keys or custom endpoints.
9. If Gemini is selected, use its headless default-approval adapter for read-only review. For implementation, run the guarded wrapper from an interactive terminal. Never use YOLO mode.
10. If Z.ai GLM-5.4 is selected, read `.ai/worker-profiles/glm-zai-plan.md`, confirm a Z.ai Coding Plan-specific key, export it as `ZAI_CODING_PLAN_API_KEY`, and run `python3 tools/ai/multi_model.py run zai --mode review --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. For implementation, rerun with `--mode implement`. Never use a general prepaid/API key. If only ZCode browser sign-in is available, use the manual `zai-manual` handoff and `.ai/worker-profiles/glm-zcode.md`.
11. If Codex is selected, read `.ai/worker-profiles/codex.md` and dispatch with `python3 tools/ai/multi_model.py run codex --mode review --worktree .claude/worktrees/<slug> --prompt-file /tmp/<slug>-task.md`. For implementation, rerun with `--mode implement`; it uses workspace-write with on-request approvals.
12. DeepSeek is disabled in subscription-only mode. Do not route to an API key or paid API endpoint.
13. Require every worker to return changed paths, rationale, test commands, exit codes, and unresolved risks.
14. Review the diff independently using the read-only reviewer. Run project tests in the integration checkout.
15. Integrate only after review and tests. Do not push, create a PR, merge, or deploy without explicit user approval.
16. Record usage metadata with `python3 tools/ai/multi_model.py quota report`. Never record prompt text or credentials.
17. A failed provider route remains blocked unless another verified subscription route is available. Do not silently downgrade safety or billing mode.
