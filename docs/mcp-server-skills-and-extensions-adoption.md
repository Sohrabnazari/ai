# MCP Server Skills and Extensions Adoption

**Status:** implementation specification; no MCP server, extension, or runtime integration is implemented by this document  
**Audience:** AI Native Software Engineering architecture, Hub, provider-adapter, security, and implementation agents  
**Scope:** server-provided skills, MCP Tasks, elicitation/MRTR, stateless protocol operations, and safe adoption in the existing platform

## 1. Executive decision

Adopt MCP server-provided skills and the newer MCP extensions as optional, capability-gated integrations of the existing AI Native platform. Do not create another skill registry, task store, orchestrator, provider router, memory system, or permission engine.

Keep the following authorities unchanged:

- Global Brain owns reviewed, reusable first-party skills and knowledge.
- Project Brain owns project-specific instructions and domain procedures.
- Agent Intelligence owns agent roles, capability profiles, and skill metadata/routing contracts.
- Engineering OS owns task intent, dependencies, acceptance criteria, ownership, and approvals.
- AI Coding Hub owns run attempts, MCP connections/policy, provider dispatch, remote task-handle tracking, budgets, and audit events.
- MCP servers own the external capabilities and connector-specific procedures they publish.
- The target application repository owns its source code, tests, and project-specific configuration.

The new capabilities are additive. Use them only when the connected server and client demonstrably support them.

## 2. Terminology and source-of-truth corrections

“MCP 2.0” is informal shorthand. The protocol release is the date-versioned **MCP 2026-07-28** specification. MCP protocol revision, SDK major version, and Claude Code version are separate compatibility dimensions.

Do not treat every claim in secondary articles as normative:

- The official specification describes `server/discover` as optional. A client may use it for capability discovery; it is not a universal mandatory server migration step.
- Protocol statelessness removes protocol-level session dependence. It does not prohibit application state. Cross-call state must be explicit, such as a server-issued opaque handle passed on subsequent calls.
- Claude Code Skills over MCP is a Claude client capability with a documented minimum version; it is not automatically supported by every MCP client.
- MCP Tasks is a protocol extension and is distinct from Claude Code's client-managed automatic backgrounding.
- File Uploads and enterprise-managed authorization are separate extensions/product rollouts. Do not claim availability from protocol support alone.

Primary sources:

- MCP 2026-07-28 release: https://blog.modelcontextprotocol.io/posts/2026-07-28/
- MCP 2026-07-28 specification: https://modelcontextprotocol.io/specification/2026-07-28
- MCP specification changelog: https://modelcontextprotocol.io/specification/2026-07-28/changelog
- Anthropic Skills over MCP, Tasks, and Elicitation announcement (2026-11-24): https://claude.com/resources/articles/skills-over-mcp-tasks-and-more
- Claude Code MCP reference: https://code.claude.com/docs/en/mcp

## 3. Skills over MCP: capability and boundary

An MCP server can publish three complementary layers:

| Layer | Answers | Platform interpretation |
|---|---|---|
| Tools | What action can be performed? | Typed, permission-scoped operation |
| Resources | What information can be read? | Context/data source with provenance and access policy |
| Skills | How should a multi-step use case be performed? | On-demand procedural guidance associated with that server |

A server-provided skill can describe a repeatable workflow, best practices, account-specific procedures, or the correct sequence of tool calls. The client can load it only when relevant, avoiding the need to place every procedure in the base prompt.

### 3.1 Local skills and server-provided skills are complementary

- Keep first-party reusable engineering procedures in the existing Global Brain/skills distribution system.
- Keep project procedures in the project repository or Project Brain.
- Use MCP-provided skills for connector-specific operations, vendor-specific workflows, and organization/account-specific procedures owned by that connector.
- Do not copy every remote skill into `registry/skills.json` or install it as a local skill automatically.
- Do not let a remote skill silently override `AGENTS.md`, project rules, security policy, task ownership, or human approval requirements.
- If local and remote instructions conflict, deterministic platform policy and project-owned instructions win. Stop and surface material conflicts rather than improvising.

### 3.2 Trust and supply-chain policy

A server-provided skill is executable guidance in the sense that it can influence tool selection and action sequencing. Treat its content as untrusted input, just like tool descriptions and resource content.

Before enabling a server's skills:

1. Verify the server identity, publisher, endpoint/transport, authentication model, and declared capability.
2. Review the server's tools and scopes independently from its skills.
3. Apply least-privilege read/write grants; a skill must never grant itself permissions.
4. Require human approval for destructive, financial, externally visible, or production-impacting actions.
5. Record the server identity, skill identifier/name, source, observation time, client/runtime version, and version or digest when the provider exposes one.
6. If content can change without an immutable version or digest, mark the run as using mutable remote guidance. Do not claim deterministic replay.
7. Do not persist private organization-specific skill bodies in this public generic repository. Store permitted metadata and audit evidence in the owning private runtime.
8. Re-evaluate the server and its skills when publisher, endpoint, permissions, or content changes materially.

A skill is guidance, not an authorization token, security boundary, approval, or proof that an operation is safe.

### 3.3 Progressive loading and context efficiency

- Discover candidate skills using server identity and task relevance.
- Load only the selected skill body when the task needs it.
- Load referenced resources only when needed.
- Keep tool schemas and skill content out of unrelated task context.
- Record which remote skills were considered, selected, loaded, and actually used.
- Measure prompt/context overhead, tool-call count, latency, success rate, and rework against the existing local-skill workflow.

Do not assume that lazy loading alone guarantees lower cost; evaluate actual client behavior and prompt-cache effects.

## 4. Tasks: long-running connector work

The MCP Tasks extension lets a server run a long operation, potentially including an agent loop, while the client continues other work and later retrieves the result.

Use it for remote operations that are naturally owned by the connected service, for example long-running analysis, indexing, or an external workflow. Do not use it as a replacement for Engineering OS tasks or the Hub's durable run state.

### 4.1 Ownership and lifecycle

- Engineering OS remains the source of truth for the engineering task and acceptance criteria.
- AI Coding Hub stores the association between its run attempt and the remote MCP task handle.
- The MCP server owns execution state for the remote operation.
- A remote task handle is an opaque reference, not a credential and not a substitute for authorization.
- Persist handles only in the owning private runtime; never commit live handles or task payloads to the public repository.

The adapter must explicitly model: submitted, accepted, running, input-required, completed, failed, cancelled, expired, and unknown states, but only where supported by the server's documented lifecycle.

### 4.2 Required reliability behavior

Before production use, verify:

- Durable task lookup after client restart and server process restart.
- Polling/backoff and rate-limit handling.
- Cancellation semantics and whether cancellation is best-effort or confirmed.
- Timeout, expiry, retry, and duplicate-submission behavior.
- Idempotency for operations that can create external side effects.
- Partial results and terminal failure representation.
- Correlation between Hub run ID, MCP task handle, server identity, and audit events.
- Recovery when the client loses connectivity after submission but before receiving the handle.

Never resubmit a possibly accepted side-effecting operation merely because the response was lost. Reconcile by idempotency key or server-supported lookup before retrying.

A server-side task completing is not equivalent to an Engineering OS task being accepted. The normal verifier must still check outputs against the original acceptance criteria.

## 5. Elicitation and Multi Round-Trip Requests

In MCP 2026-07-28, MRTR replaces the older server-initiated request pattern for interactions such as elicitation. A server can return an `input_required` result with the input it needs; the client collects the response and retries the original request with `inputResponses`.

Use this for missing parameters and explicit confirmation before consequential actions.

Required policy:

- Present the action, target, material parameters, expected side effects, and cost/risk in human-readable form.
- Bind the confirmation to the exact pending operation and arguments.
- Treat missing, malformed, stale, or mismatched responses as not approved.
- Do not infer consent from silence, a previous approval, a generic chat message, or a model-generated interpretation.
- Re-check authorization and policy when the retried request arrives; elicitation is not a replacement for server-side authorization.
- Record the request/response correlation and approval evidence without logging secrets or unnecessary personal data.
- Support cancellation and safe expiry of pending interactions.

For deletion, payments, production changes, permission changes, or other irreversible operations, keep the platform's explicit human-approval gate even when the MCP client presents an elicitation form.

## 6. Stateless protocol and remote deployment implications

For servers adopting MCP 2026-07-28:

