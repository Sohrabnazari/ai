# Media Production

Reusable, provider-neutral capability pack for agent-assisted video/audio production.

| Tool | Proposed role | Status |
|---|---|---|
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | Pipeline selection, stage instructions, tool discovery, checkpoints, review | Research complete; adapter not implemented |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | HTML/CSS/JS composition and deterministic frame-accurate rendering | Research complete; adapter not implemented |
| [VoiceStudio](https://github.com/debpalash/VoiceStudio) | Optional local TTS, voice design, transcription, dubbing | Research complete; adapter not implemented |
| FFmpeg | Media probing, decoding, format conversion, frame extraction, and rendering primitives | Operator guidance only; no adapter implemented |

These tools are complementary, not interchangeable. OpenMontage is the pipeline candidate; HyperFrames is an optional renderer; VoiceStudio is an optional local voice tool. OpenMontage already has its own rendering path, so HyperFrames must remain optional until a compatibility test proves value. FFmpeg guidance is a low-level media utility, not a second orchestrator.

## Install

```bash
python3 installer/manage.py plan /path/to/project media-production
python3 installer/manage.py install /path/to/project media-production
python3 installer/manage.py install /path/to/project media-production --apply
npx skills add Sohrabnazari/ai --skill media-production -y -a claude-code
```

The pack stages documentation and templates only. It does not install applications, models, GPU runtimes, API keys, or MCP servers.

## Documents
- [Architecture](architecture.md)
- [Integration contract](integration-contract.md)
- [FFmpeg frame extraction](frame-extraction.md)
- [Tool/license assessment](provider-assessment.md)
- [Six-phase roadmap](roadmap.md)
- [Ahriman pilot](pilot-brief.md)

## Safety
- Verify licenses independently for application code, model weights, voices, fonts, footage, music, and generated assets.
- Voice cloning requires explicit permission from the voice owner.
- Request approval before paid generation, upload, publication, or destructive cleanup.
- Keep secrets, private assets, and generated media in the target project, never this template repository.
- Record tool versions, cost, output hashes, media verification, and human decisions.
- A schema-valid fixture is not runtime evidence.

Current PR status: research, contracts, skill, templates, and validation are included. No upstream application or runtime adapter is claimed as installed or tested.
