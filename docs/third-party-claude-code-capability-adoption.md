# Third-Party Claude Code Capability Adoption

**Status:** documentation-only adoption specification; no third-party package installation is implied  
**Snapshot:** 2026-12-11  
**Audience:** future implementation agents, engineering owner, architecture advisor and reviewers  
**Scope:** the third-party Claude Code plugins, skill collections and engineering workflows evaluated in the December 2026 discussion

## 1. Purpose

Define how this repository evaluates and adopts external Claude Code plugins and skills without creating a second agent platform.

The target is not to install the largest collection of tools. It is to selectively reuse proven capabilities that improve engineering outcomes while preserving the existing owners for:

- task lifecycle and orchestration;
- agent identity, responsibilities and permissions;
- skill discovery, routing and evaluation;
- memory, Brain ingestion and knowledge promotion;
- code review, testing and independent verification;
- Git worktrees, publication and human approval.

External projects are optional capability sources. They are not platform authorities, and their installation must not silently change project permissions, hooks, memory retention, task state, or delivery policy.

## 2. Existing architecture and canonical owners

The repository already provides the following capabilities. Future agents must extend these owners rather than build parallel systems.

| Concern | Existing owner | Adoption constraint |
|---|---|---|
| Shared engineering rules | `core/instructions/AGENTS.md` | External instructions must not override repository or project policy |
| Agent roles and contracts | Agent Intelligence architecture and registry | Do not import a competing role taxonomy or provider-specific identity model |
| Skill catalog | `registry/skills.json` and `skills/` | Audit and extend existing skills before adding another registry |
| Skill/model selection | Model-skill routing architecture and evaluation | External skill metadata must be adapted to the existing contracts |
| Task/run state | Engineering OS and canonical task state machine | No plugin may become a second task database or orchestrator |
| Execution and dispatch | AI Coding Hub / supervised worker contracts | External subagent tools are execution adapters, not a new control plane |
| Memory and knowledge | Brain and memory/ingestion contracts | Do not create a second authoritative memory store |
| Review and verification | `skills/review-loop`, supervised review skills, hooks and evidence contracts | External review capabilities remain advisory until independently verified |
| Permissions and publication | Existing safe-operation rules and human approval gates | No automatic push, merge, release, deployment or permission broadening |

The skill registry is the canonical inventory; read `registry/skills.json` for its current contents rather than copying a fixed skill count into this policy. Registration is not proof that a skill is installed, compatible or evaluated in every runtime.

## 3. Adoption principles

1. **One owner per concern.** An external tool may provide an adapter or workflow, but it must not take ownership of a concern already assigned to the platform.
2. **Skills before new services.** Prefer portable `SKILL.md` procedures for reusable knowledge. Use plugins when lifecycle hooks, UI, tool integration or runtime behavior is genuinely required.
3. **Single-agent first.** Add subagents only when task decomposition, parallelism or independent review demonstrably improves the result.
4. **Progressive adoption.** Start with one capability, one test repository and one representative task. Do not install entire bundles by default.
5. **Pinned and reviewable inputs.** Record source, revision/version, license, installation scope, dependencies, permissions and rollback procedure.
6. **Least privilege.** Inspect every hook, shell command, network call, MCP server, file access and settings mutation before installation.
7. **Human-controlled changes.** Require explicit approval before changing shared settings, permissions, hooks, credentials, Git publication or production operations.
8. **Evidence over claims.** A README, marketplace listing or successful installation is not evidence of compatibility or engineering value.
9. **No hidden workstation coupling.** User-level plugins must not be required for ordinary local testing or project operation.
10. **No automatic memory promotion.** External output is untrusted input; knowledge enters the Brain only through the existing provenance and promotion workflow.

## 4. Evaluated capability catalog

The following decisions are based on the capabilities and overlap identified during the discussion. They are adoption decisions, not claims that the tools have been installed or tested on the developer workstation.

### 4.1 Adopt as bounded candidates

