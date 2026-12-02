# Tool and license assessment

Assessment date: 2026-11-29. Re-check upstream releases, interfaces, and licenses before implementation or commercial production.

| Tool | Role | Capabilities | License / risk | Decision |
|---|---|---|---|---|
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Production pipeline | Pipeline manifests, stage skills, tool discovery, checkpoints, review, multiple production workflows | Upstream repo identifies AGPL-3.0. Review obligations before modifying, redistributing, or network-hosting a modified version. Assets and provider services have separate terms. | Candidate pipeline orchestrator; integrate by boundary, do not vendor/fork by default. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | Renderer | HTML/CSS/JS compositions, CLI, frame-accurate capture, FFmpeg encoding/audio mix, reusable components | Upstream repo identifies Apache-2.0. Review third-party fonts, footage, music, and codecs separately. | First renderer experiment; authoring model is agent-friendly. |
| [VoiceStudio](https://github.com/debpalash/VoiceStudio) | Local voice utility | Local TTS, voice design/cloning, dubbing, dictation, transcription, audiobook workflows, local API/MCP | App code identifies AGPL-3.0. Upstream README says default OmniVoice weights are CC-BY-NC; check each model's terms separately. App license does not grant voice-cloning rights. | Optional third integration; test local API and Persian quality first. |

OpenMontage may already include a renderer and multiple voice providers. HyperFrames and VoiceStudio must remain optional until a compatibility spike shows measurable value.

## Hardware and quality gates
- Benchmark CPU-only and NVIDIA GPU execution separately.
- The target Legion RTX 4060 is a candidate for local model tests; measure available VRAM, model size, driver compatibility, RAM, and concurrent load.
- Run the same short sample and 10–15 second render on the actual host.
- Evaluate English and Persian separately; language-count claims do not prove natural Persian pronunciation or RTL subtitle correctness.
- Record wall time, peak RAM/VRAM, disk use, failures, manual interventions, and quality.

## Sources
- https://github.com/debpalash/VoiceStudio
- https://github.com/heygen-com/hyperframes
- https://github.com/OpenMontageInc/OpenMontage
- https://github.com/OpenMontageInc/OpenMontage/blob/main/docs/ARCHITECTURE.md

This is a technical starting point, not legal advice or a guarantee that upstream licenses cover weights, fonts, footage, music, voices, or outputs.