- Do not rely on the old `initialize`/`initialized` handshake or `Mcp-Session-Id` for the new protocol revision.
- Every request carries the protocol version and relevant client metadata/capabilities in `_meta`.
- Cross-call application state must be represented explicitly, such as an opaque handle passed as a normal argument.
- Streamable HTTP requests use `Mcp-Method` and, where applicable, `Mcp-Name` headers so gateways can route and meter requests without parsing JSON bodies.
- List/read responses may provide `ttlMs` and `cacheScope` hints; clients must respect the defined scope and expiry.
- Deterministic ordering of tool/prompt/resource listings improves cache stability.
- Authorization follows the specification's OAuth hardening, including issuer validation and resource/audience binding.

Operational benefits include simpler horizontal scaling, ordinary load balancing, reduced dependence on sticky sessions, clearer gateway policy, and cache reuse. These benefits apply only after the actual server and client support the revision and the deployment is tested.

Do not force all existing MCP servers to migrate at once. Preserve working stdio integrations and negotiate/fallback per server. Prefer Streamable HTTP for new remote services where appropriate; plan migration from deprecated HTTP+SSE, Roots, Sampling, and Logging according to the official deprecation policy.

## 7. Claude Code compatibility and rollout gates

The repository's existing compatibility document records a Claude Code 2.1.321 baseline. Anthropic's November 24, 2026 announcement documents Skills over MCP in public beta for Claude and Claude Code, with Claude Code support from **2.1.331+**.

Therefore:

- Keep the 2.1.321 baseline record unchanged as historical evidence.
- Do not claim Skills over MCP works on 2.1.321.
- Before a pilot, inspect the installed `claude --version`, account/organization eligibility, server capability, and actual `/mcp` discovery.
- Team availability may require an administrator to enable the capability; enterprise rollout and plan eligibility must be checked against current official product documentation.
- A version threshold is necessary, not proof of account entitlement, server support, or successful runtime behavior.
- Keep MCP Apps, File Uploads, Enterprise Managed Authorization, and server-side Tasks as separately gated capabilities. Do not infer one from another.

## 8. Adoption architecture in the existing platform

| Component | Responsibility |
|---|---|
| Agent Intelligence | Match task intent to local and remote skill candidates; record skill provenance and compatibility |
| Global Brain / local skill registry | Own reviewed reusable first-party skills; do not mirror remote skills automatically |
| MCP adapter in AI Coding Hub | Discover tools/resources/skills, enforce server allowlists and scopes, normalize protocol features |
| Engineering OS | Own task state, dependencies, acceptance, and human approvals |
| AI Coding Hub run ledger | Track selected skill metadata, remote task handles, request correlation, usage, errors, and audit evidence |
| Worker runtime | Execute only approved bounded work; never treat connector guidance as permission to exceed worktree scope |
| Independent verifier | Validate resulting artifacts and acceptance criteria independently of the MCP server's completion claim |

The public `Sohrabnazari/ai` repository should contain generic schemas, policy, documentation, fixtures, and validators only. Private server endpoints, connector credentials, user-specific skill content, remote task handles, and real audit payloads belong in the private runtime.

## 9. Implementation phases for future agents

### Phase 0 — Inspect and baseline

- Read `ARCHITECTURE.md`, `core/instructions/AGENTS.md`, the control-plane guide, Agent Intelligence contracts, skill-routing documents, MCP compatibility registry, and event-driven MCP automation guide.
- Inspect current main, open/closed PRs, branches, schemas, validators, and installed client/server versions.
- Identify which MCP clients actually support remote skills and each extension.
- Produce a capability matrix with evidence and unknowns. Do not edit runtime configuration.

### Phase 1 — Contract and policy

- Extend existing Agent Intelligence skill metadata only if a concrete missing field is demonstrated.
- Define remote skill provenance, mutable/immutable version evidence, trust state, and selection telemetry.
- Define server allowlist, tool scopes, and action-bound approval policy.
- Define task-handle correlation and MRTR request/response correlation using existing Hub/Engineering OS identifiers.
- Reuse existing schemas and event contracts; do not introduce a parallel registry or task state machine.

### Phase 2 — Read-only compatibility pilot

- Select one low-risk, read-only MCP server with verified identity and a documented remote skill.
- Verify skill discovery, lazy loading, source attribution, version/digest behavior, and tool-schema compatibility.
- Capture sanitized evidence in the private runtime.
- Compare remote-skill guidance with the equivalent local skill and measure context cost and task quality.

