# AI-Native Physical Systems, Device Modernization and Digital Twins

**Status:** future-agent implementation specification; documentation only  
**Source:** user-supplied video subtitle transcript, 2026-12-03. The original video URL and exact project repositories were not supplied. Demonstrations and performance claims are treated as unverified examples, not engineering evidence.

## 1. Purpose

The video illustrates a capability frontier beyond conventional application coding: an AI-assisted engineering workflow can inspect and extend software-connected devices, build small replacement applications, analyze operational data, create simulations, and coordinate specialist research.

The reusable lesson is not "let an agent hack any device." It is:

> Treat a physical or digital system as an engineering subject. Discover its interfaces and constraints, design a bounded change, implement through authorized tools, test in a safe environment, and verify observable outcomes before operating it.

This guide defines how the existing AI Native Software Engineering template should support such work without creating another orchestrator, task database, skill registry, memory system, provider router, or installer.

## 2. Source examples translated into engineering domains

| Video example | Reusable engineering domain | Existing template coverage | Gap / future action |
|---|---|---|---|
| Replace a television's ad-heavy interface; repurpose an old tablet or e-reader | Device lifecycle extension, embedded/Linux systems, kiosk and dashboard applications | Polyglot engineering, frontend, production engineering, security and application-platform guidance | No dedicated embedded/device engineering profile |
| Build a dictation microphone: parts, circuit, firmware and 3D-printed enclosure | Hardware prototyping, firmware, electronics, enclosure CAD and human-interface design | General software and media/design capabilities | Physical hardware workflow is not covered end-to-end |
| Build an AC controller UI; repurpose a receipt printer | Device protocols, local control plane, desktop UI, printer integration | Frontend, backend, integration and automation guidance | Device protocol discovery and hardware-in-the-loop tests need a defined profile |
| Jailbreak/modify a Kindle or reverse-engineer a phone | Authorized firmware analysis, interoperability, legacy-device preservation | Security and polyglot guidance | Explicit authorization, ownership, warranty, legal and anti-tamper boundaries needed |
| Diagnose slow Wi-Fi; monitor machine temperatures; inspect a vehicle head unit | Observability, network diagnostics, host telemetry, security assessment | Performance, DevOps, observability and security guidance | Device/network assessment workflow and evidence model need a unified profile |
| Turn a drone into a home-security device | Robotics, edge compute, sensor integration and autonomous control | Agent safety and production engineering | Physical-world safety, geofencing, fail-safe and human override requirements |
| Build a private daily receipt-printer newspaper; replace subscription apps | Personal software, local-first automation, self-hosted application development | Application platform, action tags, local-first and automation plans | Reuse existing capability composition; no new general-purpose app generator |
| Build a 3D room planner or walk-through house model | 3D visualization, spatial computing, CAD/BIM and digital twins | Frontend/media and application-platform capabilities | No dedicated spatial/digital-twin profile |
| Simulate drone assembly and flight | Simulation, model-based testing and hardware-in-the-loop validation | QA, performance and architecture learning | Simulation fidelity and sim-to-real validation contract needed |
| Analyze large NASA datasets or coordinate biomedical research agents | Scientific computing, data engineering, reproducible research and specialist-agent orchestration | Agent Intelligence, harness, Brain/GraphRAG, Python automation and data workflows | Research-grade provenance, reproducibility and domain-expert approval need explicit gates |
| Translate/re-voice a game; restore or port older games | Asset pipelines, localization, media processing, compatibility and preservation | Media production, polyglot and application-platform capabilities | IP/licensing and binary/asset provenance checks must be explicit |
| Map a large game catalog to find product gaps; analyze market material | Market/data research, clustering, visualization and product discovery | Research, Brain and application-platform capabilities | Reuse research/evaluation contracts; no new research orchestrator |

## 3. Existing capability and language audit

The repository already has a canonical technology discovery and polyglot implementation model. Relevant owners include:

- `technology-stack-discovery`: repository evidence and stack classification.
- `polyglot-application-engineering`: broad implementation playbooks for existing supported ecosystems.
- `application-platform-architecture`: product archetypes and capability composition.
- `backend-stack-engineering`, `hono-bun-microservices`, `nestjs-bullmq-background-processing`, `react-frontend-engineering`, and `authentication-authorization-engineering`: existing specialist guidance.
- `performance-engineering`, `media-production`, `review-loop`, and Production Engineering roles: measurement, media processing, verification, security, QA and operations.
- Agent Intelligence and the technology/skill capability resolver: future evidence-based matching of task requirements to skills and runtime support.

The video does **not** identify specific programming languages, frameworks, hardware platforms, source repositories, or licenses. It therefore does not justify installing a third-party skill or declaring a new language supported.

| Technology/domain | Current repository position | Decision |
|---|---|---|
| Python | Automation/validation scripts; not a general scientific-computing application profile | Candidate for a future scientific/data profile when a real project requires it |
| C/C++ and embedded C | No dedicated embedded profile established by this video | Unsupported / unknown until a source-backed capability is added |
| Rust for embedded systems | No dedicated embedded profile established | Candidate only; do not infer support from general Rust vocabulary |
| JavaScript/TypeScript | Existing frontend and backend guidance | Reuse for device dashboards, local control UIs and application services |
| Go, PHP and existing web stacks | Existing polyglot guidance and specialist profiles | Reuse only where the actual target system uses them |
| CAD, PCB design, firmware toolchains, FPGA/HDL, robotics middleware, drone simulation, CAD/BIM and 3D engines | No end-to-end profile evidenced by the transcript | Explicit capability gaps; require concrete stack and toolchain discovery before adding support |

**Evidence vocabulary remains mandatory:** documented, candidate, detected, declared, used, configured, tested, runtime-verified, unsupported or unknown. A skill or guide is not proof that a compiler, board toolchain, simulator, device interface or physical test rig is installed or working.

## 4. Target architecture: a physical-systems capability profile

Do not create a new platform plane. Add a task-scoped capability profile to the existing Agent Intelligence / technology resolver model when implementation is justified.

### 4.1 Inputs

A future task manifest should reference:

- System identity and owner/authorization evidence.
- Device make/model/revision, firmware and bootloader versions where available.
- Hardware inventory, interfaces, wiring/power constraints and safety-critical components.
- Existing source, firmware, configuration, protocol documentation and license/ownership constraints.
- Required toolchains, compiler versions, drivers, simulators, CAD tools and test equipment.
- Network topology and explicitly allowed endpoints.
- Intended outcome, non-goals, acceptance criteria and rollback/recovery plan.
- Risk class: software-only, connected device, physical actuation, safety-critical, privacy-sensitive or regulated research.

### 4.2 Specialist responsibilities

Use existing role contracts and add task-scoped specializations only when needed:

| Specialist | Responsibility | Default authority |
|---|---|---|
| Systems investigator | Read-only inventory of device, firmware, interfaces and vendor documentation | Read-only |
| Embedded/firmware engineer | Propose and implement bounded firmware changes | Isolated source/build only |
| Hardware engineer | Review circuit, power, thermal, enclosure and component constraints | Advisory; human approval for physical changes |
| Protocol/integration engineer | Implement documented or authorized device interfaces | Allowlisted local integration |
| Simulation engineer | Build simulation and compare predicted vs observed behavior | Isolated simulator |
| Security reviewer | Review authorization, attack surface, secrets, update/signing and privacy risks | Read-only |
| Test/verification engineer | Execute static, simulated, bench and field validation | Only explicitly approved test environment |
| Human operator/domain expert | Approve physical operation and accept residual risk | Required for consequential actions |

These are capability assignments, not a requirement to create permanent agents for every project.

### 4.3 Workflow

