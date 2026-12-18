# Media Production

Reusable, provider-neutral capability pack for agent-assisted video/audio production.

| Tool | Proposed role | Status |
|---|---|---|
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Pipeline selection, stage instructions, tool discovery, checkpoints, review | Research complete; adapter not implemented |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML/CSS/JS composition and deterministic frame-accurate rendering | Research complete; adapter not implemented |
| [VoiceStudio](https://github.com/debpalash/VoiceStudio) | Optional local TTS, voice design, transcription, dubbing | Research complete; adapter not implemented |
| Node.js + FFmpeg + Docker | Low-level media inspection, frame extraction and transcoding runtime | Synthetic smoke harness verified; production adapter not implemented |
| Video Studio renderer starter | Deterministic 1080×1920 multi-scene composition with title fade/slide animation and fade-through-black transitions | Implemented starter; no assets, animation, narration, or RTL guarantee |

These tools are complementary, not interchangeable. OpenMontage is the pipeline candidate; HyperFrames is an optional renderer; VoiceStudio is an optional local voice tool. OpenMontage already has its own rendering path, so HyperFrames must remain optional until a compatibility test proves value.

Node.js + FFmpeg is a low-level execution profile, not another orchestrator or renderer framework. It is intended for media inspection and deterministic extraction tasks that the existing pipeline needs. Reuse the Engineering OS task, approval and evidence contracts.

## Install

```bash
python3 installer/manage.py plan /path/to/project @video-studio
python3 installer/manage.py install /path/to/project media-production
python3 installer/manage.py install /path/to/project media-production --apply
npx skills add Sohrabnazari/ai --skill media-production -y -a claude-code
```

The pack stages documentation, schemas, templates, offline validation/rendering tools, and a dependency-free browser Video Studio interface. It does not install FFmpeg, applications, models, GPU runtimes, API keys, or MCP servers.

## Documents
- [Architecture](architecture.md)
- [Integration contract](integration-contract.md)
- [Node.js + FFmpeg Docker execution profile](ffmpeg-nodejs-docker.md)
- [Synthetic FFmpeg smoke harness](../../tests/media/ffmpeg-smoke.mjs) and [CI-only smoke image](../../tests/media/Dockerfile.smoke)
- [Tool/license assessment](provider-assessment.md)
- [Six-phase roadmap](roadmap.md)
- [Ahriman pilot](pilot-brief.md)
- [Creative motion-design and code-based video workflow](creative-motion-design-workflow.md)
- [AI Video Studio workflow](video-studio-workflow.md)
- [Video Studio browser interface](studio-ui/README.md) — interactive local project configuration, live preview, profile import/export, and agent-brief export.
- [Video Studio renderer starter](tools/video-studio-renderer.mjs) — offline, synthetic title-card rendering with ffprobe/hash evidence.
- [Asset catalogue validator](tools/media_asset_catalogue.py) — offline rights, consent, path-confinement, provenance, and SHA-256 checks.
- [Caption compiler](tools/video-studio-captions.mjs) — deterministic SRT/VTT output from approved, timestamped cue data.
- Studio profile and storyboard schemas/templates under schemas/ and templates/.

## Open the Video Studio interface

After installing the pack, open `.ai/vendor/packs/media-production/studio-ui/index.html` in a browser. Configure the topic, platform, duration, visual style, narration, music, captions, assets, and budget. Export the profile JSON and copy the agent brief into Claude Code or Codex. The interface runs locally without a server or API calls. It does not itself generate or render videos.

## Offline commands

Validate a project-local asset catalogue before using any media:

```bash
python3 .ai/vendor/packs/media-production/tools/media_asset_catalogue.py validate .ai/media/studio/asset-catalogue.json --workspace .
```

Compile approved timestamped cues into subtitle sidecars:

```bash
node .ai/vendor/packs/media-production/tools/video-studio-captions.mjs --input .ai/media/studio/captions.json --output .ai/media/studio/captions.srt --workspace .
```

The offline scene composer is a synthetic preview foundation, not the full studio renderer. It supports up to 30 contiguous scenes, per-scene background/text colors, title fade/slide animation, and cut/fade/dissolve (fade-through-black) transitions. It still has no external assets, narration/music, rich object animation, or RTL shaping guarantee.

## Safety
- Verify licenses independently for application code, model weights, voices, fonts, footage, music, and generated assets.
- Voice cloning requires explicit permission from the voice owner.
- Request approval before paid generation, upload, publication, or destructive cleanup.
- Keep secrets, private assets, and generated media in the target project, never this template repository.
- Record tool versions, image digest, cost, output hashes, media verification, and human decisions.
- Process untrusted media in isolated, resource-limited workers with network egress disabled.
- A schema-valid fixture is not runtime evidence.

Current PR status: research, contracts, skill, templates, and validation are included. The CI-only smoke image exercises the offline multi-scene vertical composition foundation: three synthetic scenes, per-scene color, title fade/slide, fade-through-black transitions, representative frame hashes and ffprobe verification. It is not the full production renderer. The asset catalogue validator verifies local bytes and rights metadata but does not search or fetch external catalogues. The caption compiler generates SRT/VTT files from approved timestamps; it does not transcribe audio or generate speech. The offline scene composer renders deterministic placeholder scenes with basic title motion and transitions. It does not yet support external visual assets, narration, music, rich object animation, burned-in captions, or RTL guarantees. No upstream application, third-party skill, MCP server, paid provider, or customer production media is claimed as installed or tested.
