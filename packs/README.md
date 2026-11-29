# Capability packs

A pack is a versioned, independently selectable set of engineering capabilities installed into a target repository. The pack repository remains generic: generated project plans, commands, tickets, and local configuration belong in the target checkout.

## Current catalog

| Pack | Purpose | Dependencies | Status |
| --- | --- | --- | --- |
| frontend | Frontend workflow, agents, prompts, and ticket templates | Core; frontend-workflow skill | Implemented |
| review-loop | Independent review, verification, and evidence workflow | Core; frontend pack; review-loop skill | Implemented with a declared frontend dependency |
| multi-agent-orchestration | Team operating model, Agent Teams AI assessment, and controlled benchmark protocol | Core; multi-agent-evaluation skill | Research/operating-guidance pack; runtime adapter remains pending |
| agent-toolchain-integrations | Ownership, compatibility and adoption guidance for ECC, RTK, Caveman and Claude-Mem | Core; agent-toolchain-integration skill | Guidance pack; external runtime integrations remain opt-in and unverified |
| production-engineering | Future full engineering-team workflow | Not declared | Not implemented; intentionally excluded from the registry |

The machine-readable catalog is registry/packs.json. Each registered pack must have a manifest.json.

## Pack boundaries

- Core instructions and contracts are shared dependencies, not copied pack-by-pack.
- Provider adapters describe how a tool loads instructions; a pack declares which providers it supports.
- Skills are separately distributed by the skills CLI. A pack manifest may declare a skill dependency, but installing a skill does not install the pack.
- A pack must not read another pack's files unless it declares that pack in dependencies.packs.
- A pack must not silently overwrite files owned by another pack or by a target project.
- Pack-specific generated state belongs in the target repository, never in this template repository.
- Do not register a placeholder directory as an implemented pack.

## Install behavior today

The safe manager stages pack content under .ai/vendor/packs/ and tracks ownership in .ai/lock.json. Preview before applying:

    python3 installer/manage.py plan /absolute/path/to/project agent-toolchain-integrations
    python3 installer/manage.py install /absolute/path/to/project agent-toolchain-integrations
    python3 installer/manage.py install /absolute/path/to/project agent-toolchain-integrations --apply

The new pack does not install external tools, change global settings, create hooks or start background services. Its skill is distributed separately:

    npx skills add Sohrabnazari/ai --skill agent-toolchain-integration -y -a claude-code

## Validation

Run from the repository root:

    python3 tests/packs/validate.py
    python3 tests/toolchain/validate.py

The pack validator checks registered manifests, provider and skill references, declared dependencies, dependency cycles and install mappings. The toolchain validator checks the four-entry external integration catalog and rejects runtime-verified claims in this documentation-only phase.

## Adding a pack

1. Create a generic directory under packs/<pack-id>/.
2. Add reusable content and a manifest.json.
3. Declare core, pack, skill and provider dependencies.
4. Keep installation behavior honest and non-destructive.
5. Register the pack in registry/packs.json.
6. Add fixtures or validation for cross-pack contracts.
7. Update this catalog and documentation.
8. Test installation into a temporary project before calling the pack fully implemented.
