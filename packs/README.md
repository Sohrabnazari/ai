# Capability packs

A pack is a versioned, independently selectable set of engineering capabilities installed into a target repository. The pack repository remains generic: generated project plans, commands, tickets, and local configuration belong in the target checkout.

## Current catalog

Every pack below is registered in [`registry/packs.json`](../registry/packs.json). Registration means the safe installer can stage its guidance. It does not mean an external runtime, provider, or service is installed.

| Pack | Version | Depends on | Purpose |
|---|---|---|---|
| `frontend` | 0.4.0 | — | Frontend workflow, agents, prompts, and reusable ticket templates. |
| `review-loop` | 0.4.0 | `frontend` | Review, verification, and evidence workflow extending the frontend pack. |
| `design-system` | 0.1.0 | `frontend` | Design tokens, accessibility and responsive audits, visual regression evidence, and a design handoff contract. |
| `multi-agent-orchestration` | 0.3.0 | — | Provider-neutral orchestration research, safe adapter spike tools, and a benchmark protocol. |
| `agent-toolchain-integrations` | 0.1.0 | — | Ownership and evaluation guidance for ECC, RTK, Caveman, Ponytail, and Claude-Mem. External runtimes stay opt-in. |
| `architecture-learning-lab` | 0.1.0 | `review-loop` | Templates for comparing architectures against one domain and legacy PHP/Node.js exercises. |
| `production-engineering` | 0.6.0 | — | Specialist roles, delivery workflows, quality, security, release, observability, and incident-response contracts. |
| `subscription-orchestration` | 0.1.0 | `review-loop` | Claude Pro-led engineering orchestration with Grok subscription-based implementation. |
| `langgraph-orchestration` | 0.1.0 | — | Workflow contract for evaluating LangGraph.js around an existing coding-agent runtime. |
| `dify-workflows` | 0.2.0 | — | Optional Dify workflow and MCP integration contracts. |
| `personal-visibility-os` | 0.1.0 | — | Privacy-first workflows for personal branding, career, relationships, communities, and storytelling. |
| `agentic-dev` | 0.4.0 | — | T3 Code swarm rules, account discovery, worktree isolation, and draft pull requests. |
| `claude-multi-model` | 0.1.0 | — | Claude Code orchestration of subscription-authenticated coding agents with capability gates and isolated worktrees. |
| `career-intelligence` | 0.2.0 | — | Private, evidence-backed career knowledge, resume variants, and application preparation. |
| `agent-intelligence` | 1.0.0 | — | Provider-neutral agent profiles, delegated workflow contracts, context policies, and evaluation examples. |
| `personal-visibility` | 0.1.0 | — | Human-governed profile audits, evidence-based content, and measured social-media improvement. |
| `media-production` | 0.1.2 | — | Media production contracts, motion-design workflow, and optional FFmpeg/renderer integrations. |
| `claude-ultra-efficiency` | 0.1.0 | — | Claude Code subscription-only model routing, context efficiency, and usage measurement policies. |
| `claude-parallel-max` | 0.1.0 | — | Three-lane policy for capped parallel Claude Code work, with a task gate hook. |
| `agent-skills-catalog` | 0.1.0 | — | Skill and plugin catalog with a read-only install planner. A printed plan does not install anything. |
| `media-shorts` | 0.1.0 | — | Format, hook, caption, thumbnail, and analytics guidance for Shorts, Reels, and TikTok. |
| `video-editing` | 0.1.0 | — | Timeline, captions, colour, and delivery checklists for video editing. |
| `worktree-hub` | 0.1.0 | — | Optional guard that stops an edit when a bare-hub folder name and its branch differ. |

The machine-readable catalog is [`registry/packs.json`](../registry/packs.json). Each registered pack must have a `manifest.json`.

## Pack boundaries

- Core instructions and contracts are shared dependencies, not copied pack-by-pack.
- Provider adapters describe how a tool loads instructions; a pack declares which providers it supports.
- Skills are separately distributed by the skills CLI. A pack manifest may declare a skill dependency, but installing a skill does not install the pack.
- A pack must not read another pack's files unless it declares that pack in `dependencies.packs`.
- A pack must not silently overwrite files owned by another pack or by a target project.
- Pack-specific generated state belongs in the target repository, never in this template repository.
- Do not register a placeholder directory as an implemented pack.

## Install behavior

The safe installer supports dry-run and explicit apply:

```bash
python3 installer/manage.py plan /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration
python3 installer/manage.py install /path/to/project multi-agent-orchestration --apply
```

Review the plan before applying. Managed pack files are staged under `.ai/vendor/packs/<pack-id>/`.

## Validation

Run from the repository root:

```bash
python3 tests/packs/validate.py
python3 tests/platform/validate_orchestration_integrations.py
```

The pack validator checks registered manifests, provider and skill references, dependencies, cycles, and file mappings. The orchestration validator checks the four-candidate registry and phase accounting.

## Adding a pack

1. Create a generic directory under `packs/<pack-id>/`.
2. Add reusable content and a `manifest.json`.
3. Declare core version, dependencies, and supported providers.
4. Keep installation behavior honest; do not advertise unsupported behavior.
5. Register the pack in `registry/packs.json`.
6. Add fixtures or validation for cross-pack contracts.
7. Update this catalog and documentation.
8. Test installation into a temporary project before calling the pack fully operational.

A documentation pack is not evidence that its referenced external runtimes are integrated.
