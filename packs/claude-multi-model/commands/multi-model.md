---
description: Run the Claude-led, subscription-only multi-model engineering workflow
argument-hint: [task description]
---

Use the Claude-led subscription multi-model workflow installed in this repository.

Task: $ARGUMENTS

1. Stay the sole orchestrator. Read .ai/multi-model.json and tools/ai/multi_model.py before routing.
2. Run python3 tools/ai/multi_model.py doctor. Treat installed, authenticated, entitled, model-available, and quota-available as separate states. Never inspect credentials.
3. Analyze the repository and produce a bounded implementation plan with acceptance criteria and explicit file ownership.
4. Create one Git worktree per writer using python3 tools/ai/multi_model.py worktree create --task <slug>. Never assign overlapping writable files.
5. Use Gemini CLI for an independent read-only review via the headless review adapter. For implementation, ask the user to start the interactive Gemini CLI in the assigned worktree; do not use YOLO mode.
6. GLM-5.4 may be used only as a manual ZCode handoff after the user confirms an active Z.ai Coding Plan and model availability. Do not assume the desktop app can be driven headlessly.
7. DeepSeek is disabled in subscription-only mode. Do not route to an API key or paid API endpoint.
8. Require the worker to return changed paths, rationale, test commands, exit codes, and unresolved risks.
9. Review the diff independently using the read-only reviewer. Run project tests in the integration checkout.
10. Integrate only after review and tests. Do not push, create a PR, merge, or deploy without explicit user approval.
11. Record usage metadata with python3 tools/ai/multi_model.py quota report. Never record prompt text or credentials.
12. A failed provider route remains blocked unless another verified subscription route is available. Do not silently downgrade safety or billing mode.