1. **Discover:** inventory the device/system and inspect official documentation, source, versions and existing tests.
2. **Authorize:** establish ownership, legal authority, scope, permitted interfaces and data handling. Stop if authorization is unclear.
3. **Classify risk:** identify physical actuation, electrical/thermal/mechanical hazards, privacy, security, regulated data and irreversible changes.
4. **Specify:** write system boundaries, interfaces, invariants, failure modes, acceptance tests and rollback before implementation.
5. **Model:** use a simulator, mock device, protocol fixture or digital twin where appropriate. State what the model does not represent.
6. **Implement:** make the smallest change in an isolated worktree or lab environment; pin toolchain and dependency versions.
7. **Verify:** run static checks, unit/integration tests, protocol conformance, simulation, hardware-in-the-loop and supervised field tests as appropriate.
8. **Review:** independent security/domain review for high-risk work; compare expected and observed behavior.
9. **Operate:** deploy firmware/configuration only with explicit human authorization, recovery media and a tested rollback path.
10. **Learn:** promote reusable, sanitized findings through the existing governed Brain/knowledge workflow.

## 5. Safety and authorization policy

Physical systems create consequences that cannot be contained by a Git worktree. Prompt instructions alone are not a safety boundary.

Mandatory controls:

- Work only on devices, networks, accounts and datasets the operator owns or is explicitly authorized to assess.
- Do not bypass access controls, extract credentials, defeat security protections, evade service restrictions, or circumvent DRM. Interoperability and repair work must receive legal and ownership review where relevant.
- Never let an agent autonomously energize, move, heat, cool, unlock, fly, drive, dispense, or otherwise actuate physical equipment.
- Physical actuation, firmware flashing, bootloader changes, radio transmission, electrical modifications and production network changes require explicit human approval.
- Use current-limited, isolated and supervised lab setups where appropriate; preserve a known-good firmware image and recovery method.
- For drones and robots, require geofencing, speed/force limits, emergency stop, loss-of-link behavior, collision avoidance, battery/thermal limits and a human operator. No unattended patrol or autonomous pursuit by default.
- For HVAC and other building controls, preserve manufacturer safety interlocks and independent thermal/electrical protections. A custom UI must not replace safety controls.
- Network/device scans must be scoped, rate-limited, logged and non-disruptive by default. No intrusive scanning of third-party networks or neighboring devices.
- Privacy assessments must avoid collecting or publishing private conversations, images, identifiers or bystander data. Do not claim that a room/device is free of surveillance based only on a software scan.
- Health, cancer, genetic and veterinary research is a high-stakes domain. Agents may organize literature and prepare questions or reproducible analyses, but must not diagnose, prescribe, select treatment, or replace qualified clinicians, laboratories, ethics review or domain experts.
- Preserve source provenance and licenses for firmware, game assets, voices, datasets, models and third-party code. Do not redistribute proprietary assets or reconstructed software without rights review.
- Keep secrets out of model context, logs, traces, public Brain and repository fixtures. Use existing credential injection and secret-scanning policies.

## 6. Verification model

Verification must be layered and tied to the actual system:

| Layer | Evidence examples | What it proves |
|---|---|---|
| Source | Reviewed diff, static analysis, dependency/license scan | Source-level properties only |
| Build | Reproducible build, pinned toolchain, artifact hash/signature | Artifact can be produced under recorded conditions |
| Unit/protocol | Tests, captured fixtures, protocol conformance | Defined software behavior under test conditions |
| Simulation | Scenario coverage, model assumptions, expected/observed traces | Behavior in the simulator, not automatically in the real world |
| Hardware-in-the-loop | Bench measurements, firmware logs, sensor/actuator observations | Interaction with the tested hardware setup |
| Field | Supervised test report, operator sign-off, safety checklist | Behavior in the bounded field conditions tested |