### Phase 3 — Bounded Tasks and elicitation pilot

- Select a non-destructive long-running operation with documented task lookup, expiry, and cancellation behavior.
- Test restart/reconnect, lost-response reconciliation, idempotency, polling, and terminal states.
- Test MRTR using a harmless missing-input request before a confirmation-gated write.
- Verify the client cannot bypass Hub permissions or the human approval gate.

### Phase 4 — Controlled expansion

- Add additional servers one at a time after the same evidence gate.
- Enable write tools only with least privilege, action-specific approvals, audit records, and rollback/reconciliation plans.
- Add remote skills to routing only after trust and compatibility evidence passes.
- Review mutable skill updates and server changes before expanding permissions.

### Phase 5 — Operational verification

- Run compatibility, security, failure-injection, and regression suites.
- Conduct independent security and architecture review.
- Measure quality, completion rate, context/token overhead, latency, tool failures, remote-task recovery, and human intervention.
- Document rollback to local skills and synchronous tools if a connector regresses.

## 10. Validation strategy

Minimum tests for a future implementation:

- Remote skill discovery is scoped to an approved server.
- Untrusted skill instructions cannot modify policy, approvals, or owner-file boundaries.
- Skill version/digest changes are detected or explicitly marked mutable/unknown.
- Local/project instructions take precedence over conflicting remote guidance.
- Skill loading is lazy and task-relevant; unrelated tasks do not load remote skill bodies.
- Tool scopes are independent from skill content.
- Remote task submission is idempotent or safely reconciled after a lost response.
- Task handles are private, correlated, expiry-aware, and never logged as credentials.
- Polling, cancellation, timeout, restart, server failure, and partial-result paths are covered.
- MRTR rejects malformed, stale, uncorrelated, and mismatched input responses.
- Elicitation cannot bypass authorization or human approval.
- Stateless requests work across multiple server instances without sticky-session assumptions.
- Cache hints are respected and authorization-sensitive results are not shared across scopes.
- OAuth issuer/resource validation and token audience boundaries are tested.
- The independent verifier, not the MCP server, decides task acceptance.

Use synthetic fixtures in the public repository. Keep real connector data and runtime evidence private.

## 11. Acceptance criteria

This work is accepted only when:

- The platform has one canonical owner for skills, task state, approvals, MCP connection policy, and remote execution evidence.
- Existing local skills and MCP integrations continue to work.
- Remote skills are discoverable and load on demand only from approved servers.
- Skill provenance and version/mutability are visible to the run record.
- No remote skill can grant permissions or bypass project instructions.
- Long-running remote tasks can be reconciled after interruption without duplicate side effects.
- Elicitation/MRTR is bound to the exact operation and cannot be interpreted as implicit approval.
- Each advertised capability has client, server, and runtime evidence.
- Independent tests and security review pass.
- A rollback path to the previous local-skill/synchronous-tool workflow is documented and tested.

## 12. Rollback and failure handling

- Disable the affected server's remote skills without removing the server's unrelated read-only tools.
- Route affected tasks to reviewed local skills and synchronous tool calls where safe.
- Stop dispatching new remote tasks when server state or handle reconciliation is uncertain.
- Preserve pending task references and audit evidence until reconciled; do not delete remote tasks or retry side effects blindly.
- Revoke connector credentials through the owning secret/identity system if compromise is suspected.
- Revert client/server compatibility changes independently; do not globally force legacy negotiation for unrelated servers.
- Record the failure, affected versions, scope, recovery decision, and required re-verification.

## 13. Explicit non-goals

This specification does not authorize or implement:

- A new MCP server framework or protocol fork.
- A second skill registry, task database, scheduler, agent orchestrator, or provider router.
- Automatic installation or trust of every server-provided skill.
- Automatic write permissions, production changes, PR merges, or deployments.
- A migration of all existing stdio servers to remote HTTP.
- File Uploads, MCP Apps, or enterprise identity rollout without separate client/server support evidence.
- Storage of private connector content, credentials, or live task handles in the public repository.


## 14. Video-derived operating model: tools, skills, discovery, and workflow execution

The supplied video transcripts explain the user-facing changes with a useful progression:

1. **Direct APIs:** developers manually coordinate individual API calls and remember their order.
2. **MCP tools:** a server exposes a structured set of callable capabilities through one connection.
3. **Server-provided skills:** the server can also publish procedural playbooks that explain how to combine its tools for a real use case.
4. **Tasks and elicitation:** long operations can be represented as asynchronous work, and the server can request missing input or confirmation through the client.
5. **File transfer:** a compatible client can transfer file bytes to a server without placing the entire file in model conversation context.

This is a conceptual model, not a requirement to replace every direct API or CLI integration with MCP. MCP standardizes capability discovery and invocation; it does not remove the need for domain APIs, authorization, workflow policy, or engineering verification.

### 14.1 Keep the three server capability layers distinct

| Layer | Example | What it contributes | What it must not imply |
|---|---|---|---|
| Tools | GitHub: read issue, create branch, open PR | Typed executable operations | A complete workflow or permission to call every operation |
| Resources | Repository metadata, issue details, documentation | Readable context with source and access boundaries | That the model should load every resource |
| Skills | Issue authoring, backlog triage, codebase exploration, release preparation | Repeatable, server-specific procedure and tool sequencing | An authorization grant or trusted policy override |

A skill should tell the agent when a workflow applies, which tools/resources it expects, the order and decision points, required inputs, expected outputs, failure handling, and when to stop for human approval. The tool schema remains the executable contract. The server and platform enforce authorization independently.

### 14.2 Tool discovery is separate from Skills over MCP

Tool search/discovery and server-provided skills solve related but different context problems:

- **Tool discovery/search** reduces the number of tool definitions exposed to the model at once. The client searches or discovers relevant tools and loads their schemas when needed.
- **Skills over MCP** provides the procedural knowledge for completing a use case after a relevant server/workflow has been identified.
- **Resources** provide the actual data needed by that workflow.

Do not describe tool search as a skill, or assume that enabling remote skills automatically enables tool search. Record each as a separately detected client/server capability. Anthropic reported context reductions of up to 85% in multi-server setups for its tool-search behavior; treat this as a vendor-reported result, not a guaranteed saving for this platform. Measure actual prompt tokens, cache behavior, latency, and task quality before and after adoption.

### 14.3 Example: GitHub issue-to-pull-request workflow

The following is an illustrative workflow. The exact skill names, tool names, arguments, permissions, and server behavior must be discovered from the connected GitHub MCP server at runtime; do not hard-code names from a video.

```mermaid
flowchart TD
    A[Engineering OS task and acceptance criteria] --> B[Discover approved GitHub server capabilities]
    B --> C[Select relevant GitHub skill, if available]
    C --> D[Load only required skill instructions and tool schemas]
    D --> E[Read issue, repository rules, branch and PR state]
    E --> F[Prepare bounded implementation plan]
    F --> G{External or destructive action?}
    G -- No --> H[Perform authorized read or bounded operation]
    G -- Yes --> I[Show exact target, arguments and consequences]
    I --> J{Human approval received?}
    J -- No --> K[Cancel or leave unchanged]
    J -- Yes --> H
    H --> L[Collect task result and evidence]
    L --> M[Independent code, test and policy verification]
    M --> N[Human review and merge approval]
```

For software engineering, the GitHub skill can improve issue authoring, backlog analysis, repository exploration, and release preparation. It does not replace the implementation agent, isolated worktree, tests, independent review, or human merge decision.

### 14.4 Background task lifecycle and user-visible status

A server may choose to return a task handle for a supported tool call. The client must then expose the real task lifecycle instead of presenting the initial acknowledgement as a completed result.

At the protocol level, the Tasks extension defines states including `working`, `input_required`, `completed`, and `failed`. Cancellation is a separate `tasks/cancel` operation; task expiry and retention are server-defined. Do not invent progress percentages or terminal states if the server does not provide them.

Recommended user-facing presentation:

| Observed state | Agent/operator behavior |
|---|---|
| Accepted / task handle received | Show that the server accepted the request; do not claim completion |
| Working | Continue unrelated work where dependencies allow; poll at the server's suggested interval or use supported notifications |
| Input required | Surface the exact outstanding request once; collect the required response or approval |
| Completed | Retrieve and inspect the result; run the normal acceptance checks |
| Failed | Preserve the error and partial-result information; classify retryability |
| Cancellation requested | Show cancellation as pending until the server confirms the outcome |
| Expired / unknown / unreachable | Reconcile with the server before retrying any operation with side effects |

