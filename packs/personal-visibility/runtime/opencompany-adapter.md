# OpenCompany runtime adapter contract

Optional execution bridge for the Personal Visibility pack. It does not own identity, task state, approvals, account credentials, or publication history.

## Request contract

Every execution request includes canonical task ID, nullable parent task ID, workspace/project IDs, opaque owner reference, objective, employee role, priority, deadline, idempotency key, approved context references with trust/provenance, explicit allowed tools and denied capabilities, output contract, and expected artifact types.

Never pass raw credentials, browser cookies, private account identifiers, or unrestricted workspace paths.

## Delegation and events

Map the six Personal Visibility role specifications to OpenCompany employees at runtime. Child assignments retain their parent task reference. Engineering OS remains the only task ledger; do not create duplicate canonical tasks.

Normalize runtime events to queued, started, delegated, waiting_for_input, artifact_submitted, revision_requested, accepted, failed, and cancelled. These are adapter events, not claims about OpenCompany's internal enum names.

## Result contract

Return canonical task ID, opaque runtime task/run references, attempt number, event sequence, status, timestamps, idempotency key, retry classification, artifact references/digests, source references, review findings, unresolved assumptions, and structured errors. Keep private artifacts in the private Personal Visibility store.

## Memory and schedules

OpenCompany memory is execution-local. BrainSystem remains canonical; every promoted fact uses the existing knowledge review workflow. No cross-owner or cross-project access is implicit.

Engineering OS owns schedule intent. The adapter reconciles one OpenCompany schedule using a private opaque provider reference. Do not create duplicate schedules. Missed schedules create operator-visible events; no automatic catch-up publishing.

## Initial tool policy

Allow public web research/source capture, read-only browser navigation to approved domains, approved BrainSystem context reads, private draft artifact creation through the controlled adapter, and read-only metric snapshots after separate authorization.

Deny shell/terminal/process execution, unrestricted filesystem, personal browser profile/cookies, all social send/publish/comment/reply/like/follow/connect/message/profile-edit tools, credential-vault administration, and arbitrary MCP servers.

## External action gate

Before every future external write, query Engineering OS approval state. Require an unexpired, unrevoked, unconsumed approval bound to action, platform, opaque account reference, payload SHA-256, media hashes, and scheduled time. Reject missing approval, approval-service failure, payload/destination drift, or duplicate idempotency key. Task acceptance is not publish approval. The initial runtime must not expose publishing tools.

## Failure and audit

Classify failures as transient, permanent, policy-denied, approval-required, rate-limited, or outcome-unknown. Retry only transient failures with bounded attempts and the same idempotency key. An outcome-unknown external write requires reconciliation, not blind retry.

Audit task/run references, event sequence, policy decision, tool name, timestamps, idempotency key, content hashes, and artifact references. Redact secrets, cookies, raw session IDs, personal account IDs, and private content.
