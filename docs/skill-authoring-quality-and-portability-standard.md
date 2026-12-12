# Skill Authoring, Quality and Portability Standard

**Status:** reusable authoring and evaluation specification  
**Audience:** skill authors, Agent Intelligence, model/skill router, provider adapters, reviewers and future implementation agents  
**Scope:** provider-neutral skill design, with an explicit Claude Agent Skills compatibility profile  
**Implementation boundary:** this document defines standards and a future implementation sequence. It does not claim that existing skills have been audited, rewritten, installed or tested against every runtime.

## 1. Purpose

A skill is a scoped, reusable capability package that gives an agent task-specific procedures, domain constraints, examples and optional executable resources. A skill is not a second agent, task database, provider router, memory store, permission system or orchestrator.

The goal is to make skills discoverable, economical in context, portable, composable, testable and safe to maintain.

Apply this standard when creating a skill, substantially changing one, importing a third-party skill, or preparing skills for distribution through the repository.

## 2. Existing architecture and ownership

Reuse the existing platform owners:

| Concern | Canonical owner | Skill boundary |
|---|---|---|
| Skill source and distribution | `skills/`, `registry/skills.json`, safe installer | A skill is a versioned package, not an installer or registry |
| Role and capability metadata | Agent Intelligence | Skills describe capabilities; they do not define provider identity |
| Skill discovery and selection | Model/skill routing contracts | A skill cannot authorize its own loading or execution |
| Context retrieval and budgets | Context compiler / Brain contracts | Load only the relevant authorized material |
| Task lifecycle and approvals | Engineering OS | A skill cannot change task state authority |
| Runtime execution and provider compatibility | AI Coding Hub / provider adapters | Runtime support must be evidenced, not assumed |
| Mandatory command and permission controls | Host/runtime policy and hooks | A Markdown instruction is not an enforcement boundary |
| Independent verification | Review Loop / Agent Intelligence evaluation | The authoring agent cannot self-certify success |

Do not create a second skill registry, skill router, context manager, hook manager, task store or scheduler.

## 3. Progressive disclosure and package structure

Use progressive disclosure to keep always-loaded metadata small and defer detailed material until a task needs it.

Recommended layout:

```text
skills/<skill-id>/
  SKILL.md                 # required entrypoint and task workflow
  references/
    topic-a.md             # optional, task-specific reference
    topic-b.md
  examples/
    input-output.md        # optional representative examples
  scripts/
    validate.py            # optional deterministic utilities
  assets/                  # optional templates or static resources
  evals/
    cases.yaml             # optional skill-specific evaluation cases
```

Rules:

1. Keep the main `SKILL.md` concise and normally below 500 lines. Treat this as an authoring budget, not a runtime guarantee.
2. Keep the entrypoint focused on purpose, activation conditions, essential constraints, the default workflow and links to supporting files.
3. Move detailed domain references, long examples, schemas, troubleshooting and rarely used branches into separate files.
4. Prefer one-hop references from `SKILL.md` to supporting files. Avoid chains where A links to B and B links to C.
5. For reference files longer than 100 lines, add a short contents list near the top with section names and anchors. This is a navigation aid, not a guarantee that every runtime previews exactly 100 lines.
6. Name files by the question or task they answer. Avoid generic names such as `misc.md` or `notes.md`.
7. Keep scripts executable and references readable. State clearly whether an asset should be read, copied, generated or executed.
8. Do not split a small skill into many files merely to satisfy a numeric target. Optimize for retrieval clarity and maintenance.

### Entry-point frontmatter

For Claude Agent Skills compatibility, validate the required YAML `name` and `description` fields against the current official schema. Current published guidance specifies a maximum 64-character name and a maximum 1,024-character description; names use lowercase letters, numbers and hyphens. Keep descriptions concise, specific and written in the third person. Include what the skill does and when it should activate.

Provider-neutral skills may carry additional metadata in the repository's existing manifest/schema, but do not put unsupported custom fields into a provider's frontmatter.

Enforced by `tests/skills/validate_registry.py` (2026-12-12):

- The description is one line and contains a trigger sentence such as "Use when ...", "Use for ...", "Use before ..." or "Use after ...". The check proves the sentence exists, not that it is specific; keep it distinct from the other skills' triggers. The agent chooses a skill from its description alone, so a "Use this skill when ..." line that exists only in the body is not seen in time.
- A description that contains `: ` or ` #` is wrapped in double quotes (a quick stdlib check, not a full YAML parser). Unquoted, it is invalid YAML and strict parsers (Agent Skills packaging, claude.ai upload) reject the file.
- The description contains no XML tags.

