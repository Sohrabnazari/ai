# AI-Native Engineering: Single Implementation Guide

**Status:** the one entry point for implementation agents. It points to canonical documents and does not restate them.
**Snapshot:** 2026-12-03

The repository already holds more than enough design documents. Stop adding new ones. New work is code, tests, templates and skills, plus at most one update to this file.

## 1. How an agent uses this file

1. Read this file, then `ARCHITECTURE.md`.
2. Pick the first unfinished row in section 3. Open only the canonical documents linked in that row.
3. Run the preflight in section 5, then implement one bounded PR.
4. Update the status column here in the same PR.

## 2. Video-to-docs command (reusable prompt)

Use this when the owner supplies videos. Subtitles are the source; the output feeds an implementation agent.

> Create documentation from these videos using their subtitles: what the speakers say and how it benefits a correct AI-native software development and engineering setup, so an AI agent can implement it later. First check what already exists in the repository. If anything is missing, propose it as a pull request on Sohrabnazari/ai.

Procedure
1. **Get subtitles.** Use the video's own captions (for a public YouTube video, `yt-dlp --skip-download --write-subs --write-auto-subs --sub-langs en --convert-subs srt <url>`). Keep raw subtitle files out of Git; store them in the private Brain or a scratch directory.
2. **Extract claims.** Per video, list each concrete practice with a timestamp. Separate what the speaker said from your inference. Quote at most one short line per source and link the video.
3. **Gap check.** Search `docs/`, `skills/`, `packs/` and open PRs for each practice. Classify it as `already covered`, `partly covered` or `missing`, and name the canonical owner.
4. **Map to benefit.** For each `missing` or `partly covered` item write: the engineering benefit, the measure, and the existing component that should own it (never a new orchestrator, memory store or router).
5. **Output.** Add rows to section 4 of this file, or a new skill/template/test if the gap is real. Do not create a new standalone planning document.
6. **PR.** Use the section 5 preflight. One bounded PR per distinct change, synthetic fixtures only, no transcripts committed.

## 3. Build order (condensed from the integrated implementation sequence)

Canonical detail: [integrated sequence](ai-native-engineering-integrated-implementation-sequence.md), [control plane](ai-native-engineering-control-plane.md), [discussion map](ai-native-discussion-to-implementation-map.md).

| # | Deliverable | Canonical docs | Done when | Status |
| --- | --- | --- | --- | --- |
| 1 | Audit: dated inventory of merged, draft and missing work | integrated sequence section 11 | inventory reflects live `main` and open PRs | open |
| 2 | Design-first artifacts (brief, spec, ticket, review, retro templates) | [design-first playbook](design-first-ai-native-engineering-playbook.md) | templates installable via a pack or skill | open |
| 3 | Worker safety: worktree isolation, one writer per file, tool allowlists | [agent architecture and safe operations](ai-native-agent-architecture-and-safe-operations.md) | isolation and permission tests pass | open |
| 4 | Memory slice: scoped capture, provenance, reviewed promotion | [context-engineering model](ai-native-context-engineering-operating-model.md), Second Brain Core docs | source-linked retrieval tests with privacy negatives | open |
| 5 | Wiki and retrieval: claim-cited wiki; GraphRAG only for a measured multi-hop need | [LLM wiki](llm-wiki-knowledge-compounding.md) | retrieval beats baseline on golden queries | open |
| 6 | Routing in shadow mode, failing closed on unknown evidence | provider-routing docs | golden-task routing report | open |
| 7 | Automation: self-tested hooks, one idempotent MCP action | hooks playbook, [event-driven MCP](claude-code-event-driven-mcp-automation.md) | real event proof plus failure tests | open |
| 8 | Supervised pilot: one low-risk read-only or synthetic task end to end | all above | accepted task with evidence, cost, rollback | open |
| 9 | Expand (concurrency, providers, external actions) | measured evidence only | explicit owner approval | blocked on 8 |

Action tags and packs already shipped (`registry/action-tags.json`, `docs/ai-os-action-tags.md`) are the installation surface for items 2 to 7: add a pack or skill and point the tag at it instead of writing a plan.

## 4. Practices extracted from videos