A successful compile does not prove a device is safe. A simulation pass does not prove sim-to-real equivalence. A network scan does not prove absence of hidden devices or spyware. A model-generated explanation is not evidence unless supported by reproducible measurements or authoritative sources.

## 7. Implementation phases for future agents

| Phase | Deliverable | Acceptance criteria |
|---|---|---|
| P0 — capability audit | Extend the technology map with explicit physical-systems gaps only after confirming current main and open PR state | No duplicate skill/catalog; every claim has source and evidence state |
| P1 — profile contract | Optional task-scoped physical-system profile schema and synthetic fixtures | Schema validates authorization, hardware identity, risk, interfaces, toolchain, tests and rollback |
| P2 — documentation pack | Reusable discovery, firmware, protocol, simulation, HIL and safety checklists | Installed through existing pack manager; no default runtime or tool installation |
| P3 — one bounded pilot | Select one non-safety-critical, owned device/project and pin its actual toolchain | Reproducible build/test, human-approved bench test, rollback demonstrated |
| P4 — compatibility evidence | Record supported boards/toolchains/simulators by exact version and host | Runtime-verified only after tests on real hardware; unknown remains explicit |
| P5 — controlled operations | Add approval-bound flash/deploy/actuation adapters only if a real pilot requires them | Default-deny, allowlisted device, human confirmation, emergency stop and recovery test |

Each phase is a separate reviewable change. Do not add a universal hardware skill or install toolchains before a concrete target and validation environment exist.

## 8. Acceptance criteria

- [ ] Existing capability map, skills, action tags, platform roadmap and open PRs re-inspected before implementation.
- [ ] No second agent registry, workflow engine, task store, Brain, installer or provider router.
- [ ] A physical-system task can declare ownership, authorization, interfaces, hardware/toolchain versions, risk and rollback.
- [ ] Simulation and real-hardware evidence are reported separately.
- [ ] Physical actuation and firmware deployment are human-approved and default-deny.
- [ ] Secrets and private telemetry are excluded from model context and public artifacts.
- [ ] One disposable or owned-device pilot passes independent verification before a capability is marked runtime-verified.
- [ ] No unsupported language, board, simulator, device or vendor compatibility is claimed.
- [ ] Installation and removal are performed only through existing safe pack/installer mechanisms with explicit approval.

## 9. Explicit non-goals

- No universal "hack any device" agent.
- No autonomous drone patrol, vehicle control, HVAC control or other unsupervised physical actuation.
- No general-purpose hardware/firmware toolchain installer.
- No new orchestration, memory, knowledge graph, model router or agent registry.
- No assertion that the video's anecdotes, security findings, medical outcomes, scientific discoveries, cost savings or performance multipliers have been independently verified.
- No new programming language or framework support claim based on this transcript alone.

## 10. Repository owners and related work

Reuse the canonical owners rather than creating parallel systems:

- `docs/technology-capability-map.md` and `docs/frontend-engineering/technology-capability-catalog.md`: language, framework and skill coverage.
- `skills/polyglot-application-engineering/`: broad language/system implementation guidance.
- `docs/agent-intelligence-architecture.md`: future task-to-skill/runtime capability resolution.
- `docs/agent-harness-engineering.md` and `docs/autonomous-agent-execution-safety-and-orchestration.md`: bounded execution, evidence and safety.
- `docs/action-tag-driven-ai-os-composition.md`: extensible action and capability composition.
- `docs/application-capability-catalog.md`: reusable application domains.
- `docs/ai-native-engineering-control-plane.md`: ownership and approval boundaries.

Related work was inspected before proposing this guide: merged PR #220 (polyglot engineering), #245 (technology/skill capability resolution), #246 (language and capability audit), and open PRs #257 (autonomous execution safety), #258 (agent harness), #261 (AI-callable capabilities), and #277 (software-factory roadmap). This document is limited to the uncovered physical-systems/device/digital-twin specialization and its safety/verification requirements.
