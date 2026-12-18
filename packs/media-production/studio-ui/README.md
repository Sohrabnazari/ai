# Video Studio UI

A self-contained, dependency-free browser interface for configuring a video production profile.

## Open

After installing the `media-production` pack, open this file in a browser:

`.ai/vendor/packs/media-production/studio-ui/index.html`

It runs from the local filesystem. It does not need a web server, Node runtime, database, account, network access, API key, or external fonts/scripts.

## Configure

The interface lets users select:

- Project topic, audience, category, language, tone, hook, key points, agent-written or user-provided script text, and CTA.
- Instagram Reels, YouTube Shorts, TikTok, or generic vertical output; 10–180 seconds; 24/30/60 FPS.
- Isometric, diorama, clay, paper, or flat-motion visual style; source strategy; colour palette; animation intensity; pacing; and transitions.
- Narration mode and voice direction; music source, mood and intensity; sound effects.
- Caption style, position, burn-in and SRT/VTT sidecar format.
- Delivery files, allowed asset sources, and a maximum estimated generation budget.

The live composition preview is illustrative. It is not a rendered frame or proof that a selected renderer/provider is installed.

## Export and use with an agent

1. Export the profile JSON and keep it in the target project's private media workspace, for example `.ai/media/studio/profile.json`.
2. Copy the agent brief and paste it into Claude Code or Codex, attaching the exported profile.
3. The agent must inspect installed tools and actual provider configuration, then follow `video-studio-workflow.md`.
4. The agent must request approval before paid generation, external upload, final release, or publication.

The UI can import a previously exported profile to continue editing it. It does not store API credentials or automatically persist project content.

## Explicit limitations

- Configuration and profile export only. The UI does not itself generate scripts, call AI providers, synthesize narration, fetch assets, render MP4 files, or publish content.
- Output is fixed to vertical 9:16 at 1080 × 1920 MP4 in this first version.
- Locale-specific typography, bidi/RTL shaping, pronunciation, and subtitle quality must be independently verified.
- A selected provider-backed feature is a request, not proof of provider availability. The agent must fail closed when unavailable.