Not enforced yet: the reserved words `anthropic` and `claude` in `name`. `claude-parallel-max` and `claude-ultra-efficiency` use one, so they cannot be uploaded to claude.ai or the Claude API as named. Renaming them is a skill-ID migration and needs an owner decision.

## 4. Context efficiency and instruction quality

Treat context as a shared, finite engineering resource.

- Assume the model already understands common concepts. Include project/domain-specific facts, constraints, decisions and procedures that it cannot safely infer.
- Remove introductory essays, repeated policy, marketing language, changelogs and duplicated instructions.
- Link to canonical repository policy rather than copying large policy blocks into every skill.
- Use imperative, observable instructions. Prefer a command, decision rule or expected result over vague advice.
- Avoid hardcoded model names, user paths, secrets, environment-specific commands and time-sensitive version claims unless the skill is explicitly scoped to that runtime and records its compatibility evidence.
- Keep descriptions discriminative so similar skills do not all activate for the same generic request.

A skill should state its assumptions and uncertainty. It must not invent tools, packages, project conventions or access.

## 5. Degrees of freedom

Choose instruction strictness per operation, not necessarily once for the whole skill.

| Level | Form | Appropriate use |
|---|---|---|
| High freedom | Outcome and constraints | Brainstorming, exploration, alternatives and low-risk discovery |
| Medium freedom | Workflow or template with bounded choices | Reports, design briefs, reviews and repeatable analysis |
| Low freedom | Exact steps, validated parameters and explicit stop conditions | Data migration, security-sensitive changes, financial operations, destructive commands and external side effects |

A single skill may mix levels. For example, allow creative freedom when drafting explanatory text while requiring a deterministic validation and approval gate before changing a database.

Scale guardrails with impact, reversibility, uncertainty and blast radius. Do not make low-risk creative work needlessly rigid, and do not use open-ended instructions for consequential actions.

## 6. Workflow and decision structure

For multi-step work, include a numbered workflow and a checklist that the agent can track in its response or task artifact.

A good workflow defines:

1. Preconditions and required inputs.
2. Read-only inspection before changes.
3. Decision points and branch conditions.
4. Allowed actions and ownership boundaries.
5. Verification steps and expected evidence.
6. Failure handling, retry limits and stop conditions.
7. Completion criteria and handoff format.

Use conditional workflows when the correct path depends on evidence. Do not make the agent execute irrelevant steps for every task.

Include explicit return paths: if a check fails, identify the earlier step to revisit, the evidence to collect, and the maximum retry behavior. A checklist is not proof; a checked item must be backed by an observable result where applicable.

## 7. Verification and feedback loops

Quality-critical skills must define a closed loop:

`perform → verify → identify gaps → revise → verify again`

The loop must be bounded and must not silently weaken acceptance criteria to obtain a pass.

Examples:

- Code: run focused tests, static checks and independent review; fix findings; rerun affected checks.
- Documentation: check required sections, terminology, links, source traceability and factual claims; revise and recheck.
- Data transformation: validate schema, totals, row counts and reconciliation invariants before publishing.
- UI work: verify target viewport, interaction states, accessibility and regression behavior.

Record failed attempts and unresolved issues. Stop and request human input when acceptance criteria conflict, a required dependency is unavailable, the retry budget is exhausted, or a consequential decision is outside the skill's authority.

## 8. Templates, examples and conditional patterns

Choose the smallest pattern that makes the desired output reproducible:

- **Template:** use when structure or required fields matter. State which sections are mandatory and which may be adapted.
- **Input/output examples:** use when tone, detail, formatting or transformation behavior is difficult to specify abstractly. Keep examples representative and sanitized.
- **Conditional workflow:** use when different evidence or task classes require different procedures.
- **Script/tool:** use when a deterministic operation is safer and more reliable than asking a model to reproduce it in prose.

Examples illustrate behavior; they do not override current project instructions, security policy or verified source data.

## 9. Dependency and portability contract

Never assume that another machine, agent or provider has the same tools installed.

For each required or optional dependency, record:

- Package/tool name and purpose.
- Supported version range or compatibility policy.
- Installation instructions for supported environments.
- How to detect whether it is already available.
- A minimal smoke test.
- Offline or unavailable-dependency behavior.
- License and redistribution constraints where applicable.

Separate skill distribution from dependency installation. A skill installer must not silently install operating-system packages, project dependencies, plugins, MCP servers or provider accounts.

Use portable paths and commands where practical. Put provider-specific instructions in provider adapters or clearly marked compatibility sections. If a capability is unavailable, report it and stop or use an explicitly approved fallback; do not pretend the dependency exists.