| Source | Practice | Benefit | Coverage | Owner |
| --- | --- | --- | --- | --- |
| Matt Pocock skills walkthrough (youtube.com/watch?v=BsJGo1wFTvQ) | Interview to the decision frontier, glossary, context-bounded tickets, independent review, reviewer-first PRs, skill lifecycle | Less rework and context overload | covered by the design-first playbook; templates are item 2 | design-first playbook |
| Sandcastle walkthrough: AFK agents in sandboxes | Sandboxed plan, implement, review, merge pipeline over labelled issues | Parallel throughput without bypass-all permissions | partly covered; recipe added | [afk-agents-and-software-factory.md](afk-agents-and-software-factory.md), skill `agent-software-factory` |
| Software factory with Claude Code | Spec, build, parallel reviewers, approver with risk-based escalation, markdown job state | Quality gates and human review only where risky | partly covered; recipe added | same |
| Andrej Karpathy agent-workflow discussion (user-supplied subtitles; source URL not supplied) | Keep interaction prompts outcome-focused while preserving durable specs; delegate bounded work to specialist agents; request diagrams/HTML explainers when they reduce comprehension cost; treat security prompts as investigation triggers; evaluate benchmark quality and test models on real tasks; share reusable data contracts and prompts rather than assuming one UI fits every user | Lower coordination and explanation cost without weakening task context, safety, reproducibility, or human approval | Mostly covered by the design-first playbook, Opus efficiency guidance, Agent Intelligence, visual-feedback/STE guidance, and transcript-driven media work; external benchmark-quality intake is added to R30 | [R30 evaluation protocol](model-skill-routing-evaluation.md), [outcome-first delivery](outcome-first-delivery-and-visual-feedback.md), [Claude efficiency](claude-ultra-efficiency-architecture.md), [agent intelligence](agent-intelligence-architecture.md) |

Add rows here as videos are processed (section 2). A row that is `missing` becomes a PR for a skill, template or test, not a new document.

## 5. Preflight before every PR

1. `git fetch`, then branch from current `origin/main`.
2. `gh pr list --state open` and search for overlapping work. If an open PR covers it, comment or consolidate there instead of opening another.
3. Search the repo for the capability before adding a file.
4. Run the relevant validators (`python3 tests/platform/validate_action_tags.py`, `python3 tests/packs/validate.py`, `python3 -m unittest` for touched areas) and record the results.
5. Never commit secrets, raw transcripts, private Brain content or account data. Merging, publishing and spending need owner approval.

## 6. Open documentation PRs to consolidate before writing more

Many documentation-only PRs are open at the time of this snapshot (Effect-TS architecture, agent harness and deterministic execution, autonomous execution safety, code quality as throughput constraint, environment readiness, MCP server skills, chat-to-work workflow, 32 workflow techniques, architecture-deepening loop, AI-callable actions). Re-list them with `gh pr list` and for each decide: merge, fold into the canonical document it overlaps, or close. Do not open further documents on these topics.

## 7. Pilot evidence

| Pilot | Date | Scope | Result |
| --- | --- | --- | --- |
| `agent-software-factory` in a throwaway local repo | 2026-12-03 | One synthetic ticket (`slugify`), Docker sandbox, Claude Sonnet via a copied subscription login, no GitHub, no API key | Pass. Plan (script), implement (test-first, 4 tests), review (found accent and `null` bugs, 9 tests), merge (`--no-ff`), ticket closed. Wall time about 38 s. Tests re-run on the merged result: 9 pass, 0 fail. |
| Same, two parallel tickets (`titleCase`, `truncate`) | 2026-12-03 | Two jobs at once, each in its own clone and container; both edit `src/index.js` | Pass. Parallel phase 37 s (longest job, not the sum). Reviewer found a real bug per ticket (falsy `0` handling; emoji split by `slice`). Second merge conflicted; a merger agent resolved it keeping both exports. Final repo: 9 tests pass, 0 fail. Cost about $0.31 total (about $0.15 per accepted ticket; subscription-reported, not billed). |

Container settings used: `--cap-drop ALL`, `no-new-privileges`, 2 GB memory, 512 pids, non-root user, only the job's clone mounted. Credentials were a temporary copy, deleted afterwards.

Findings
- The reviewer caught real defects the implementer missed, which supports a separate review step.
- Warning "Claude configuration file not found at /home/agent/.claude.json" appears in the container; pre-seed that file in the image.
- Network egress was open (the API needs it). An egress allowlist is not done.
- Using a subscription login for unattended automation: provider terms unchecked. Prefer a scoped API key for further pilots.
- Parallel run: merge conflicts are expected when tickets share files; keep the merger agent step. The conflict was trivial (one export file), so hard conflicts remain untested.
- Not exercised: GitHub issue intake, `needs-human` escalation, rejection of a bad build, cost per accepted task.

Status: pilot step 8 is partly evidenced (single and two-ticket parallel runs, local). Do not expand to concurrency or external actions until the untested items above are measured and the owner approves.
