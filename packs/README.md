# Capability packs

A pack is a versioned, independently selectable set of reusable engineering capabilities. Project-specific plans, commands, tickets, and local configuration belong in the target repository.

| Pack | Purpose | Dependencies | Status |
|---|---|---|---|
| `frontend` | Frontend workflow, agents, prompts, templates | Core; frontend-workflow skill | Implemented |
| `review-loop` | Independent review, verification, evidence | Core; frontend; review-loop skill | Implemented |
| `production-engineering` | End-to-end engineering team, workflows, policies, templates | Core | Phase 8 implementation candidate |

See [production-engineering](production-engineering/README.md) and its [Phase 8 plan](production-engineering/PHASES.md). The pack defines Sol/Luna plus 18 specialist roles, seven workflows, policies, contracts, and templates. It is not the Remote AI Hub server.

## Safe installation
```bash
python3 installer/manage.py plan /absolute/path/to/project production-engineering
python3 installer/manage.py install /absolute/path/to/project production-engineering
python3 installer/manage.py install /absolute/path/to/project production-engineering --apply
```
The safe manager stages under `.ai/vendor/packs/`, tracks ownership hashes, and refuses unowned or locally modified conflicts. Review the plan before applying.

## Validation
```bash
python3 tests/packs/validate.py
python3 -m unittest discover -s tests/installer -v
```
