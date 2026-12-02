# Research assessment: agent orchestration candidates

**Assessment snapshot:** 2026-11-29. Findings are based on upstream repository documentation, not independent runtime tests. Recheck features, license, release state, and deployment requirements at the exact pinned commit before a pilot.

## 1. Loop Engineering

Upstream: https://github.com/cobusgreyling/loop-engineering

A collection of practical patterns, starter configurations, and CLI tooling for repeatable coding-agent loops. Documented patterns include daily triage, thin execution loops, PR babysitting, CI sweeps, dependency sweeps, changelog drafting, post-merge cleanup, and issue triage. Its CLI supports multiple coding-agent CLIs, including Codex and OpenCode.

**Fit:** continuous repository operations. It complements the Engineering OS and Hub; it should not become the authoritative task manager or general-purpose control plane.

**Decision:** adopt the patterns and pilot the CLI in a non-critical repository. Start with report-only issue, CI, dependency, and changelog reports. Move to assisted execution only after the verifier is consistently correct. Unattended writes remain disabled until policy, budget, and rollback are proven.

**Risks:** scheduled loops can multiply token/API costs; a bad verifier can repeat incorrect actions; provider CLI behavior can drift. Require per-loop budgets, run limits, allowlisted tools, audit, cancellation, and human escalation. Upstream declares MIT; verify the pinned revision and dependencies.

## 2. Open SWE / Robin

Upstream: https://github.com/langchain-ai/open-swe

The upstream repository now presents the project as Robin: an asynchronous coding-agent system that can investigate a repository, implement and validate a change, prepare a PR, review PRs, monitor CI, and respond to feedback. Its documented architecture uses Deep Agents capabilities (planning, filesystem/shell tools, skills, subagents) and LangGraph durable execution/thread state, with configurable sandbox providers.

**Fit:** coding-execution boundary: issue/task input → isolated workspace → plan and implementation → verification → patch/PR artifacts. It is not a replacement for Engineering OS or Global Brain.

**Decision:** prototype one issue-to-PR flow behind a provider-independent coding adapter. Keep Engineering OS and Hub contracts authoritative.

**Risks:** active development and compatibility changes; documented as-is deployment depends on LangSmith Managed Deep Agents, while self-hosting may require adapting the runtime; coding sandboxes can have broad GitHub, shell, and network access. Restrict repository scopes, secrets, egress, and writable paths. Local execution does not provide the same isolation as a cloud sandbox. Upstream declares MIT for Robin code; vendor-directory licensing differs.

## 3. Agent Squad

Upstream: https://github.com/2FastLabs/agent-squad

A multi-language orchestration library (including Python and TypeScript) focused on classifying requests and routing them to specialized agents. Documented capabilities include conversation context, pluggable classifiers/storage/retrievers, streaming, and a supervisor pattern for coordinating subagents.

**Fit:** optional request router or specialist dispatcher in the AI Coding Hub. It may route work to a researcher, repository analyst, planner, reviewer, or another specialist.

**Decision:** compare it with a lightweight custom dispatcher. Adopt only if routing/context/supervisor behavior reduces implementation and maintenance cost without creating a second task lifecycle.

**Risks:** misrouting, duplicated context, and unnecessary parallelism can increase cost. Verify exact license, package maintenance, supported runtimes, and dependency footprint before pinning.

## 4. Ruflo

Upstream: https://github.com/ruvnet/ruflo

An agent meta-harness for coding environments such as Claude Code and Codex, exposed through CLI and MCP integration. Its documented surface includes agents, hooks, skills, memory features, daemon behavior, workflow coordination, and usage/run monitoring.

**Fit:** reference implementation and optional developer harness. Useful patterns may include MCP wiring, lifecycle hooks, coordination, and run inspection. It overlaps with the planned Hub and existing Brain/AgentMemory design.

**Decision:** sandbox only. Test a minimal plugin/MCP path and inspect installed hooks, permissions, and memory behavior. Prefer extracting a small, understood pattern over making Ruflo mandatory.

**Risks:** broad feature surface overlaps with Hub, Engineering OS, and AgentMemory; hooks and MCP tools inherit host permissions; multiple memory stores can fragment knowledge. Audit tool allowlists, filesystem/network access, telemetry, cost accounting, dependencies, and uninstall behavior. Upstream declares MIT; audit transitive and generated/vendor components.

## Cross-project conclusion

- Loop Engineering: recurring operations.
- Open SWE / Robin: coding execution.
- Agent Squad: optional intent routing.
- Ruflo: optional harness and integration patterns.

Do not operate all four as competing orchestration systems. The platform owns stable contracts and policy; frameworks remain replaceable adapters.

## Sources

- https://github.com/cobusgreyling/loop-engineering
- https://github.com/langchain-ai/open-swe
- https://github.com/2FastLabs/agent-squad
- https://github.com/ruvnet/ruflo