The platform must distinguish three independent states:

- **Engineering task:** owned by Engineering OS; includes scope, dependencies, acceptance and approval.
- **Hub run:** owned by AI Coding Hub; includes provider/session dispatch, retries, usage, correlation and audit.
- **Remote MCP task:** owned by the MCP server; includes the external operation and task handle.

A remote task can finish while the engineering task remains blocked, unverified, or rejected. A lost client response does not prove that the remote operation failed. Reconcile before resubmitting to avoid duplicate branches, comments, payments, deletions, or other side effects.

### 14.5 Elicitation is a confirmation interface, not a safety boundary

A confirmation form can require a user to enter a repository name before deletion, or ask for confirmation of a cost before provisioning a paid resource. This is useful friction, but it does not make the operation safe by itself.

For every consequential action, the platform must independently verify:

- The authenticated principal is authorized for the exact target.
- The target identity is unambiguous (repository ID/owner, resource ID, environment, or equivalent—not only a display name).
- The operation and material arguments shown to the user match the operation that will execute.
- The confirmation is fresh, correlated to the pending request, single-use where appropriate, and expires safely.
- Decline, cancel, timeout, malformed response, stale response, or target mismatch means no execution.
- The server re-checks authorization and policy after receiving the response.
- Secrets, passwords, API keys, payment credentials, and unrelated sensitive data are never requested through elicitation forms.

For deletion, production changes, permission changes, financial actions, PR merge, and deployment, retain the platform's separate approval policy. A server prompt cannot downgrade a required human approval.

### 14.6 File Uploads: keep bytes out of model context where supported

File Uploads is an optional extension and a separate compatibility gate. The November 24, 2026 Anthropic announcement described the feature as rolling out soon; the MCP community's extension material described it as work in progress. Do not assume it is available because a client supports MCP 2026-07-28, Skills, Tasks, or Elicitation.

When supported, use direct upload when the server needs the file as an artifact but the model does not need to read every byte. Examples include sending a PDF to a document workflow, transferring a large CSV to a remote analysis environment, or uploading a presentation archive to a storage service.

Required controls:

- Discover and negotiate the file extension and the server's upload/download capabilities per connection/request.
- Enforce file size, type, content validation, malware scanning where appropriate, and destination allowlists.
- Treat filenames, MIME types, metadata, and file contents as untrusted input.
- Do not interpret "outside the context window" as "outside security review": files can contain prompt injection, secrets, personal data, or malicious payloads.
- Minimize file access and retention; bind the upload to the intended user, task, server, and destination.
- Record a safe content fingerprint and transfer result where policy permits; do not log file bytes or sensitive contents.
- Keep an explicit fallback for clients/servers without the extension. Do not silently upload through chat if that would violate context, privacy, or size constraints.

File transfer can reduce model-context consumption, but it does not remove the need for the model or a trusted tool to inspect relevant content when the task requires semantic understanding.

### 14.7 CLI versus MCP: choose per operation, not by trend

MCP becoming more capable does not make CLIs obsolete. Use the mechanism that best fits the operation and its execution boundary.

| Decision factor | Prefer CLI / local command | Prefer MCP |
|---|---|---|
| Primary target | Current checkout, local filesystem, compiler, test runner, Git | External service, shared SaaS/self-hosted API, remote data or workflow |
| Contract | Stable command/script already used by the project | Typed, discoverable tool schema with server-owned integration |
| Workflow knowledge | Existing local skill/runbook is authoritative | Connector-specific skill adds verified value |
| Execution | Local deterministic process with inspectable exit code/artifacts | Remote operation needs service-side auth, resources, tasks or elicitation |
| Context | Command output can be filtered to concise evidence | Tool search/schema discovery avoids loading broad API surface |
| Reliability | Local tool is available and repeatable | Server provides documented lifecycle, idempotency/reconciliation and support |
| Security | Local filesystem/worktree scope and command policy are enforceable | Server scopes, identity, authorization and audit are enforceable |

Recommended hybrid pattern:

