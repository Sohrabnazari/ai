# Video editing category playbooks

The content category describes **what the footage contains**; the editing style describes **how it should be edited**; delivery format describes **where and how it is delivered**. Keep these axes separate. A video can combine several content categories and style overlays.

## Category routing

| Content category | Typical source | Primary editing priorities | Common style profiles |
|---|---|---|---|
| Anime and animation | Anime, cartoons, animated scenes | Character/action continuity, expression, dialogue context, music timing, source frame rate | AMV/velocity, emotional cinematic, dialogue scene, trailer |
| Gameplay and esports | Gameplay capture, HUD, POV, match footage | Preserve game context/HUD, event timing, player POV, highlight selection, replay clarity | Highlights, funny/meme, tutorial, esports hype |
| Talking head | One person speaking to camera | Speech clarity, natural rhythm, dead-air removal, eye contact, captions, supporting B-roll | Clean presenter, fast social, educational |
| Interview and conversation | Interviewer/guest, two-person or multi-person dialogue | Meaning-preserving selects, speaker continuity, eyelines, reactions, J/L cuts | Documentary interview, clean conversation, social clips |
| Podcast and panel | Studio or remote multi-speaker conversation | Active-speaker switching, wide master, audio quality, speaker labels, chapter structure | Multicam podcast, highlight clips |
| Vlog and lifestyle | Daily life, personal experiences | Narrative progression, location context, voiceover, B-roll bridges, natural sound | Vlog storytelling, travel diary, minimal natural |
| Documentary and reportage | Real people/events, evidence, narration | Factual accuracy, source provenance, chronology, context, interview integrity | Observational, investigative, journalistic |
| Cinematic narrative | Short film, dramatic scene, game cinematic | Story beats, shot/reverse-shot, eyelines, action continuity, emotional pacing | Trailer, teaser, dramatic scene, cinematic montage |
| Music and performance | Music video, concert, singer, band | Musical phrasing, performance coverage, beat/action alignment, sync | Performance edit, conceptual montage, lyric-led |
| Sports and action | Sports, competition, training | Action direction, key moments, score/context, replays, motion readability | Hype, replay analysis, documentary |
| Tutorial and screencast | Software, screen recording, product walkthrough | Legibility, cursor focus, step completeness, UI zooms, narration sync | Clean tutorial, fast tips, course lesson |
| Education and explainer | Teaching, concepts, diagrams | Concept sequence, visual examples, readable diagrams, captions, cognitive load | Motion-design explainer, presenter-led lesson |
| Reaction and commentary | Creator reacting to source material | Reaction timing, source context, rights, picture-in-picture balance | Reaction short, commentary, meme |
| Travel and adventure | Locations, journeys, outdoors | Geographic continuity, establishing shots, experience arc, natural sound | Travel story, cinematic travel montage |
| Events and recaps | Wedding, conference, celebration, ceremony | Key moments, consent, chronology, speech clarity, emotional reactions | Highlight film, recap, documentary |
| Product and commercial | Product, brand, advertisement | Feature proof, hero shots, brand system, claims, CTA, legal copy | Product ad, launch teaser, polished review |
| Meme and social-native | Meme, short social clip | Setup/punchline, context, timing, captions, selective effects | Fast meme, reaction, remix |
| News and current affairs | Presenter, field report, news package | Accuracy, attribution, dates, source context, clean lower thirds | News package, explainer, interview |
| Review and unboxing | Product opening, review, comparison | Evidence, detail shots, pros/cons, verdict, product identity | Review, comparison, creator short |
| Dance and choreography | Dance, choreography, performance | Full-body framing, movement continuity, rhythm, camera coverage | Performance edit, music-synced montage |
| Fashion and beauty | Fashion, makeup, styling | Detail shots, skin tone, product truth, transitions, brand consistency | Editorial montage, tutorial, commercial |
| Cooking and food | Recipe, food preparation | Step order, technique visibility, ingredient labels, timing, final plate | Recipe tutorial, food montage, creator short |
| Automotive and motorsport | Cars, driving, motorsport | Vehicle/action continuity, safe context, motion direction, engine sound | Automotive cinematic, review, race recap |
| Nature and wildlife | Animals, landscape, field observation | Natural behavior, patience, ecological context, provenance | Observational, cinematic nature, education |
| Archival and history | Historical footage, photos, documents | Provenance, dates, source labels, restoration disclosure, chronology | Historical documentary, archive montage |
| Motion graphics and abstract animation | Typography, vectors, abstract visuals | Design system, visual hierarchy, deterministic timing, legibility | Motion-design explainer, title sequence |

## Classification procedure

