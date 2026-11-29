# AI templates and skills

This folder is a generic kit. Copy it into another project when you want to test it there. It does not contain a folder per product. copy-into.sh generates the ticket files in the project you pass.

The session model is Sonnet. The advisor is Opus. Sub-agents are Haiku. ChatGPT uses Terra, Sol, and Luna. Grok uses grok for every role, with review in a fresh read-only pass. applications in the agent config is a default list. Replace it from the target repo.

## Structure

Four layers. A change in one layer does not replace another. The rules are in ARCHITECTURE.md.

    README.md
    ARCHITECTURE.md
    core/instructions/AGENTS.md
    providers/
    packs/
    skills/
    installer/
    registry/

## AI Native Software Engineering platform

The target system connects Global Brain, per-project Brains, Engineering OS, AI Coding Hub, and isolated remote workers. This repository remains the reusable distribution plane for contracts, templates, skills, provider adapters, capability packs and safe installation.

- Integrated platform architecture and roadmap: docs/platform-integration-blueprint.md and docs/platform-roadmap.md
- Platform data model and ownership: docs/platform-data-model.md
- Implementation boundaries: docs/platform-implementation-boundaries.md
- Machine-readable roadmap: registry/platform-roadmap.json
- Multi-agent orchestration pack: packs/multi-agent-orchestration/
- External coding toolchain integration pack: packs/agent-toolchain-integrations/

The toolchain pack evaluates ECC, RTK, Caveman and Claude-Mem as complementary, optional components. It does not install them or claim runtime compatibility. Read its ownership matrix and five-phase adoption roadmap before enabling any component.

The remote AI hub is a separate runtime product. It consumes pinned versions of this kit; keep server code, secrets, databases and worker images out of this repository. See docs/remote-ai-hub-architecture.md, docs/remote-ai-hub-implementation-plan.md and docs/provider-execution-matrix.md.

## Validation

    python3 tests/packs/validate.py
    python3 tests/toolchain/validate.py
