# Architecture

This repository provides shared AI instructions and reusable capability packs. It is not a production product checkout.

| Layer | Path | Owns |
|---|---|---|
| Core | core/ | Provider-neutral rules, contracts, workflows |
| Providers | providers/ | Native provider loading and settings |
| Packs | packs/ | Reusable capabilities and dependencies |
| Skills | skills/ | Distributable skill instructions |
| Installer | installer/ | Safe staging and ownership tracking |
| Learning example | examples/architecture-learning-lab/ | Approved generic educational reference app |
| Target project | User checkout | Product-specific application architecture and commands |

The learning example is explicitly approved and isolated. It does not change the generic ownership of core, providers, packs, or skills.

## Pack dependencies

The registry is registry/packs.json. Every registered pack has a manifest validated by schemas/pack.schema.json and tests/packs/validate.py.
- frontend: frontend workflows and templates.
- review-loop: review/evidence workflows; depends on frontend.
- architecture-learning-lab: reusable learning capability; reference app is under examples/.
- production-engineering: placeholder, not registered or installable.

## Safe installer ownership

installer/manage.py stages managed files under .ai/vendor/packs/, records hashes in .ai/lock.json, refuses unowned or modified conflicts, and supports backups and drift-aware rollback. It does not edit root instructions, provider settings, MCP config, or arbitrary project files. Legacy copy-into.sh remains supported and is not lockfile-aware.

## Remote AI hub boundary

The remote coding hub is a separate runtime product documented in docs/remote-ai-hub-architecture.md and docs/remote-ai-hub-implementation-plan.md. It owns users, tasks, workspaces, workers, secrets, approvals, usage, and artifacts. Prefer a separate server repository to keep runtime deployments independent from this kit.

## Repository rules

1. Keep reusable core/providers/packs/skills product-agnostic.
2. The only approved in-repository application example is the generic educational project under examples/architecture-learning-lab/.
3. Do not put project-specific commands in shared core instructions.
4. Keep one source of truth for shared rules.
5. Never silently overwrite project-owned files.
6. Do not register placeholder packs.
7. Skill installation and pack installation remain separate.
