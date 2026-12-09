# Agent Intelligence

A provider-neutral, installable contract pack for defining bounded agent roles and delegated workflows.

## Includes

- Seven example agent profiles: coordinator, architecture advisor, repository analyst, implementation worker, test verifier, independent reviewer, and operations monitor.
- Explicit responsibilities and anti-jobs for each profile.
- Independent filesystem, Git, tool, secret, and external-action permissions.
- A dependency-aware feature-delivery workflow with human plan and action-bound approval gates.
- A read-only incident-triage workflow: observe, explore, plan, then an action-bound handoff. It has no implement step.
- Context-compilation, approval-boundary, and anti-job policies.
- Templates for creating additional agent profiles and workflow definitions.
- An observability contract and evaluation-record schema/fixture.

## Install

Preview and dry-run first:

```bash
python3 installer/manage.py plan /absolute/path/to/project agent-intelligence
python3 installer/manage.py install /absolute/path/to/project agent-intelligence
python3 installer/manage.py install /absolute/path/to/project agent-intelligence --apply
```

The safe installer stages files under `.ai/vendor/packs/agent-intelligence/`. It does not overwrite root provider instructions or configure a live runtime.

## Important boundary

This pack defines roles, contracts, policies, and reusable workflow descriptions. It does **not** implement an agent runner, context retrieval service, scheduler, provider CLI adapter, worker, database, or approval API. Those runtime responsibilities belong to the AI Coding Hub and Engineering OS.

Provider compatibility means the definitions can be consumed through documented instruction formats. It does not claim that every provider can dynamically spawn agents or enforce the same tool restrictions. OpenCode remains an unverified compatibility target in the runtime matrix.

The Engineering OS remains the sole task lifecycle owner. The AI Coding Hub owns run attempts, provider routing, usage, and runtime coordination. Agent profiles never own task status or approval state.
