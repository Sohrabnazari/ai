# Media production architecture

Media production is an optional downstream capability. It consumes approved task intent and project context and emits media artifacts plus evidence. It does not own Brain data, task state, approvals, model routing, or provider credentials.

```mermaid
flowchart TB
  B[Global / Project Brain] --> OS[Engineering OS: approved brief]
  OS --> HUB[AI Coding Hub / coding agent]
  HUB --> MP[Media Production pack + skill]
  MP --> OM[OpenMontage: pipeline and stages]
  OM --> VS[VoiceStudio: optional local voice]
  OM --> HF[HyperFrames: optional renderer]
  OM --> AS[Licensed / original assets]
  VS --> OM
  AS --> HF
  OM --> HF
  HF --> OUT[Video + captions + run evidence]
  OUT --> ART[Project media library / Hub artifacts]
  ART --> OS
```

This is a target logical flow, not a deployed topology. The current branch supplies contracts only.

## Ownership
1. AI Native platform: project/task identity, approvals, budget policy, audit, and artifact access.
2. Agent skill: production planning, pipeline choice, approvals, and evidence.
3. OpenMontage: production pipeline and stage workflow; do not duplicate its tool registry.
4. HyperFrames: optional deterministic composition/rendering backend.
5. VoiceStudio: optional local voice/dubbing/transcription utility.
6. Project media library: source assets, rights/consent records, outputs, retention.

Start with CLI and file-based boundaries. Add API/MCP adapters only after verifying upstream interfaces and version guarantees. Keep every integration optional.