## 10. Hooks and enforcement boundaries

Use hooks or equivalent host/runtime policy for rules that must hold regardless of whether an agent remembers or follows a skill.

Good candidates include:

- Blocking secret reads or writes outside approved scopes.
- Preventing destructive commands or force pushes without approval.
- Requiring approval before external publication, privileged operations or production changes.
- Running mandatory format, test, policy or security checks at lifecycle boundaries.
- Capturing structured evidence for required verification events.

Keep the distinction explicit:

- **Skill:** explains task procedure and expected behavior.
- **Hook/policy:** enforces a mandatory condition at a defined runtime event.
- **Tool/script:** performs a deterministic operation.
- **Verifier:** independently checks the result.
- **Human approval:** authorizes consequential actions.

Hooks must be narrowly scoped, deterministic, auditable, fail safely and provide actionable denial messages. Test both allowed and denied cases. Do not move every instruction into hooks; reserve enforcement for invariant controls. Provider hook formats and lifecycle events differ, so compatibility must be verified per runtime.

## 11. Skill evaluation across models and runtimes

A skill is not proven effective because it works once with its author's preferred model.

Create representative evaluation cases before substantial rewrites. Include at least:

- A normal task that should activate the skill.
- A boundary task that should not activate it or should choose a different branch.
- An adversarial or failure case that tests constraints, missing dependencies or approval boundaries.

Evaluate the skill against the models/runtimes that are actually intended to consume it. For Claude profiles, Haiku, Sonnet and Opus can be useful comparison tiers when available. Do not assume those names, aliases, capabilities or quotas are stable across versions.

Use risk-based coverage:

- High-frequency or high-consequence skills: test every supported model/runtime profile before promotion.
- Lower-risk skills: test the default supported profile and a representative alternative; expand when failures or usage justify it.
- Re-run compatibility tests after material model, runtime, tool or skill changes.

Assess each model in context:

- Smaller/less capable model: are instructions, examples and stop conditions sufficiently explicit?
- Mid-tier model: is the workflow clear without excessive repetition?
- Stronger model: does the skill leave room for sound judgment rather than over-constraining it?

Measure task acceptance, criterion coverage, incorrect activation, safety violations, unnecessary tool calls, context usage where observable, latency, retries and human rework. Compare against a no-skill or existing-skill baseline where practical. Do not claim improvement from subjective impressions alone.

The existing Model/Skill Routing Evaluation and Agent Intelligence evaluation contracts remain the canonical benchmark owners. This document does not create another evaluator or runtime.

## 12. Skill maintenance and third-party adoption

Treat every skill as maintained software:

- Assign an owner and record source/provenance, version and supported runtime profiles.
- Review references, scripts, dependencies, licenses and permissions before importing external content.
- Scan for secret exposure, suspicious commands, network calls, hidden telemetry and unexpected writes.
- Check for overlap with existing skills before registering or installing.
- Pin or record the upstream revision used for evaluation.
- Re-evaluate when upstream content or dependencies change.
- Retire or deprecate skills that are redundant, unsafe, unmaintained or unsupported.

Do not automatically promote agent-generated skill edits. Proposed improvements require a diff, evidence from repeated tasks, independent review and owner approval. Preserve the previous version and a rollback path.

## 13. Implementation plan for this repository

This is a future-agent work plan, not a claim that the work is already implemented.

### Current status snapshot — 2026-12-04

The first audit/remediation slice is in review; do not restart it or duplicate its work:

| Work | Evidence | Current state |
|---|---|---|
| SA0 static inventory | [PR #303](https://github.com/Sohrabnazari/ai/pull/303): 43 skill entrypoints reconciled with 43 registry entries at audit time; identified two long references without contents lists | PR open; static baseline recorded |
| SA0 navigation fixes | [PR #306](https://github.com/Sohrabnazari/ai/pull/306): adds contents lists to the two identified references | PR open; CI passed |
| SA1 initial static enforcement | [PR #311](https://github.com/Sohrabnazari/ai/pull/311): enforces 64-character names, 1,024-character descriptions and contents headings for references over 100 lines; adds positive/negative tests | PR open; GitHub Actions validation passed; depends on PR #306 |
| Provider compatibility | Existing provider manifests and compatibility documentation cover five providers | Static configuration checks exist; live provider runtime compatibility remains unverified |
| Skill quality evaluation | Existing Model/Skill Routing Evaluation remains canonical | No new skill quality benchmark run is claimed |

The PRs above are separate review units. Merge PR #306 before PR #311 because the latter's long-reference rule depends on the navigation fixes. PR #303 remains the inventory evidence and should not be recreated.

### SA0 — Inventory and baseline

1. Read the skill registry, skill directories, provider projections, installer ownership rules and existing evaluation assets.
2. Inventory entrypoint line counts, reference depth, missing contents lists, dependency declarations, workflow/checklist coverage, hooks, provenance and current compatibility evidence.
3. Classify findings as critical, high, medium or low; do not bulk-rewrite skills.
4. Produce a report with exact file paths and proposed minimal changes.

### SA1 — Authoring contract and validation

1. Add machine-readable metadata only if the existing registry/schema has a clear extension point.
2. Add deterministic checks for frontmatter validity, entrypoint size, reference existence, reference depth, long-file contents lists, broken links and prohibited secret/path patterns.
3. Keep provider-specific frontmatter validation separate from provider-neutral metadata.
4. Add positive and negative fixtures and wire the validator into the existing skill CI.

### SA2 — Representative skill remediation

1. Select a small sample: one high-frequency engineering skill, one multi-step workflow skill and one skill with external dependencies.
2. Refactor only demonstrated problems using progressive disclosure and explicit risk-scaled freedom.
3. Add workflow checklists, bounded feedback loops and examples where they improve task outcomes.
4. Preserve skill IDs and compatibility unless a reviewed migration is required.

### SA3 — Evaluation and compatibility evidence

1. Add at least three representative cases per pilot skill.
2. Run the existing evaluation harness against supported model/runtime profiles.
3. Record exact versions, configuration, results, failures and limitations.
4. Compare with the prior skill version or no-skill baseline.
5. Promote only after quality and safety gates pass.

### SA4 — Hooks and dependency hardening

1. Map mandatory invariants to existing provider hook and host policy owners.
2. Add hooks only for controls that require deterministic enforcement.
3. Test allowed, denied, unavailable and hook-failure paths.
4. Document dependency detection, install guidance and offline behavior.

### SA5 — Controlled rollout

1. Publish the revised skill package and compatibility evidence.
2. Install only through the existing safe distribution process and only into explicitly selected targets.
3. Monitor activation quality, failure patterns and maintenance cost.
4. Roll back by restoring the prior package revision and disabling newly introduced hooks if necessary.

## 14. Acceptance criteria

- [ ] Every pilot skill has a clear purpose, trigger and valid provider metadata.
- [ ] Main entrypoints are concise and use direct references to task-specific material.
- [ ] Long reference files have useful contents lists and stable headings.
- [ ] No unnecessary multi-hop reference chains exist.
- [ ] Instructions use risk-appropriate degrees of freedom.
- [ ] Multi-step tasks include explicit preconditions, branches, checklists and stop conditions.
- [ ] Quality-critical tasks include bounded verification and revision loops.
- [ ] Templates/examples/conditional branches are used where they materially improve reproducibility.
- [ ] Dependencies and compatibility are explicit; no tool is assumed installed.
- [ ] Mandatory invariants are enforced by the appropriate hook/policy owner, not merely described in Markdown.
- [ ] Representative evaluations cover normal, boundary and failure behavior on intended runtimes.
- [ ] Evaluation evidence is reproducible and does not claim unsupported model or cost results.
- [ ] Third-party provenance, license, permissions and rollback are recorded.
- [ ] Existing registry, installer, routing and evaluation ownership remains intact.

## 15. Risks and rollback

| Risk | Mitigation |
|---|---|
| Over-fragmentation increases retrieval failures | Keep one-hop references and validate every link; do not split small skills |
| Overly prescriptive instructions reduce stronger-model judgment | Apply freedom per operation and evaluate across model tiers |
| Weak models skip implicit requirements | Use explicit steps, checklists and concrete examples |
| Hooks block legitimate work or fail open | Narrow event matchers, test both outcomes, define fail-safe behavior |
| Dependency assumptions break portability | Detect, document, smoke-test and stop on unavailable dependencies |
| Bulk rewrites introduce regressions | Pilot a small sample, compare golden tasks and retain prior revisions |
| External skills contain unsafe behavior or incompatible licenses | Provenance, source review, permission audit and license review before adoption |

Rollback restores the previous skill revision and removes or disables only the newly introduced hook/policy configuration through its owning provider adapter. Do not overwrite user-modified installed files; use the safe installer's conflict and rollback rules.

## 16. Source notes

The supplied video transcript is treated as a secondary summary. The following official Anthropic material is the compatibility reference and must be rechecked when implementing:

- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Equipping agents with Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills)

The transcript's fixed "first 100 lines" behavior and named model-generation claims are not treated as universal runtime guarantees. The standard uses a contents list as a robust navigation practice and requires current runtime-specific validation.
