# Repository context

This is a generic AI engineering kit, not a production product checkout. Reusable core, provider, pack, and skill directories remain product-agnostic. One explicitly approved generic educational reference app may live at `examples/architecture-learning-lab/`; keep it isolated and free of real customer data and secrets.

## Source of truth
- Shared provider-neutral rules: `core/instructions/AGENTS.md`.
- Engineering standards: `core/instructions/`.
- Shared workflows: `core/workflows/`.
- Agent/task/evidence contracts: `core/contracts/`.
- Provider-specific loading: `providers/<provider>/`.
- Installable capabilities: `packs/<pack>/`.
- Distributable skill text: `skills/<skill>/`.
- Approved learning example: `examples/architecture-learning-lab/`.

Provider instructions reference core rather than duplicating it. Role names are not provider names or model IDs.

## Workflow

brainstorm → plan → implement → TDD → review → verify → document → branch completion. Packs may extend the workflow but may not bypass task ownership, security boundaries, read-only review, or evidence requirements.

## Compatibility

Keep both root installer invocations working:
```bash
./copy-into.sh /absolute/path/to/project
./copy-into.sh /absolute/path/to/project review-loop
```
Do not copy the repository wholesale into a target or install into a live project unless the user names and authorizes it.

## Current limitations

The compatibility installer is not lockfile-aware. Treat any capability not covered by the safe manager and tests as future work.
