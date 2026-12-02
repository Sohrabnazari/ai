# GLM-5.4 ZCode manual worker profile

This is a human-operated handoff, not an automated subprocess adapter.

## Preconditions
- The owner has confirmed an active Z.ai Coding Plan in ZCode.
- The exact GLM model and current quota are visible in the account UI.
- The owner has opened the assigned isolated worktree in ZCode.
- The orchestrator has supplied a bounded task and explicit file ownership.

## Implementation and review
- Implement only the approved task in the assigned worktree.
- For review, do not edit files; return findings with severity, exact location, evidence, and suggested correction.
- Do not switch to a general API/prepaid-balance endpoint.
- Do not access another provider's credentials or modify provider configuration.
- Do not push, create pull requests, merge, or deploy.

## Required handoff
Return changed paths, summary, tests and exit codes, unresolved risks, and worktree status to Claude for integration and final review.
