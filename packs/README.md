# Capability packs

A pack is a versioned, independently selectable set of engineering capabilities installed into a target repository. The pack repository remains generic: generated project plans, commands, tickets, and local configuration belong in the target checkout.

## Current catalog

| Pack | Purpose | Dependencies | Status |
|---|---|---|---|
| `frontend` | Frontend workflow, agents, prompts, and ticket templates | Core; `frontend-workflow` skill | Implemented |
| `review-loop` | Independent review, verification, and evidence workflow | Core; `frontend` pack; `review-loop` skill | Implemented with a declared frontend dependency |
| `agent-toolchain-integrations` | Ownership, compatibility and adoption guidance for ECC, RTK, Caveman, Ponytail and Claude-Mem | Core; `agent-toolchain-integration` skill | Guidance pack; external runtimes remain opt-in and unverified |
| `multi-agent-orchestration` | Research, integration contracts, safe local spike tools, and benchmark protocol for orchestration frameworks | Core | Implemented as a contract/tooling pack; upstream runtimes remain unvalidated |
| `agent-skills-catalog` | Skill and plugin catalog with a read-only planner and an AI install runbook for Claude, Codex, Cursor, Gemini and Grok | Core | Implemented; install commands unverified |
| `worktree-hub` | Optional guard for a bare hub with one folder per branch | Core | Implemented; opt-in convention |
| `production-engineering` | Future full engineering-team workflow | Not declared | Not implemented; intentionally excluded from the registry |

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