1. Inspect video capabilities first. Native video, sampled frames, audio-assisted, and metadata-only are different evidence levels.
2. Use metadata, contact sheets, timestamped frames, scene boundaries, and audio/transcript evidence where available.
3. Assign one primary content category and zero or more secondary categories. A gameplay stream with a facecam may be gameplay/esports primary and talking-head secondary.
4. Assign editing-style profiles only from user intent or a supplied reference edit. Never infer that anime automatically means AMV or that a presenter automatically means fast social captions.
5. Assign delivery format independently: platform, aspect ratio, duration, resolution, frame rate, language and caption requirements.
6. Include confidence and timestamped evidence for each classification. If two categories are plausible, keep both with confidence; ask one concise clarification only when the distinction changes the edit.
7. Route to the relevant category playbook, then apply the reference-derived profile as an overlay. A reference profile cannot override rights, factual integrity, accessibility, or explicit user constraints.

## Category-specific guidance

### Anime and animation
- Identify scene boundaries, characters, dialogue, action and original frame cadence before applying effects.
- Separate AMV velocity edits, emotional character edits, dialogue scene edits and cinematic trailers.
- Use impact frames, speed ramps, shakes, flashes and glow only at motivated action/music anchors; avoid stacking effects on every beat.
- For emotional edits, prioritize expression, gaze and eye close-ups when narration or scene meaning supports them. Do not turn a keyword match into an unconditional zoom.
- Preserve dialogue context, source aspect ratio and animation cadence. Avoid frame blending that creates ghosting.

### Gameplay and esports
- Detect match events, eliminations, objectives, wins/losses, reactions and HUD changes; preserve enough lead-in and follow-through to understand the play.
- Keep HUD, minimap, scoreboard and player names visible when they carry meaning.
- Distinguish highlights, comedic edits, tutorials, full-match recaps and esports hype. Each needs different pacing and effects.
- Use replay/slow motion only when clearly labeled and do not present replays as new events.
- Preserve original game audio when it conveys gameplay cues; mix commentary/music without masking callouts.

### Talking head
- Preserve sentence meaning and natural cadence. Remove dead air with handles; do not cut breaths or gestures so aggressively that speech feels synthetic.
- Use subtle punch-ins for emphasis or visual reset, not every sentence or keyword.
- Add B-roll only when it supports the spoken point. Keep face and eye line consistent.
- Captions must be accurate, readable, synchronized and within platform safe areas.

### Interview and conversation
- Build selects around complete thoughts, not isolated sentences.
- Use reaction shots and B-roll without misrepresenting when they occurred.
- Preserve speaker identity, eyelines, chronology and question/answer context.
- Use J/L cuts to improve flow; keep multicamera switching motivated by speaker or reaction.

### Podcast and panel
- Establish a clean wide/master view; switch to active speaker and reactions when appropriate.
- Normalize dialogue, remove only distracting noise, and preserve overlap when it carries meaning.
- Add speaker labels and chapters where useful. Do not auto-switch on false speaker detections without review.

### Tutorial and screencast
- Keep the interface readable at the final delivery resolution.
- Zoom to relevant controls with clear return framing; do not crop out state changes or navigation context.
- Use step numbers, callouts and chapters. Keep cursor emphasis subtle and consistent.
- Verify that the demonstrated UI state and narration match.

### Documentary, news and history
- Preserve chronology, provenance, source attribution and uncertainty.
- Do not use reaction shots or B-roll in a way that implies an event occurred when it did not.
- Distinguish original footage, reconstruction, generated visuals and illustrative graphics.
- Require review of sensitive, disputed or potentially misleading edits.

### Music, dance and sports
- Analyze musical phrases and action phases, not only individual beats.
- Preserve full-body or full-action context where movement matters.
- Use slow motion/replays to clarify a moment; label altered speed where context requires it.
- Do not sacrifice movement continuity for arbitrary beat cuts.

### Product, fashion, food and automotive
- Show proof for claims and maintain product/brand accuracy.
- Protect skin tones and material appearance; avoid colour grades that misrepresent products.
- Use macro/detail shots when they explain features, not as random decoration.
- Follow approved logos, fonts, brand guidelines and legal copy.

### Travel, vlog, events and nature
- Build a coherent experience arc and retain geographic/context cues.
- Preserve natural sound and meaningful pauses.
- Respect participant consent and privacy, especially for private events and bystanders.
- Do not fabricate animal behavior or imply staged sequences are documentary evidence.

## Style overlay precedence

1. Safety, rights, consent, factual integrity and user constraints.
2. Explicit user direction and approved deliverable specification.
3. An approved reference-derived edit profile.
4. Content-category playbook defaults.
5. General cinematic preferences.

A category playbook is a starting point, not an instruction to apply every technique. Record which rules were selected, skipped, adapted and why.
