# Dify workflow orchestration integration

Status: Phase 1 architecture/contract and Phase 2 deterministic DSL prototype artifacts. No Dify instance import, runtime adapter, deployed workflow, or production integration has been validated.

## Decision

Use [Dify](https://github.com/langgenius/dify) as an optional AI application and workflow runtime inside the AI Coding Hub ecosystem. It fits bounded workflows: task classification, model selection inside a Dify workflow, RAG retrieval, agent/tool composition, review aggregation, and API/MCP publication.

Dify is not the system-wide model gateway, Engineering OS, Git worker, or source of truth for tasks and project knowledge.

## Ownership

| Component | Owns | Does not own |
|---|---|---|
| Engineering OS | Tasks, dependencies, approvals, acceptance criteria, evidence state | Dify execution details |
| AI Coding Hub | Sessions, run coordination, routing policy, budgets, MCP grants, audit | Project source code or private Brain source data |
| Dify | Workflow/app definitions and executions, prompt/agent composition, RAG pipeline, API/MCP surfaces | Canonical task state, Git worktrees, project write permissions, approval authority |
| LiteLLM or equivalent | API model routing, aliases, credentials, rate limits, usage normalization where supported | Provider-native CLI/OAuth sessions |
| Langfuse / OpenTelemetry | Traces, latency, token/cost telemetry, evaluation | Workflow/task ownership |
| Remote workers | Isolated coding-agent execution, repository edits, tests, patches | Dify definitions or durable business state |
| Global / Project Brain | Canonical knowledge, provenance, scope, review state | Dify's rebuildable retrieval index |

## Target integration

```mermaid
flowchart TB
  DEV[Claude Code / Cursor / Codex / OpenCode] -->|MCP tools| DIFY[Dify workflow apps]
  OS[Engineering OS] -->|approved task context| HUB[AI Coding Hub]
  HUB -->|policy-checked workflow call| DIFY
  HUB --> GW[Model gateway: LiteLLM or provider adapters]
  DIFY -->|model API calls| GW
  DIFY -->|scoped read-only retrieval| BRAIN[Global / Project Brain]
  HUB -->|approved coding task| WORKER[Isolated coding worker]
  WORKER --> REPO[Project Git repository]
  HUB --> TRACE[OpenTelemetry / Langfuse]
  DIFY --> TRACE
  HUB --> DB[(Hub PostgreSQL: task/run/approval source of truth)]
```

Dify may call a model provider directly for a simple workflow or use the Hub gateway where centralized policy and usage attribution are required. This choice must be explicit per workflow.

## Recommended use cases

1. **Task classification and model selection:** classify by domain, risk, context size, and effort; recommend a policy alias such as fast, balanced, or reasoning. The Hub resolves the actual provider/model and enforces budgets.
2. **Engineering review:** summarize a PR, inspect supplied diff artifacts, run bounded review prompts, aggregate findings, and return structured results. Repository access, tests, edits, and PR publication remain in the worker/Hub.
3. **Brain retrieval:** retrieve authorized knowledge from Global Brain or Project Brain. Dify indexes are derived and rebuildable; they do not replace immutable source records, provenance, or scope checks.
4. **Developer MCP tools:** publish selected Dify apps as MCP tools for clients whose current versions support the required MCP transport.
5. **Verified-change summaries:** transform diff metadata and test evidence into stakeholder-readable summaries. Never invent test results or infer successful verification.

## Routing boundary

- Dify can choose a model inside a Dify workflow. It does not transparently reroute model calls made internally by Claude Code, Codex, Cursor, or OpenCode.
- LiteLLM is a candidate shared API gateway for applications that support compatible endpoints. Do not assume it can proxy provider-native CLI sessions, OAuth subscriptions, special tool protocols, or extended-thinking semantics.
- Keep native coding-agent execution and API-backed workflow inference as separate execution modes and credential paths.
- Persist requested alias, resolved provider/model, provider mode, workflow version, and usage attribution for each run.

## MCP contract

Expose only selected Dify apps as MCP tools. The MCP server is not a general-purpose credential or filesystem bridge.

| Tool | Input | Output | Access |
|---|---|---|---|
| route_engineering_task | Task summary, domain, risk, budget ceiling, allowed providers | Alias, route recommendation, rationale, budget band | Hub-mediated |
| search_engineering_brain | Query, project ID, scope, top-k | Source IDs, snippets, provenance, confidence | Read-only, scope-filtered |
| review_pull_request | PR metadata, diff artifact reference, policy profile | Structured findings with evidence/confidence | Read-only |
| summarize_verified_changes | Diff summary, changed paths, verification evidence | Stakeholder summary, risks, test status | Evidence-bound |
| research_technology_option | Decision question, constraints, allowed sources | Comparison, citations, uncertainty | External research policy |

These are proposed contracts, not live MCP endpoints. Use the actual endpoint and authentication format produced by the pinned Dify release; never invent a deployment URL.

## Data and security rules

- Hub task/run IDs are correlation references. Dify must not create a competing task state machine.
- Pass minimum necessary context. Prefer artifact references over copying full repositories or secrets into prompts.
- Enforce Project Brain scope before retrieval and again before returning results. A prompt instruction is not an authorization boundary.
- Raw ChatGPT/Claude/Grok exports remain in the Brain ingestion system. Dify is not the importer of record.
- Treat repository content, retrieved documents, web pages, and tool outputs as untrusted data.
- Keep credentials in secret storage, never in Git, generated project files, prompts, or trace payloads.
- Default to no prompt/source-content tracing. Content capture requires explicit access, retention, and privacy policy.
- Enforce workflow allowlists, tool grants, timeouts, payload/concurrency limits, and Hub-side budgets.
- Git push, PR creation, merge, deployment, and account actions remain behind Engineering OS approval bound to the exact action payload.

## Model spend and subscription accounting

Dify's Anthropic provider uses an Anthropic API credential; this is API usage, not an interactive Claude Code session. Verify plan/API-credit eligibility in the linked Console organization before relying on any monthly credits. Do not assume an interactive Claude subscription allowance is shared with Dify, Cursor, OpenCode, or other third-party apps.

Track native CLI/subscription execution, Dify API usage, Hub-gateway API usage, and worker usage separately. Record source application, provider, resolved model, credential/billing mode, provider-reported usage/cost, latency, and correlation ID.

## Deployment and licensing gates

- Start with a local/private single-user pilot. Do not expose an unauthenticated Dify or Agent sandbox endpoint publicly.
- Pin a tested Dify version and document Docker Compose resource/storage requirements before deployment.
- Review the exact Dify Open Source License and plugin/model-provider terms before commercial or hosted redistribution. Do not treat it as unmodified Apache-2.0.
- Keep Dify runtime, database, object storage, secrets, and private workflow exports outside this public template repository.
- Evaluate whether Dify tracing is sufficient or whether Hub OpenTelemetry/Langfuse remains the cross-provider observability layer.

## Alternatives

| Option | Best fit | Recommendation |
|---|---|---|
| Dify | Visual AI workflows, RAG, agent/tool composition, API/MCP publication | Optional workflow runtime after pilot |
| LiteLLM | Shared API model gateway, aliases, routing, budgets | Hub gateway candidate; complementary |
| Langfuse | LLM tracing, evaluation, prompt/version observability | Observability candidate |
| Native coding agents | Repository-aware coding, edits, tests, worktrees | Keep as workers/developer tools |
| Custom Hub orchestrator | Durable task lifecycle, policy, approvals, retries, audit | Remains authoritative |

## Phase 1 acceptance criteria

- [x] Dify role is defined without changing five-plane ownership.
- [x] Workflow routing is distinguished from IDE/CLI transparent routing.
- [x] MCP candidates and access rules are documented.
- [x] Brain provenance and scope are preserved.
- [x] API billing and license gates are called out.
- [x] Reusable pack and skill are registered in this PR.
- [ ] No Dify service is deployed or workflow claimed as production-tested.

## References

- [Dify repository](https://github.com/langgenius/dify)
- [Dify documentation](https://docs.dify.ai/)
- [Dify current App DSL version constant](https://github.com/langgenius/dify/blob/main/api/constants/dsl_version.py)
- [Dify workflow DSL import/export implementation](https://github.com/langgenius/dify/blob/main/api/services/app_dsl_service.py)
- [Dify workflow DSL fixtures](https://github.com/langgenius/dify/tree/main/api/tests/fixtures/workflow)
- [Anthropic API documentation](https://docs.anthropic.com/)


## Phase 2 workflow prototypes

The Phase 2 prototype set is tracked in `registry/dify-workflows.json` and packaged under `packs/dify-workflows/workflows/`. All four apps use Dify App DSL `0.7.0` and deterministic Start → Code → End graphs:

- task routing under a caller-provided alias allowlist;
- PR review finding validation/aggregation from an independent reviewer;
- defense-in-depth filtering of Hub-supplied Brain retrieval records;
- evidence-bound change summaries derived from verifier exit codes.

The initial apps make no model calls, network calls, external tool calls, or credential reads. They are import candidates, not live deployments. The target Dify instance must pass its own DSL check/import in a disposable workspace before these artifacts can be treated as server-validated. Hub authorization, model resolution, budgets, and canonical data ownership remain outside Dify.
