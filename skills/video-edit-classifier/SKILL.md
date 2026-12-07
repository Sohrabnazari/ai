---
name: video-edit-classifier
description: Classify video footage by content category, intended editing style, and delivery format, then route to the correct editing playbook and reference profile.
---

# Video edit classifier

Use this skill before editing when the footage type or editing approach is unknown, or when multiple source types are mixed. Read the installed video-editing taxonomy and category playbooks from the Video Editing pack.

## Three independent classification axes

1. **Content category:** what the footage contains (anime, gameplay, talking head, interview, podcast, etc.).
2. **Editing style:** how the user wants it edited (AMV velocity, gameplay highlights, clean talking head, documentary interview, meme, cinematic trailer, etc.).
3. **Delivery format:** where/how it will be delivered (YouTube long-form, Shorts, Reels, landscape cinematic, training, internal review).

Do not collapse these into one label. A single video may have one primary and several secondary content categories, multiple style overlays, and one delivery target.

## Classification workflow

1. Run the capability preflight from video-understanding-editing. Record whether evidence comes from native video, sampled frames, audio, metadata or user notes.
2. Probe technical metadata and inspect representative frames across the full duration. Use scene boundaries and denser sampling around fast actions or uncertain segments. Analyze audio/transcript separately when available.
3. Observe: animated vs live action, people count and roles, direct-to-camera vs conversation, screen/game capture, HUD/UI, performance, action, environment, graphics, dialogue and narrative context.
4. Select one primary content category and optional secondary categories from the taxonomy. Never infer identity, intent, or relationship from appearance alone.
5. Select style only from user intent or a supplied reference edit. Do not assume anime means AMV, gameplay means montage, or talking head means fast social editing.
6. Select delivery format from the brief. If absent, inspect source properties and ask only if the choice materially changes framing or editing.
7. Return a classification report with category IDs, confidence (0–1), timestamped evidence, competing candidates, and unresolved ambiguity.
8. Route to the category playbook and relevant style profile. Apply a reference-derived profile as an overlay, not as a replacement for factual, safety, rights or user constraints.
9. If classification confidence is low and the edit outcome differs materially, ask one focused clarification. Otherwise proceed with a documented provisional classification.

## Required output

Write a project-local .ai/config/video-edit-request.json using the request schema/template. Include:
- content.primary, content.secondary and evidence-backed confidence;
- editing.style_profiles and optional reference profile ID;
- delivery platform, aspect ratio, dimensions, FPS, duration, languages and caption requirements;
- inspection mode and limitations;
- requested edit goals, prohibited changes and approval checkpoints.

Do not overwrite existing project configuration. Keep private media, transcripts, identities, brand details and user-specific style settings in the project.

## Routing

- Anime/animation → anime-animation playbook; choose AMV, emotional, dialogue or trailer style explicitly.
- Gameplay/esports → gameplay-esports playbook; choose highlights, funny, tutorial or hype style.
- Talking head → talking-head playbook; interview and podcast are separate categories.
- Interview/conversation → interview-conversation playbook; preserve complete thoughts and chronology.
- Podcast/panel → podcast-panel playbook; use active-speaker and reaction coverage.
- Tutorial/screencast → tutorial-screencast playbook; prioritize UI legibility and step integrity.
- All other categories → corresponding taxonomy playbook and general video-understanding skill.

## Completion contract

Report primary/secondary content categories, style profiles, delivery format, confidence, evidence timestamps, selected playbooks and unresolved uncertainty. Classification is a routing decision, not a claim that the model has continuous video understanding.
