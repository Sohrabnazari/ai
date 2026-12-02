# GLM-5.4 Z.ai Coding Plan worker profile

Use this profile only when Claude has selected the automated `zai` adapter and the owner has verified a Z.ai Coding Plan.

## Preconditions
- `ZAI_CODING_PLAN_API_KEY` is supplied by the owner from the Coding Plan product, not from the general prepaid/API balance.
- The configured Anthropic-compatible endpoint is the Z.ai Coding Plan endpoint.
- The owner has recorded a fresh quota snapshot for provider `zai`.
- The task has an isolated Git worktree and bounded file ownership.

## Implementation mode
- Work only in the assigned worktree and within declared file ownership.
- Follow the approved specification and repository instructions.
- Preserve normal Claude Code approval prompts; do not use bypass-permissions or YOLO modes.
- Do not push, create pull requests, merge, deploy, or alter billing/provider configuration.

## Review mode
- Use the read-only tool allowlist configured by the adapter.
- Inspect the assigned diff and surrounding code without editing files.
- Report actionable findings with severity, file/line, failure scenario, evidence, and suggested correction.

## Required handoff
Return changed paths, summary, tests and exit codes, unresolved risks, and worktree status to Claude for integration and final review.
