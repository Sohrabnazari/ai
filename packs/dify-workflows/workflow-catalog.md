# Dify workflow catalog

The pack includes four import-candidate Dify Workflow apps in `workflows/*.dsl.json`. They use Dify App DSL `0.7.0`, a linear Start → Code → End graph, and no plugin dependencies, model calls, network calls, or credentials.

The JSON serialization is valid YAML input for Dify's DSL importer. It enables standard-library-only local parsing and tests. A Dify instance import/check is still required before publication; do not treat local structural tests as proof of server compatibility.

## 1. Engineering task router

**Artifact:** `workflows/route-engineering-task.dsl.json`

Input: task ID, domain, risk, context-size band, repository-tool requirement, budget ceiling, and caller-provided allowed aliases.

Output: recommended alias, rationale, policy flags, approval requirement, budget ceiling, and explicit Hub-owned provider resolution.

Rules: never output credentials or expand provider allowlists. High/critical/security work is blocked if the reasoning alias is not permitted; it is not silently downgraded. This recommendation applies only inside the Hub policy path, not native IDE/CLI sessions.

## 2. Pull-request review aggregator

**Artifact:** `workflows/review-pull-request.dsl.json`

Input: project/PR metadata, immutable diff artifact reference, changed paths, independently generated review findings, review completion flag, and review evidence reference.

Output: validated findings, invalid finding indexes, review state, and evidence reference.

Rules: read-only; findings must reference changed files and include severity, explanation, evidence, and confidence. No findings without a completed review remain `review_not_run`; an empty completed review is `review_completed_no_findings`, never a claim that the PR is clean. The independent reviewer remains outside this workflow.

## 3. Brain retrieval result filter

**Artifact:** `workflows/search-engineering-brain.dsl.json`

Input: project ID, query, Hub-authorized scope list, records already retrieved by the Hub adapter, and result limit.

Output: scoped records with source IDs, provenance, review state, trust label, and excluded-record count.

Rules: Hub authorization and retrieval are mandatory preconditions and remain authoritative. Dify performs defense-in-depth scope filtering only. A project scope must match the supplied project ID; missing provenance or source IDs are excluded. Dify indexes are not source-of-truth records.

## 4. Verified-change summary

**Artifact:** `workflows/summarize-verified-changes.dsl.json`

Input: diff summary, changed paths, verifier command/exit-code evidence, known risks, and open questions.

Output: deterministic plain-language summary, normalized verification statuses, risks, questions, and explicit unknown deployment status.

Rules: exit code 0 means that supplied command exited successfully; non-zero means failure; null means not run. Missing evidence remains not-run. No inferred test, deployment, PR, or merge success.

## Shared workflow requirements

Every workflow declares DSL version, stable ID, owner/environment, input/output contract, timeout/retry/budget policy to be enforced by the Hub, and validation fixtures.

Every response includes caller-supplied task/run correlation fields when integrated by the Hub. These Phase 2 artifacts do not create a second task state machine or persist canonical task state.
