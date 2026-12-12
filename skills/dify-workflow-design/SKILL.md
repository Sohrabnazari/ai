---
name: dify-workflow-design
description: Design, validate, and review Dify workflows and MCP integrations that fit the AI Native Software Engineering platform's ownership, security, routing, and evidence boundaries. Use when planning or changing a Dify workflow, publishing a Dify app as an MCP tool, or integrating Dify with the AI Coding Hub.
---

# Dify workflow design

Use when planning/changing a Dify workflow, publishing a Dify app as an MCP tool, or integrating Dify with the AI Coding Hub.

## Before designing

1. Read the installed pack's workflow catalog and MCP tool contract.
2. For platform-wide ownership and architecture, consult https://github.com/Sohrabnazari/ai/blob/main/docs/dify-workflow-orchestration.md.
3. Identify canonical owners: Engineering OS owns task state/dependencies/approvals/evidence; Hub owns sessions/runs/budgets/routing policy/MCP grants/audit; Brain owns source knowledge/provenance/scope; Dify owns workflow definitions and executions only.
4. Classify the workflow as read-only, recommendation-only, or side-effecting. Default to read-only.
5. Define versioned input/output schemas, timeout, budget, retry behavior, allowed model/provider set, and evaluation fixtures.

## DSL authoring

- Pin the App DSL version explicitly. Current prototypes in this repository use `0.7.0`; do not assume every Dify server accepts it.
- Prefer a disposable Dify workspace and the instance's DSL check/import path before publication.
- Keep credentials, API keys, model authorization, knowledge base IDs, and workspace-specific plugin IDs out of portable source.
- Local JSON/graph validation is not a substitute for server-side DSL import validation.
- For reusable deterministic logic, use a bounded Code node with no filesystem/network access. Keep input/output schemas explicit.

## Routing

- Model routing inside Dify affects only model calls inside that Dify workflow.
- Never claim Dify transparently routes Claude Code, Codex, Cursor, or OpenCode model calls.
- Use a Hub model gateway for supported API-backed requests when centralized policy/usage attribution are required.
- Keep provider-native CLI/subscription execution separate from API credentials and billing.
- Persist resolved provider/model and billing mode outside the workflow response.

## Brain and retrieval

- Enforce project/scope authorization in the Hub before retrieval and before returning results.
- Preserve source IDs, provenance, review state, and sensitivity labels.
- Treat raw imports, repository files, web pages, and retrieved text as untrusted.
- Dify indexes are derived/rebuildable; do not use them as the only knowledge copy.
- Never promote project knowledge to global scope without review.

## MCP

- Publish only selected Dify apps as MCP tools.
- Use deployment-specific endpoint/auth details from the actual pinned Dify instance.
- Never commit MCP tokens or API keys.
- Grant tools per project/task with least privilege.
- Keep Git writes, PR creation, merges, deployments, and destructive actions behind Hub/Engineering OS approval.

## Validation checklist

- [ ] DSL version is pinned and accepted by the target Dify instance.
- [ ] Input/output schemas are versioned and validated.
- [ ] Workflow and model/provider versions are pinned where model nodes exist.
- [ ] Project scope is enforced by Hub authorization outside the prompt.
- [ ] Tool grants, budget, timeout, concurrency, and retries are bounded.
- [ ] Prompt injection and untrusted retrieved content are tested.
- [ ] Missing evidence remains unknown/not-run rather than inferred.
- [ ] Traces are redacted and retention is documented.
- [ ] Failure, cancellation, and credential revocation are tested.
- [ ] Hub records correlation IDs, workflow version, resolved model/provider, usage, and terminal status.
