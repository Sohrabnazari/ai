# Architecture Learning Lab pack

This pack provides reusable architecture-learning workflows, agents, and templates. In Sohrabnazari/ai, the approved reference application lives separately under examples/architecture-learning-lab/. The pack remains generic and does not install application source into user projects.

## Install
Install the skill separately:
`npx skills add Sohrabnazari/ai --skill architecture-learning-lab -y -a claude-code`

Preview and install reusable pack files:
```bash
python3 installer/manage.py plan /absolute/path/to/target architecture-learning-lab
python3 installer/manage.py install /absolute/path/to/target architecture-learning-lab
python3 installer/manage.py install /absolute/path/to/target architecture-learning-lab --apply
```
Review the plan before applying. The safe installer resolves review-loop dependency.

## Start
1. Read the target README, architecture docs, manifests, tests, CI, and Git state.
2. Agree on target boundary and allowed paths.
3. Lock domain invariants and shared scenarios before implementing variants.
4. Follow the eight-phase roadmap and review-loop evidence gates.
5. Keep generated project-specific code and benchmark results in the selected target.

## Concepts
Monolith/microservices are deployment choices; Layered is code organization; Hexagonal is dependency direction; CQRS separates read/write models; Event-Driven describes communication; Modular Monolith defines internal boundaries. Valid combinations should be taught, not treated as mutually exclusive options.

## Safety
No real payment provider, customer data, or secrets. CQRS does not require separate databases. Event-driven examples cover outbox/idempotency/retries. Complete modular monolith before extracting microservices. Never claim benchmarks without raw measurements.