| Candidate | Useful capability | Fit with this platform | Decision and conditions |
|---|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | Brainstorming, planning, TDD, debugging and collaboration skills | Reinforces the design → plan → implement → verify → review sequence | **Selective evaluation only.** Keep the kit's worktree/task ownership authoritative; do not activate competing worktree instructions or duplicate existing skills |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | Minimal-change/YAGNI engineering guidance plus optional lifecycle hooks and task ledger | Strengthens inspect-before-change and smallest-complete-diff discipline | **Skill-only pilot first.** Keep the full plugin opt-in because its hooks, ledger, statusline and optional webhook overlap existing platform owners |
| [Subagents Pane](https://www.aitmpl.com/component/plugins/productivity/subagents-pane) | Visibility into active subagents and their work | Useful runtime observability for parallel Claude Code sessions | **Adopt as an optional UI adapter.** It must not become the task-state authority or be required by non-Claude providers |
| [Impeccable](https://github.com/pbakaus/impeccable) | Frontend design critique and implementation guidance | Complements frontend engineering skills where UI quality is in scope | **Adopt selectively.** Load only for frontend/UI tasks; do not add to backend or general task context |
| [Vercel Find Skills](https://github.com/vercel-labs/skills) | Search and discover reusable skills | Helps discover capabilities without installing large bundles | **Adopt as an optional discovery utility.** Discovery does not imply trust, installation or automatic activation |
| [Anthropic Skill Creator](https://github.com/anthropics/skills) | Create, revise and evaluate Claude skills | Fits the existing skill authoring and evaluation lifecycle | **Adopt as an authoring reference/tool.** Existing registry and evaluation contracts remain canonical |
| [Anthropic Webapp Testing](https://github.com/anthropics/skills) | Browser-based web application testing with Playwright | Can supplement existing Playwright/E2E workflows | **Adopt for web-app tasks after compatibility review.** Reuse the project's existing browser/test setup and avoid competing browser instances or duplicate test infrastructure |
| [Anthropic MCP Builder](https://github.com/anthropics/skills) | Design and implement MCP servers | Useful only when a real integration gap requires a new MCP server | **Adopt on demand.** First prove that an existing connector, CLI or skill is insufficient; follow MCP security and compatibility contracts |
| [Frontend Design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) | UI implementation guidance and design exploration | Already represented in `agent-skills-catalog`; use only for frontend tasks | **Keep as the existing portable skill.** Follow project design tokens, accessibility rules and component conventions |
| [Hookify](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify) | Generate project-local Markdown hook rules from explicit instructions or observed corrections | Useful for turning repeated corrections into opt-in guardrails | **Evaluate as a Claude-only plugin.** Review every generated regex/action; deterministic core security hooks remain authoritative |
| [Ralph Loop](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop) | Stop-hook-driven iterative work in one session | Complements but overlaps `skills/loop-harness` | **Evaluate only for bounded tasks.** Require explicit iteration, time and cost caps plus deterministic acceptance checks; never rely on a completion phrase alone |
| [Security Guidance](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/security-guidance) | Pattern warnings, LLM diff review and agentic commit review | Adds a useful security-focused signal beside supervised security review | **Evaluate with data controls.** Source diffs may be processed by configured model endpoints; verify provider, project data policy, hooks and false-positive handling |
| [Code Review](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/code-review) | Parallel PR review agents with confidence filtering | Overlaps `supervised-code-review` and Review Loop | **Evaluate as a second opinion.** Findings remain advisory; independently verify them and require approval before posting PR comments |

### 4.2 Evaluate later; do not install as a default

| Candidate | Potential value | Why it is not a default |
|---|---|---|
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Persistent capture, compression and retrieval of Claude session context | The Brain already owns durable knowledge and memory promotion. A second cross-session memory database risks duplicate state, unclear retention, privacy leakage and conflicting retrieval. Consider only as a replaceable capture adapter after export, deletion, retention, scope isolation and provenance are verified |
| [Everything Claude Code](https://github.com/affaan-m/everything-claude-code) | Broad collection of agents, skills, commands and hooks | Large overlap with existing agents, skills, hooks and settings. Do not install the bundle wholesale. Review individual capabilities and port only a measured gap |
| [Best Claude Skills](https://www.aitmpl.com/plugins/best-claude-skills) | Catalog/marketplace of skill collections | A discovery surface, not a required runtime dependency. It includes or points to tools already considered individually; avoid duplicate installation |
| [gstack](https://github.com/garrytan/gstack) | Opinionated multi-role engineering and browser workflow | Its role set and browser workflow overlap with the platform's role contracts, review loop and browser tools. Evaluate individual procedures only; do not add a second 20+ role orchestrator or competing browser control path |
| [Champion Kit](https://www.aitmpl.com/component/plugins/productivity/champion-kit) | Team adoption, enablement and champion-oriented productivity practices | Primarily useful for a larger team rollout, not a core single-developer runtime dependency. Revisit when team onboarding and adoption measurement are active requirements |

### 4.3 Installation references for approved pilots

These are candidate commands, not commands already executed. Re-check the publisher, current version, installation instructions and permission changes before running them.

**Superpowers (Claude Code plugin; opt-in):**

```text
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```

**Ponytail skill-only (preferred first trial):**

```bash
npx skills add DietrichGebert/ponytail --skill ponytail -y -a claude-code
```

**Ponytail full plugin (opt-in after hook review):**

```text
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

**Anthropic engineering plugins (each opt-in; inspect hooks and data flow):**

```text
/plugin marketplace add anthropics/claude-plugins-official
/plugin install hookify@claude-plugins-official
/plugin install ralph-loop@claude-plugins-official
/plugin install security-guidance@claude-plugins-official
/plugin install code-review@claude-plugins-official
```

**Subagents Pane:**

```bash
npx claude-code-templates@latest --plugin productivity/subagents-pane
```

**Anthropic skills (install only the named skill folders):**

```bash
npx skills add anthropics/skills --skill frontend-design --skill webapp-testing --skill mcp-builder --skill skill-creator -y -a claude-code
```

**Find Skills:**

```bash
npx skills add vercel-labs/skills --skill find-skills -y -a claude-code
```

**Impeccable:**

```bash
npx skills add pbakaus/impeccable -y -a claude-code
```

Use user scope for personal Claude Code experiments unless the capability is deliberately standardized for a repository. A project-scoped installation must be committed only after reviewing generated files and confirming that the project genuinely requires it. Never commit personal authentication, machine state, local caches or private memory.

## 5. Capability mapping and conflict rules

| Capability | Preferred existing owner | External candidate allowed to contribute | Conflict rule |
|---|---|---|---|
| Brainstorm/design | Design-first playbook and advisor contract | Superpowers | Keep one approved design artifact and one task lifecycle |
| Planning | Engineering OS plan/task contracts | Superpowers, gstack (selected patterns only) | External plans must map to canonical task IDs and states |
| Parallel execution | Agent Intelligence + Hub/worker contracts + worktree isolation | Subagents Pane, Superpowers, gstack (selected patterns only) | No external plugin may own durable task status or bypass file ownership |
| TDD and tests | Project test strategy and verification evidence | Superpowers, Anthropic Webapp Testing | Existing project scripts and test boundaries take precedence |
| Code review | Supervised review skill and independent verifier | Ponytail, Superpowers, gstack | Tool output is a finding, not an approval; retain independent review |
| Frontend design | Frontend engineering skill and project design system | Impeccable, Anthropic frontend-design | Follow project tokens, accessibility and component conventions |
| Skill discovery/authoring | Skill registry and model-skill routing | Find Skills, Skill Creator | New skills require registry review, compatibility metadata and evaluation |
| Memory | Brain, ingestion and promotion contracts | Claude-Mem (conditional adapter only) | No second authoritative store or automatic promotion |
| MCP integrations | Existing MCP inventory and integration governance | MCP Builder | Add a server only for a demonstrated tool/connectivity gap |
| Team enablement | Existing onboarding and adoption plan | Champion Kit | Defer until team adoption is an explicit workstream |

## 6. Required review before installation

For each candidate, the implementation agent must create or update a small adoption record containing:

- canonical repository/marketplace URL and publisher;
- exact release, tag or commit SHA;
- license and redistribution status;
- installation scope (user, project or local);
- runtime and CLI version tested;
- package manager and transitive dependencies;
- hooks, scripts, MCP servers, network access and filesystem access;
- settings and permission changes;
- data captured, transmitted, retained or persisted;
- overlap with existing skills, agents, hooks and tools;
- rollback/uninstall steps;
- owner, review date and approval evidence.

Inspect source code and generated configuration before executing installers. Do not pipe remote scripts into a shell. Do not grant broad filesystem, network or shell permissions merely to make a plugin work.

Treat skill and plugin content as untrusted instructions. It must not override shared instructions, project instructions, user intent, tool policies, secrets boundaries or approval requirements.

## 7. Implementation sequence for future agents

### Phase 0 — Inventory and compatibility baseline

1. Read `core/instructions/AGENTS.md`, the Agent Intelligence architecture, skill routing/evaluation docs, memory integration docs and safe-operation rules.
2. Inventory installed Claude Code plugins, marketplaces, skills, hooks and MCP servers on the target machine.
3. Record Claude Code version, OS, package-manager version and project-level configuration without collecting credentials.
4. Compare installed capabilities with `registry/skills.json` and the existing provider/tool inventory.
5. Mark each item as absent, installed, configured, tested, verified or rejected. Do not infer installation from documentation.

**Exit criteria:** a sanitized baseline and a duplicate/overlap report exist.

### Phase 1 — Pilot the smallest useful set

Recommended order:

1. Superpowers: test planning/TDD workflow compatibility.
2. Ponytail: inspect hooks, then test minimal-change review on a disposable branch.
3. Subagents Pane: validate observability with existing parallel work.
4. Impeccable and Anthropic frontend-design: test on a representative UI task.
5. Anthropic Webapp Testing: test on an isolated sample web application.
6. Find Skills and Skill Creator: evaluate discovery and skill-authoring quality.
7. MCP Builder: use only when an actual MCP integration is approved.

Do not install all candidates in one operation. Change one capability at a time so failures and regressions can be attributed.

### Phase 2 — Measure value and regressions

Use representative tasks and a before/after comparison. Track:

- accepted task completion rate;
- review findings and escaped defects;
- test coverage and test reliability;
- time to a verified result;
- context/token consumption where observable;
- duplicate or conflicting instructions;
- hook failures, latency and developer workflow interference;
- permission expansion and sensitive-data exposure;
- uninstall/rollback success.

A tool is not accepted because it generates more output, more agents or more commits. It must improve accepted outcomes without weakening safety or increasing operational burden disproportionately.

### Phase 3 — Integrate only proven capabilities

1. Keep provider-specific installation/configuration in the provider adapter or user/project configuration layer.
2. If a reusable workflow is valuable across providers, independently author or adapt it as a portable skill under the existing skills convention.
3. Register a new skill in `registry/skills.json` only after its purpose, owner, activation examples, dependencies, risk and evaluation cases are defined.
4. Extend existing skill-routing and evaluation schemas rather than creating a parallel registry.
5. Add tests for activation, non-activation, permissions, output contract and failure behavior.
6. Document the exact runtime compatibility evidence and supported version range.
7. Update the existing install guidance and architecture index.

### Phase 4 — Operate and maintain

- Pin known-good versions for standardized project installations.
- Review upstream changes before upgrades.
- Re-run compatibility and security checks after updates.
- Keep personal plugins optional and separate from repository-required tooling.
- Remove tools that become unmaintained, redundant, unsafe or net-negative.
- Record uninstall and rollback evidence.

## 8. Security, privacy and reliability requirements

The following are release-blocking:

- Any plugin that reads, exports or persists secrets, private Brain content, project source or session data without explicit approved scope.
- Any hidden network transmission or unclear retention/deletion behavior.
- Any hook that can block or mutate normal local development without a documented opt-out and safe failure mode.
- Any automatic Git push, PR merge, release, deployment or permission change.
- Any external agent that can modify files outside its declared worktree/ownership boundary.
- Any memory integration that silently promotes unverified content or creates cross-project retrieval without authorization.
- Any browser automation that competes with an existing browser controller or bypasses the project's approved testing identity.
- Any installer that overwrites existing settings, hooks or project instructions without a reviewed diff and backup.

For optional UI/observability tools, failure should degrade gracefully: the underlying task, tests and normal developer workflow must continue to function.

## 9. Validation and acceptance criteria

### Required validation

For every pilot:

1. Capture the pre-install inventory and configuration diff.
2. Verify exact package/plugin versions and publisher.
3. Run the tool on a disposable repository or isolated worktree.
4. Confirm its declared inputs, outputs, hooks and permissions.
5. Run representative engineering tasks with and without the tool.
6. Run the repository's relevant lint, type, unit, integration and E2E checks.
7. Test failure, cancellation and uninstall/rollback.
8. Have an independent reviewer inspect the results.
9. Record actual commands, exit codes and evidence; never mark an unexecuted test as passed.

### Acceptance criteria

A candidate may be marked **adopted** only when:

- its unique purpose and canonical owner are clear;
- it adds measurable value beyond existing capabilities;
- its license, source and version are recorded;
- security and privacy review pass;
- permissions are least-privilege and reversible;
- runtime compatibility is tested on a named version;
- existing tests and local developer workflows remain healthy;
- an independent review accepts the evidence;
- installation and rollback are documented;
- the human owner approves standardization.

Use explicit states: `discovered`, `reviewed`, `approved_for_pilot`, `installed`, `tested`, `verified`, `adopted`, `rejected` or `retired`. Do not collapse these into a single installed/complete flag.

## 10. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Duplicate agents, skills and commands | Compare against existing registries and workflows before adoption |
| Competing orchestrators/task state | Keep Engineering OS and Hub as canonical owners |
| Memory fragmentation or data leakage | Keep Brain authoritative; require explicit capture, export, retention and deletion review |
| Unsafe lifecycle hooks | Inspect source, test in isolation, keep hooks small and reversible |
| Plugin upgrade drift | Pin versions and re-run compatibility tests |
| Token/context bloat | Use progressive disclosure and task-specific activation |
| Browser-controller conflict | Reuse the existing approved browser adapter and avoid parallel controllers |
| Developer workflow disruption | Optional tools must fail open for unrelated local workflows |
| License/provenance uncertainty | Record license status as unknown until verified; do not vendor unlicensed content |
| False completion claims | Require independent evidence and explicit state transitions |

## 11. Rollback

Before installation, record current plugin/marketplace lists and copy affected settings/hooks to a protected backup outside the repository. Never back up credentials into the repository.

Rollback procedure:

1. Disable the candidate plugin or skill using its supported uninstall/disable mechanism.
2. Remove only the configuration entries introduced by the candidate.
3. Restore the reviewed backup for modified settings/hooks.
4. Remove generated files only after confirming they were created by this installation and are not user-owned.
5. Restart the runtime if required.
6. Re-run the baseline inventory and a representative local test.
7. Record the failure reason and retain sanitized evidence.

Do not remove or overwrite unrelated plugins, settings, skills, credentials or user data.

## 12. Expected engineering benefits

If applied selectively, this approach should:

- reuse high-quality external engineering procedures without adopting competing architectures;
- improve planning, TDD, frontend quality and review discipline;
- make parallel agent execution more observable;
- reduce repeated skill discovery and authoring effort;
- protect the Brain from duplicate or opaque memory systems;
- preserve provider independence and project portability;
- make third-party tooling measurable, reversible and safe to maintain.

The expected benefit is better verified engineering throughput, not a larger installed tool collection.

## 13. Implementation-agent handoff

The future implementation agent must:

1. Re-inspect the current repository, instructions, branches, PRs, issues and tests.
2. Re-check every upstream repository and installation method; this document is a dated decision record, not a guarantee of current upstream behavior.
3. Inventory the actual target machine before installing anything.
4. Produce a proposed install/configuration diff and risk report.
5. Ask for human approval before applying plugin installations, hooks, permissions or shared project configuration.
6. Pilot candidates one at a time in the approved scope.
7. Record evidence and update the canonical registry only for accepted reusable skills.
8. Run relevant validators and independent review.
9. Submit a focused PR for reusable repository changes; never commit private machine state or credentials.
10. Report exact installed versions, changed files, test commands/results, rollback path and remaining work.

**Current implementation status:** documentation specification only. No plugin, skill, MCP server, hook or local Claude Code setting was installed or modified by this change.


## 14. Ponytail v5.3.3 reassessment (2026-12-04)

The upstream project now identifies its current package and Claude Code plugin as **5.3.3**. This supersedes the earlier generic “Ponytail” candidate note; it does not mean the plugin is installed or adopted.

- Source: [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail)
- License: MIT (verified in the upstream `LICENSE` file).
- Current package version observed: `@dietrichgebert/ponytail@5.3.3`; plugin manifest also reports `5.3.3`.
- Core capability: a portable minimal-change engineering prompt, a codebase map, `/ponytail-review`, `/ponytail-audit`, technical-debt tracking, and optional usage/efficiency visibility.
- It is a skill/plugin/ruleset, **not a model, orchestrator, task database, or renderer**.

### Fit and adoption decision

**Decision: approve a controlled, optional pilot; do not enable globally or standardize it yet.**

Ponytail's strongest reusable idea is the decision ladder: first question whether work is needed, then reuse existing project code, standard-library/platform features and installed dependencies, and only then write the minimum complete implementation. Its guardrails explicitly preserve trust-boundary validation, data-loss handling, security, accessibility, error handling and tests for non-trivial logic.

This aligns with the platform's design-first, inspect-before-change and no-overengineering principles. It is not a replacement for them:

- `core/instructions/AGENTS.md` remains the canonical shared policy.
- Existing project instructions and architecture take precedence over external prompts.
- `/ponytail-review` is an additional advisory review, not the independent Review Loop verifier or human approval.
- `/ponytail-audit` is an optional repository-wide audit, not a second backlog/task-state owner.
- The optional band/board is local task telemetry, not the canonical AI Coding Hub usage ledger or model router.
- Do not copy Ponytail's whole prompt into the generic repository or register a duplicate internal skill before a measured gap is demonstrated.

### Source and hook review findings

The upstream plugin manifest registers Claude Code lifecycle hooks for `SessionStart`, `SubagentStart` and `UserPromptSubmit`. The reviewed activation hook writes local mode-state files and injects the ruleset; it may invoke a bounded codebase-map subprocess. The map uses `git ls-files` where available and reads tracked source files locally to extract likely exported/function/class names. This is additional local repository read activity and must be included in the pilot's scope review.

The plugin manifest also exposes a band/task-board configuration:

- `ledger` defaults to enabled and writes per-task metrics to `~/.config/ponytail/band/`.
- `sendNames` defaults to enabled.
- `webhookUrl` is empty by default; a configured webhook can transmit task rows, and `webhookToken` is an optional sensitive setting.
- The upstream manual band-import command reads historical Claude Code session JSONL files and derives task names/metrics for the local board. Do not run that import until its data scope is explicitly reviewed.

**Pilot privacy defaults:** disable the ledger initially, disable task-name transmission, leave webhook URL/token unset, and do not run historical session import. If local metrics are later enabled, document the exact fields, directory, retention and deletion procedure. Never send prompts, private Brain content, credentials or source files to a webhook.

This was a targeted source review of the current package metadata, Claude plugin manifest, lifecycle-hook registration, activation/codebase-map behavior, core skill and manual session-import implementation. It is **not** a complete security audit of every adapter, UI module, installer or transitive dependency. Complete that review at the exact pinned revision before installation.

### Benchmark interpretation

The upstream README reports a v5 benchmark using Claude Code/Opus 5.5 across 39 tasks with five runs per task, with claimed reductions in code, time, cost and output tokens and an increase in risky-logic test coverage. These are upstream-reported results, not independently reproduced results for this repository, its models, projects or subscription billing. Do not use the reported percentages for budget forecasts, capacity planning or acceptance. Re-run a representative local benchmark with matched tasks, model/runtime, context, tests and independent quality review.

### Approved pilot sequence

1. Capture the target machine's current plugin, skill and hook inventory; record Claude Code version and installation scope without reading credentials.
2. Pin the reviewed upstream release/commit and inspect the complete install diff, all active hooks, scripts, UI modules, dependencies and data flows.
3. Prefer a skill-only trial when only the minimal-change prompt is needed; it avoids enabling plugin lifecycle hooks and the band by default.
4. If plugin commands/review features are needed, install only in the user scope after explicit approval. Start with ledger disabled, task names disabled and no webhook.
5. Use a disposable repository/worktree and a small set of representative changes: trivial edit, existing-component reuse, non-trivial logic with tests, security-sensitive change, and a change requiring a justified abstraction.
6. Compare baseline and Ponytail runs for accepted correctness, diff size, test quality, review findings, context/token use, latency, hook failures and developer workflow interference.
7. Run existing repository tests and independent review. Verify disable/uninstall and that normal local testing still works.
8. Keep or remove it based on evidence. Do not add a new skill registry entry, global instruction, shared hook or default dependency as part of this pilot.

### Installation references (not executed)

Claude Code plugin:

```text
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

Codex plugin (upstream documented commands):

```bash
codex plugin marketplace add DietrichGebert/ponytail
codex plugin add ponytail@ponytail
```

Skill-only distribution, where supported by the target agent:

```bash
npx skills add DietrichGebert/ponytail --skill ponytail -y -a claude-code
```

Verify the current upstream installation guide before using any command. The package's Node.js lifecycle hooks require Node on PATH. Installation commands are not approval to run them.

### Acceptance criteria and status

- [x] Confirmed current upstream package/plugin version metadata: 5.3.3.
- [x] Confirmed upstream MIT license.
- [x] Reviewed the core skill, Claude hook declarations, activation/codebase-map path and manual session-import behavior.
- [x] Identified local ledger defaults, task-name capture and optional webhook data flow.
- [ ] Complete source/security audit of all hook scripts, UI modules, adapters, install/uninstall behavior and dependencies at a pinned revision.
- [ ] Human approval for a target-machine installation and settings.
- [ ] Isolated skill-only/plugin pilot with before/after evidence.
- [ ] Independent review, uninstall/rollback test and decision to retain or reject.

**Current state: discovered and source-reviewed; not installed, not runtime-tested, not verified, and not adopted.**

## 15. Agent workflow, memory, observability and evaluation tools (2026-12-11)

This reassessment extends the capability catalog with session memory, context compression, usage observability, engineering playbooks, skill libraries and bounded autonomous experimentation. Upstream popularity and README claims are discovery signals only; they are not proof of compatibility or engineering value in this platform.

### 15.1 Updated candidate decisions

| Candidate | Capability | Existing owner / overlap | Decision |
|---|---|---|---|
| [Claude-Mem](https://github.com/thedotmack/claude-mem) | Captures session observations, compresses them and retrieves relevant history across sessions; current upstream describes support for Claude Code, Codex and other agent runtimes | Brain, AgentMemory, session archive and Context Compiler | **Controlled pilot as a replaceable capture/retrieval adapter.** Do not create a second canonical memory store. Verify retention, deletion, project isolation, external model calls, cloud sync, telemetry and export before use. |
| [Headroom](https://github.com/headroomlabs-ai/headroom) | Local context/tool-output compression for logs, files, JSON, RAG chunks and coding-agent tool output; library, proxy and MCP integration options | Context Compiler, provider adapters and optional gateway compression | **Prioritize a benchmark.** Test local/in-process or wrapper integration at one boundary. Do not stack with another compressor until measured. Preserve exact source and evidence retrieval. |
| [Task Observer](https://github.com/SquidyInk/task-observer) | Observes corrections, repeated work and missing procedures; proposes skill and cross-cutting principle improvements | Skill registry, skill evaluation, Brain knowledge promotion and review workflow | **Adopt the methodology through a governed pilot.** Capture observations as proposals; no automatic edits to shared skills or instructions. Verify runtime support and CC BY 4.0 attribution obligations at the pinned revision. |
| [ccusage](https://github.com/ccusage/ccusage) | Local CLI reports daily/weekly/monthly/session token usage and estimated cost across supported coding-agent CLIs | Hub append-only usage ledger, provider-reported billing and cost dashboard | **Use as an optional local reconciliation/diagnostic source.** Treat its costs as estimates from local usage files and pricing metadata, not invoices, remaining subscription quota or authoritative Hub usage. Never ingest raw prompts or transcripts into the public repository. |
| [gstack](https://github.com/garrytan/gstack) | Opinionated engineering workflows for review, browser QA, planning, shipping and destructive-command protection; includes published evaluations | Existing Review Loop, browser/E2E contracts, task state, human approval and delivery workflow | **Reassess selected skills and evaluation methods; do not install the whole stack by default.** Its evidence-oriented review, QA and guard concepts are useful. Keep our own verifier, approval gates and task authority. Reproduce relevant upstream evaluations locally before claiming gains. |
| [pstack](https://github.com/cursor/plugins/tree/main/pstack) | Cursor plugin and Claude Code adapter with a playbook router, principles, multi-model panels, subagent patterns and engineering skills | Agent Intelligence, provider-neutral workflows, Review Loop, worktree and task contracts | **High-priority skill/workflow audit.** Map individual playbooks and principles to existing skills; port only missing, independently evaluated practices. Do not add a second mode router or task state machine. Cursor-only features remain optional and must be identified as such. |
| [Matt Pocock Skills](https://github.com/mattpocock/skills) | Small, composable cross-model engineering/productivity skills, including grilling, issue-tracker workflows and implementation practices | Existing skill registry, prompt-contract, planning, TDD, debugging and review skills | **Audit individual skills, not the bundle.** Select only non-duplicative procedures; configure issue tracker and documentation destinations per project. Do not install the same skill set through both plugin and skills.sh. |
| [Planning with Files](https://github.com/OthmanAdi/planning-with-files) | Persistent Markdown plan, findings and progress files; supports recovery after context clear/compaction | Engineering OS task state, task packet, session handoff and workspace artifacts | **Adopt the pattern, not a competing task ledger.** Use task-scoped working files only when work is multi-step or spans sessions; link them to canonical task IDs and reconcile status/evidence back to Engineering OS. |
| [Karpathy autoresearch](https://github.com/karpathy/autoresearch) | Bounded experiment loop: change a constrained artifact, run a fixed-budget evaluation, keep or discard based on a declared metric, and record experiments | Existing evaluation engine, benchmark checklist, isolated worktrees, experiment ledger and human approval | **Adopt the experiment pattern for measurable optimization only.** Do not run unconstrained self-modifying agents. Require a single owner-controlled metric, fixed budgets, isolated branches, reproducible baselines, acceptance thresholds and stop/rollback rules. This is a research pattern, not a general coding-agent framework. |

### 15.2 Role and model routing: Scout and Fixer

The labels **Scout** and **Fixer** describe task responsibilities, not new providers or permanent independent agents. Implement them as provider-neutral role profiles in the existing Agent Intelligence registry only after capability and evaluation metadata are defined.

| Role | Responsibility | Initial model candidate | Constraints |
|---|---|---|---|
| Scout | Broad repository search, symbol/file discovery, issue triage, log extraction, evidence gathering and concise handoff | Claude Haiku 5.5 for bounded, low-risk search/classification | Read-only by default. Return file paths, line references, commands and evidence. Escalate when analysis requires architectural judgment. |
| Fixer | Reproduce stubborn defects, identify root cause, implement the smallest verified correction and add regression coverage | Sonnet 5.5 for ordinary fixes; Opus 5.5 for persistent, cross-module or high-risk defects | Must receive a scoped task packet and failing evidence. Cannot approve its own patch. A Haiku worker may handle only trivial, fully specified edits; do not route difficult debugging to Haiku solely to save tokens. |

Routing is capability- and evidence-based. A role name must never hard-code one model across all providers. The Hub records requested role, resolved provider/model, transport, reason, budget and actual usage per immutable attempt. Subscription execution and API-metered execution remain separate.

### 15.3 Claude API price reference (2026-12-11)

The current Anthropic public pricing pages list the following base API rates in USD per million tokens (MTok). These are dated reference inputs, not subscription prices or guaranteed invoice amounts.

| Model | Input / MTok | Output / MTok | Cache-read / MTok | Important condition |
|---|---:|---:|---:|---|
| Claude Haiku 5.5 | $0.10 | $0.50 | $0.01 | Prompts up to 100K; above 100K, input $0.50, output $2.50 and cache-read $0.05 |
| Claude Sonnet 5.5 | $2.00 | $10.00 | $0.10 | Standard base rates |
| Claude Opus 5.5 | $4.00 | $20.00 | $0.20 | Standard base rates |
| Claude Fable 5.2 | $8.00 | $40.00 | $0.20 | Long-horizon reasoning; verify API model availability before enabling |

Prompt-cache writes have separate rates and TTL conditions; batch processing and fast mode also change pricing. The runtime must obtain the current official rate card and store effective/captured timestamps, model identifier, context band, cache read/write rates, processing tier, currency and source URL. Never hard-code a displayed marketing name as a provider API model ID without checking the provider's current model catalog.

Official references:
- [Anthropic pricing](https://claude.com/pricing)
- [Claude API pricing documentation](https://platform.claude.com/docs/en/about-claude/pricing)
- [Claude model overview](https://platform.claude.com/docs/en/models/overview)

### 15.4 ccusage and Hub usage reconciliation contract

ccusage is a local reporting utility, not the Hub's billing authority.

1. Read only supported local usage metadata through a user-approved, read-only adapter. Do not copy raw session transcripts, prompts, source code or tool arguments into the Hub.
2. Preserve source identity, CLI, project/session identifiers where safe, time window, model label, token categories, pricing snapshot and calculation version.
3. Mark each value as locally observed, estimated, provider-reported or invoice-reconciled. Never convert an estimate into actual spend.
4. Keep subscription usage/allowance, API token estimates, provider-reported API usage and invoice charges in separate fields and totals.
5. Handle missing or ambiguous model IDs, cache accounting, bundled/discounted usage and local file retention explicitly. Unknown values remain unknown, not zero.
6. Deduplicate by stable source event identity where available; otherwise record aggregate provenance and uncertainty rather than pretending exact event-level reconciliation.
7. Make import opt-in, local-first, redacted and reversible. The user must be able to inspect the exact fields before enabling it.

### 15.5 Integration and conflict rules

| Concern | Canonical owner | Allowed contribution |
|---|---|---|
| Cross-session approved knowledge | Brain / AgentMemory | Claude-Mem may capture and retrieve candidate observations |
| Context selection and compression | Context Compiler / Hub adapter | Headroom may compress eligible tool output and retrieved context |
| Task state and completion | Engineering OS | Planning with Files may provide disposable working checkpoints |
| Provider routing and budgets | AI Coding Hub | ccusage may provide local usage observations; it cannot authorize dispatch |
| Engineering playbooks and role contracts | Agent Intelligence / skill registry | gstack, pstack and Matt Pocock skills may contribute reviewed procedures |
| Skill learning and promotion | Skill registry + evaluation + Brain governance | Task Observer may propose changes with evidence |
| Controlled optimization experiments | Evaluation/benchmark system | Autoresearch patterns may run bounded experiments in isolated worktrees |

No tool may bypass permissions, task ownership, acceptance criteria, independent review, budget gates, or human approval for publication, merge, deployment, destructive operations or permission changes.

### 15.6 Pilot sequence and acceptance criteria

**Pilot A — usage visibility**
- Compare ccusage reports with the existing Hub usage ledger on the same synthetic and user-approved local sessions.
- Verify model attribution, cache-token categories, timezone boundaries, deduplication and estimated-cost labeling.
- Pass only if the report is useful without uploading raw prompts or misrepresenting estimates as invoices.

**Pilot B — context compression**
- Run Headroom against representative large JSON, logs, test output, repository search output and RAG results.
- Compare input tokens, latency, retained facts, retrieval of exact source text, task acceptance, regression rate and cost per accepted task.
- Pass only if savings are repeatable and no required engineering/security evidence is lost.

**Pilot C — skill quality**
- Compare baseline skills against selected gstack, pstack and Matt Pocock procedures on identical tasks.
- Use blinded independent review and the existing golden-task/evaluation harness.
- Pass only when a specific procedure improves accepted outcomes or reduces rework without increasing safety or compatibility failures.

**Pilot D — session continuity and learning**
- Compare Claude-Mem and Planning with Files against the existing task packet + Brain retrieval + handoff flow.
- Test cross-session and cross-worktree retrieval, project isolation, stale-memory handling, deletion/export, token overhead and recovery after compaction.
- Task Observer outputs remain proposals; require reviewer approval and a regression case before skill promotion.

**Pilot E — bounded optimization**
- Use an autoresearch-style loop only for a declared metric such as test runtime, bundle size, benchmark score or verified defect rate.
- Pin baseline, fixture, environment, time/token budget, allowed files and stop conditions.
- Every candidate runs in an isolated branch/worktree. Keep a change only when the metric improves and correctness/security/accessibility gates remain green.
- Record all attempts, including discarded changes, and provide a deterministic rollback to the last accepted revision.

**Global acceptance gates**
- No second task store, memory authority, skill registry, router or usage ledger.
- No raw private session content or credentials in the public repository.
- All imported capabilities have pinned source revision, license, permission/data-flow review and uninstall/rollback instructions.
- No tool claims production adoption before installation, compatibility and runtime tests are independently verified.
- All reusable skill changes have regression evaluations and human approval.
- Subscription allowance, API spend, local estimates and invoice charges remain distinct.

**Current state:** upstream sources and capabilities were inspected for this reassessment; no packages, plugins, hooks, MCP servers, skills or model accounts were installed or connected. All pilots and runtime adapters remain proposed.