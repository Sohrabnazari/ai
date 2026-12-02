# Dify workflow catalog

These are workflow specifications, not exported Dify DSL files. Exported app definitions must be generated and tested against the exact pinned Dify version in Phase 2.

## 1. Engineering task router

Input: task ID and short description; domain (frontend, backend, test, security, documentation, research); risk/context-size bands; allowed providers; maximum budget; and whether repository tools are required.

Output: recommended_alias (fast, balanced, reasoning); rationale; risk_flags; fallback_alias; requires_human_approval; workflow_version; confidence.

Rules: never output credentials or expand provider allowlists. High-risk/security/production tasks must not be downgraded solely for cost. Hub resolves the alias, enforces budget, and persists the actual provider/model. This does not route native CLI/IDE calls.

## 2. Pull-request review assistant

Input: task/project ID, PR metadata, immutable diff artifact reference, review policy, and allowed knowledge scope.

Output: findings with stable ID, severity, file/line when present, explanation, evidence, confidence; summary; unresolved questions.

Rules: read-only; no arbitrary repository fetch or test execution; findings remain suggestions until confirmed; never invent line numbers or test results.

## 3. Brain retrieval assistant

Input: project ID, authorized scope, query, result limit.

Output: source ID, title, snippet, provenance, scope, confidence, review state.

Rules: enforce authorization before retrieval and return; make private/global/project scope explicit; keep Dify index rebuildable; label raw/unreviewed sources untrusted.

## 4. Verified-change summary

Input: Git diff summary, changed paths, verifier exit codes/evidence references, known risks, outstanding issues.

Output: plain-language summary; what changed and why; verification status including not-run checks; rollout risks and reviewer questions.

Rules: evidence is the only source of test status; missing evidence remains not-run/unknown; do not claim deployment, PR, or merge unless Hub confirms it.

## Shared workflow requirements

Every workflow declares stable ID/version, owner/environment, input/output schema version, model/provider/fallback policy, allowed tools and data scopes, timeout/retry/concurrency/budget ceilings, logging/redaction/retention, evaluation fixtures, and release gate.

Every response includes caller-supplied task_id, run_id, workflow_id, and workflow_version.
