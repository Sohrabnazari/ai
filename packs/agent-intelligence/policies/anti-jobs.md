# Agent responsibilities and anti-jobs

Every profile defines both its positive responsibilities and explicit anti-jobs. Anti-jobs are scope boundaries, not suggestions.

## Enforcement order

1. User authorization and host-platform policy.
2. Engineering OS task policy and action-bound approvals.
3. Worker/tool/filesystem permissions enforced by the AI Coding Hub.
4. Agent profile responsibilities and anti-jobs.
5. Provider-specific prompt projection.

A lower layer cannot widen a higher layer's permissions. Prompt text is not a security boundary.

## Required anti-job categories

- **Scope:** no writes outside the task's approved `owner_files`.
- **Authority:** no task-state mutation outside Engineering OS.
- **Publication:** no push, merge, release, or deployment unless a separate action-bound approval authorizes that exact action.
- **Secrets:** no secret or credential reads by default; explicit grants must be narrow, time-bound, and audited.
- **Evidence:** no invented test results, citations, usage, or review findings.
- **Independence:** reviewers and advisors are read-only and must not rely solely on the builder's self-report.
- **Knowledge:** no cross-project or private-scope retrieval without an explicit access grant; no automatic promotion of project knowledge to global scope.

## Profile review checklist

- Does every responsibility produce a verifiable output?
- Does every anti-job correspond to an enforceable policy or a documented host limitation?
- Are filesystem, Git, tools, secrets, and external actions independently specified?
- Is the profile provider-neutral?
- Does the profile avoid naming a model as the agent's identity?
