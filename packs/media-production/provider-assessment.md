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


## Additional external-tool review — 2026-12-04

This review evaluates the tools suggested for the existing Media Production capability. It does not create another orchestrator or install external applications/skills.

| Candidate | Verified facts from upstream | Fit with this repository | Decision now | Future gate |
|---|---|---|---|---|
| [ffmpeg-skill](https://github.com/kajisho5/ffmpeg-skill) | MIT; package version observed: 4.40.6; 41 local FFmpeg tools, Agent Skill and optional stdio MCP server; Python standard-library scripts; FFmpeg 6.1+; Node >=16 for npm CLI; supports Claude Code, Cursor and Codex. Its security policy documents protocol/playlist refusals, path scoping, and prior path-traversal fixes. The scripts/MCP server do not open network connections, but npm/setup downloads the package and FFmpeg, and some optional transcription engines download model weights. | Strongest general-purpose candidate for deterministic local transforms and verification. It overlaps the existing Node.js + FFmpeg Docker execution profile and its skill explicitly owns the command path, so installing both as competing executors would create conflicting instructions. | **Evaluate, do not install yet.** | Compare it against the current Node adapter specification using synthetic fixtures. Inspect the exact pinned release, scripts, MCP permissions, path boundaries, timeout/cancellation, and container behavior. Adopt only one canonical execution path. |
| [ghost-editor](https://github.com/kurbaitaev/ghost-editor) | MIT; specialized talking-head reel editor; upstream says tested on Apple Silicon Mac, Windows port not recently re-tested, Linux and Intel Mac untested. Install includes FFmpeg, Node, Whisper, OpenCV and other media assets; Gemini is used for B-roll checks and sends inspected frames to Google; ElevenLabs is optional for narrator. | Good specialized creative pipeline, but does not fit the user's Linux workstation as a reliable default. It is not a generic media executor and should not become a template dependency. | **Do not install.** | Reconsider only for a dedicated talking-head/reel workflow after Linux support is verified or a supported Mac/Windows environment is selected, and after reviewing all external media/AI data flows. |
| [claude-shorts](https://github.com/AgriciDaniel/claude-shorts) | MIT; Claude Code skill; Python 3.10+, FFmpeg, Node.js 18+, faster-whisper, MediaPipe, OpenCV, PyTorch and Remotion; CUDA is recommended, CPU fallback exists. Setup script installs Python and Node dependencies. | Useful long-form-to-short-form workflow, but Claude-specific and overlaps the existing media-shorts planning skill, video-editing workflow, and the transcript-driven MMD workflow. It adds a second rendering pipeline and substantial dependencies. | **Do not install.** | If short extraction becomes a recurring requirement, benchmark one representative video against the selected canonical pipeline; reuse its scoring rubric or UX ideas rather than adding a second permanent renderer. |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Correct repository owner is OpenMontageInc (the supplied OpenMontagelnc spelling uses a lowercase L). Current upstream license file is AGPL-3.0; the repository describes a large agent-first production platform with pipeline manifests, skills, tools, checkpoints, and multiple providers. | Already assessed and represented in the existing Media Production pack as the pipeline candidate. Its size and overlapping tool registry make vendoring or running a second pipeline unnecessary. AGPL obligations require review before modification, redistribution, or network-hosting a modified version. | **Do not reinstall or vendor. Reuse the existing evaluation and integration boundary.** | Keep the planned adapter behind a CLI/file boundary. Verify current upstream interfaces, license implications, and a real pipeline run before implementation. |
| [Higgsfield Editorial Motion Graphics](https://higgsfield.ai/skills/editorial-motion-graphics) and [official MCP](https://higgsfield.ai/mcp) | Official hosted connector endpoint documented as https://mcp.higgsfield.ai/mcp. Workspace authorization is required; generations consume credits from the selected workspace and save outputs to Higgsfield Assets. | Useful as an optional hosted creative provider. OpenMontage already documents a Higgsfield API provider path, so a separate MCP connection should be used only when it provides a needed capability or direct interactive workflow. | **No local installation. No connection or paid generation without explicit approval.** | Prefer the official connector over unofficial community MCP servers. Before connecting, confirm workspace, permissions, credit budget, data sent, retention/terms, output ownership, and whether the existing provider path already covers the task. |

### Prioritized decision

1. **Now — keep the current platform stable:** retain the existing Media Production pack, media-production skill, FFmpeg/ffprobe guidance, and transcript-driven MMD workflow. No new runtime or dependency is required to complete the current documentation work.
2. **Next — one bounded FFmpeg evaluation:** compare ffmpeg-skill with the existing Node.js + FFmpeg execution profile. Use synthetic media only, a pinned version, path-scoped fixtures, no network egress, and independent verification. Decide whether to adopt it, wrap it, or keep the current profile; do not install both by default.
3. **Later — specialist reel workflow:** evaluate ghost-editor only if talking-head editing becomes a real recurring use case and Linux compatibility is demonstrated. Evaluate claude-shorts only if a concrete long-to-short extraction need is not covered by the canonical pipeline.
4. **Later — hosted creative generation:** connect official Higgsfield MCP only for a user-approved task with explicit workspace and credit limits. Do not build or install an unofficial MCP server for it.
5. **Not planned — second media platform:** do not vendor OpenMontage or introduce another media orchestrator. Continue the existing adapter plan only when the pilot requires it.

### Installation boundary

This GitHub-only authoring session cannot access the user's local /home/sadad/Workstation/Brain/AI filesystem or execute commands on that workstation. Therefore no local skill, npm package, Python environment, FFmpeg binary, MCP server, connector, API key, or video application was installed or changed. The recommendations above are research decisions and future gates, not installation evidence.

### Upstream references

- https://github.com/kajisho5/ffmpeg-skill
- https://github.com/kajisho5/ffmpeg-skill/blob/main/SECURITY.md
- https://github.com/kurbaitaev/ghost-editor
- https://github.com/kurbaitaev/ghost-editor/blob/main/docs/INSTALL.md
- https://github.com/AgriciDaniel/claude-shorts
- https://github.com/OpenMontageInc/OpenMontage
- https://higgsfield.ai/skills/editorial-motion-graphics
- https://higgsfield.ai/enterprise-help-center/platform/integrations

## Baseline execution evidence — 2026-12-04

A small, reproducible baseline was added before deciding whether to adopt the external skill:

- tests/media/ffmpeg-smoke.mjs exercises Node spawn with shell disabled, synthetic media generation, ffprobe inspection, frame extraction, invalid-input rejection, and timeout termination.
- tests/media/Dockerfile.smoke and .github/workflows/media-ffmpeg-smoke.yml run the test in a disposable, non-root container with no network, read-only root filesystem, bounded temporary storage, dropped capabilities, and resource limits.
- Local host execution passed with Node.js 22.16.0 and FFmpeg/ffprobe 7.1.5. A second local run as an unprivileged user also passed. The test generated a 3-second 320×240/30 fps video with AAC audio, extracted three JPEG frames, verified frame dimensions and SHA-256, rejected invalid input, and terminated a timed-out process.
- GitHub Actions [Media FFmpeg smoke run 47383846643](https://github.com/Sohrabnazari/ai/actions/runs/47383846643) passed, including image build and restricted container execution. The CI smoke image is not the production image and is not digest-pinned.

This does not prove that ffmpeg-skill is safe or compatible. Its exact package was not installed or executed; MCP permissions, package scripts, path traversal, protocol/playlist behavior, and independent source review remain part of the P1 comparison. No production Node adapter or runtime integration is implemented.
