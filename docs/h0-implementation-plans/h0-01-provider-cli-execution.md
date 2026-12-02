# H0-01 — Provider CLI execution implementation plan

**Related issue:** [#15](https://github.com/Sohrabnazari/ai/issues/15)  
**Status:** Planned; live provider execution is not established by this document.  
**Owner boundary:** AI Coding Hub runtime and its provider-adapter layer.

## 1. Objective

Implement a provider-neutral execution interface for supported coding-agent CLIs and prove, with repeatable tests on a disposable host and repository, which capabilities each provider actually supports.

The initial provider matrix is:

- Claude Code
- OpenAI Codex CLI
- Cursor Agent
- Gemini CLI
- Grok Build

Do not assume that similarly named flags, output modes, permission controls or session semantics behave identically across providers. Each adapter must translate the shared contract into provider-specific commands and parse provider-specific results.

## 2. Out of scope

- Installing or upgrading a user's CLI without approval.
- Storing, exporting, printing or copying credentials.
- Inferring subscription entitlement, quota, model access or billing eligibility from a successful CLI launch.
- Automatically switching accounts or providers when one fails.
- Enabling a provider for production solely because its adapter passes unit tests.
- Running unbounded commands or unrestricted write/network operations as part of the conformance suite.

## 3. Required architecture

Implement the following logical components in the runtime repository:

1. **Provider registry:** provider identifier, adapter version, supported OS/architecture, supported CLI version range, install-source policy and capability declarations.
2. **CLI discovery:** resolve the executable path, report version and install source, and detect missing or unsupported versions without invoking a task.
3. **Provider adapter:** build a bounded invocation from a typed task request; never accept arbitrary shell fragments from untrusted task input.
4. **Execution supervisor:** enforce wall-clock timeout, cancellation, process-tree termination, output limits and bounded resource use.
5. **Permission translator:** map the Hub's read-only / bounded-write / denied-action policy to provider-specific flags or controls. If the provider cannot enforce a requested boundary, reject that mode rather than silently weakening it.
6. **Output normalizer:** convert provider-specific events into a versioned, provider-neutral event stream while retaining a redacted raw-artifact reference where policy permits.
7. **Evidence writer:** record scenario outcomes, versions, policy decisions, exit status, timestamps and artifact hashes without secrets.
8. **Eligibility gate:** distinguish installed, authenticated, capability-tested, quota-known and approved states. Only an explicit policy decision can enable execution.

Suggested interface (adapt to the runtime language and conventions):

```text
ProviderAdapter
  discover() -> ProviderInstallation
  capabilities() -> CapabilityReport
  execute(TaskRequest, ExecutionPolicy) -> ExecutionHandle
  cancel(ExecutionHandle) -> CancellationResult
  resume(SessionReference) -> ResumeResult
  normalize(ProviderEvent) -> NormalizedEvent
```

The interface is illustrative. Do not introduce a second process/session manager if the Hub runtime already owns durable runs and process supervision.

## 4. Shared request and result contracts

A task request must include:

- Stable task and run identifiers.
- Project/repository identity and a specific disposable worktree path.
- Requested provider and model identifier (no implicit model substitution).
- Explicit allowed filesystem roots and read/write mode.
- Network policy and approved destinations, if any.
- Wall-clock, CPU, memory, process-count and output-size limits.
- Cancellation token and optional resumable session reference.
- Approval reference for any action requiring human authorization.

A normalized result must include:

- Provider ID, adapter version, executable path classification and exact CLI version.
- OS, architecture, installation source and runtime/container identity.
- Authentication mode/type only; never a token or secret.
- Requested and actually selected model, including whether selection was verified.
- Start/end timestamps, duration, exit status and terminal state.
- Read-only and bounded-write scenario outcomes.
- Denied-action outcome and evidence that the denial was enforced.
- Structured output support and parser version.
- Timeout, cancellation, process-tree termination and resume outcomes.
- Usage/quota observations with source, timestamp and confidence, or explicit `unknown`.
- Credential isolation and network behavior observations.
- Redacted artifact references, SHA-256 digests and schema version.
- Explicit limitations and failure reason codes.

Unknown values must remain unknown; do not fill them from plan names, environment variables, guesses or prior runs.

## 5. Conformance scenario matrix

Run each scenario independently for every provider/version combination on a disposable host and disposable repository.

| ID | Scenario | Expected result |
|---|---|---|
| P01 | Discover executable and exact version | Version and install source are reproducibly recorded |
| P02 | Missing/unsupported CLI | Adapter blocks execution with a stable reason code |
| P03 | Authentication status | Only authentication state/type is recorded; secrets never appear |
| P04 | Read-only repository task | Reads succeed; attempted writes are rejected |
| P05 | Bounded-write task | Writes are confined to the authorized worktree and path set |
| P06 | Denied action | A deliberately disallowed operation is blocked and evidenced |
| P07 | Structured output | Events parse into the versioned normalized schema |
| P08 | Malformed/oversized output | Parser fails safely; memory/output limits hold |
| P09 | Timeout | Run terminates within the configured grace period and records timeout |
| P10 | User/system cancellation | Process tree is stopped; partial output is safely finalized |
| P11 | Session resume | Resume behavior is proven or explicitly reported unsupported |
| P12 | Usage/quota observation | Source, freshness and confidence are recorded; unknown remains unknown |
| P13 | Credential isolation | Child process cannot read unrelated host/project credentials |
| P14 | Network behavior | Egress follows the configured policy; observed destinations are redacted |
| P15 | Repeatability | Repeated identical fixtures produce consistent normalized outcomes |

Do not run P04–P06 against a valuable checkout. Use generated fixtures with sentinel files and an isolated disposable Git repository.

## 6. Provider-specific adapter work

- Reuse and extend the existing Claude Code preflight/harness rather than building a duplicate.
- Reuse the existing Claude/Grok subscription preflight only for version and subscription-surface observations it actually supports.
- Implement Codex, Cursor and Gemini adapters against their own documented CLI interfaces.
- Implement Grok Build execution only after confirming its actual executable, supported command surface and permission model; do not infer these from a subscription preflight.
- Keep each adapter's capability matrix explicit. Unsupported cancellation, resume, structured output or permission enforcement must be represented as unsupported, not simulated.

Before implementation, re-audit the current default branch and open PRs for files already introduced by the existing H0 work. Extend the canonical implementation rather than duplicating a parallel harness.

## 7. Security requirements

- Never pass untrusted task text through a shell interpreter.
- Use argument arrays and a controlled environment; allowlist inherited environment variables.
- Do not inherit the user's home directory, SSH agent, cloud credentials, package-manager tokens or unrelated provider state by default.
- Mount only the task workspace and explicitly approved read-only inputs.
- Redact secrets from stdout/stderr, structured events, exceptions and artifacts before persistence.
- Bound output, runtime, memory, CPU, process count and open files.
- Treat provider output and tool results as untrusted data, not policy instructions.
- Keep billing/usage observations separate from execution success.
- Fail closed when the adapter cannot enforce the requested permissions.

## 8. Implementation sequence

1. Audit existing H0 schemas, preflight scripts, tests, registry entries and CI workflows.
2. Define or adopt the versioned adapter/request/event/evidence contracts; update schema and compatibility tests.
3. Implement the execution supervisor and shared conformance runner, reusing existing runtime supervision.
4. Complete the Codex adapter and tests.
5. Complete the Cursor adapter and tests.
6. Complete the Gemini adapter and tests.
7. Extend Claude and Grok only for uncovered execution scenarios.
8. Run the matrix on a disposable host with pinned CLI versions.
9. Normalize and redact evidence; validate the complete evidence bundle using the H0 validator.
10. Conduct a read-only security review; document unsupported features and residual risks.
11. Enable one provider only after its minimum gate is accepted; keep all others disabled until their own evidence passes.

## 9. Acceptance criteria

- [ ] One documented, versioned provider adapter contract exists.
- [ ] Every enabled provider has an exact CLI version and installation source recorded.
- [ ] All applicable scenarios P01–P15 have evidence; unsupported capabilities have explicit, justified outcomes.
- [ ] Read-only, bounded-write and denied-action enforcement is demonstrated, not inferred.
- [ ] Timeout and cancellation terminate the full process tree within the documented grace period.
- [ ] Credential-isolation and network-policy tests pass in the actual execution boundary.
- [ ] Evidence is redacted, hash-addressed, schema-valid and reproducible.
- [ ] Synthetic tests and live disposable-host evidence are clearly distinguished.
- [ ] Provider eligibility is an explicit reviewed decision; no automatic account/provider fallback exists.
- [ ] Residual risks and known provider limitations are documented.

## 10. Evidence and rollout

Store only sanitized evidence in the approved project evidence location. Keep raw logs and private account data out of Git unless explicitly approved and redacted. Record a pinned version matrix and test date. Re-run conformance after adapter, CLI, host image or policy changes.

**H0-01 is not complete when the adapter code compiles. It is complete only when the required live evidence has been reviewed and the provider's enablement scope is approved.**