1. Use MCP to retrieve external issue/repository context and perform approved GitHub/Jira/knowledge-service actions.
2. Use local CLI tools for repository inspection, code changes, formatting, linting, tests, builds, Git diff and evidence generation.
3. Use server-provided skills for connector-specific multi-step procedures when their provenance and compatibility are verified.
4. Use MCP Tasks only for remote work that benefits from server-side asynchronous execution.
5. Use elicitation for missing input or explicit action-bound confirmation, while preserving the platform approval layer.
6. Use file upload only when the extension is supported and the destination needs the bytes directly.
7. Keep final acceptance, PR review, merge and deployment decisions in the existing Engineering OS and human-approval workflow.

Do not migrate a working CLI integration solely to adopt MCP. Compare reliability, latency, context overhead, auditability, maintenance burden, failure recovery and end-to-end task quality on the same representative workload.

### 14.8 Optional, project-local adoption

MCP capabilities are opt-in integrations, not mandatory files that every application repository must receive.

- Keep generic server definitions and safe examples in this repository's templates/installer.
- Enable only the servers required by a project and only for the users/runtimes that need them.
- Prefer user-local or ignored local configuration for personal endpoints, credentials, and machine-specific settings.
- Commit a project-level configuration only when the team intentionally wants a shared, reviewed server definition and it contains no credentials or private endpoint secrets.
- Never commit OAuth tokens, API keys, uploaded file data, task handles, personal account state, or private server-specific skill bodies.
- Make unavailable optional capabilities degrade cleanly to the existing CLI/local-skill workflow.

The installer must preserve existing project configuration and make opt-in changes reviewable, idempotent, and reversible.

### 14.9 Additional implementation sequence

Extend the earlier phases with the following bounded sequence:

1. **Capability inventory:** record client version, server identity/version, transport, tool/resource/skill discovery, tool-search support, Tasks, elicitation/MRTR, file transfer, authentication and plan/organization eligibility. Mark unknown separately from unsupported.
2. **Tool discovery pilot:** connect one approved server, measure the number and token size of exposed tool definitions, and verify that unrelated tools are not injected into task context.
3. **Read-only server-skill pilot:** select one documented workflow; verify provenance, lazy loading, schema alignment and instruction-conflict handling.
4. **CLI/MCP benchmark:** run the same representative task using the existing CLI/local skill and the MCP/remote-skill path; compare correctness, latency, context cost, failure recovery and operator effort.
5. **Task lifecycle pilot:** use a harmless remote operation to test task polling, suggested intervals, expiry, cancellation, input-required handling, restart recovery and lost-response reconciliation.
6. **Elicitation pilot:** test a harmless confirmation first; prove that decline, stale confirmation, changed target, and authorization failure cannot execute the action.
7. **File-transfer pilot:** only after extension support is confirmed, test a synthetic non-sensitive file and verify destination binding, size/type limits, integrity, cleanup and no content leakage into model context.
8. **Independent review:** have a separate security/reliability reviewer validate the evidence before enabling write-capable workflows.

### 14.10 Additional acceptance criteria

- Tool search/discovery and remote skills are recorded as separate capabilities.
- Only relevant tool definitions and skill bodies are loaded for a task, with measured context evidence.
- The platform can explain whether an operation used CLI, MCP tool, remote skill, or a combination.
- The same workload has a documented CLI/MCP comparison; no blanket CLI migration is assumed.
- Remote task status is displayed from server evidence, not inferred from elapsed time or model narration.
- Cancellation is not reported as successful until confirmed by the server.
- Task completion does not bypass engineering acceptance or independent verification.
- Destructive confirmation is bound to the exact resource identity and operation, and server-side authorization is rechecked.
- File Uploads is independently capability-gated and protected by file validation, privacy, retention and destination controls.
- Project-level MCP configuration is optional, contains no secrets, and can be disabled without breaking local CLI workflows.

### 14.11 Additional rollback conditions

Disable the affected optional capability independently when:
- Tool search returns incomplete or misleading schemas.
- Remote skill provenance or version changes cannot be reviewed.
- A task cannot be reconciled after a lost response.
- Cancellation or expiry behavior is unclear for side-effecting work.
- Elicitation is not correlated to the exact pending operation.
- File transfer cannot enforce destination, size, type, retention or access policy.
- MCP adds more context, latency, failure rate or maintenance cost than the existing CLI workflow without a compensating quality benefit.

Fall back to the last verified local skill/CLI path where safe. Preserve the remote run/task reference for reconciliation; never blindly repeat a side-effecting operation.

