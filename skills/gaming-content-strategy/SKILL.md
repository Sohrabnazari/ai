---
name: gaming-content-strategy
description: Research and develop original gaming YouTube concepts, titles, thumbnails, scripts and Shorts using evidence-backed patterns from GTA 5, RDR2 and GTA 6. Use when planning gaming videos or evaluating what may attract viewers.
---

# Gaming Content Strategy

## Purpose and boundaries

Create original gaming content using transferable audience-interest patterns, not by reproducing another creator's work. This skill specializes the existing `media-shorts` and `video-editing-workflow` capabilities; it does not replace them.

Load the installed `media-shorts` pack for platform specs, hooks, thumbnail templates and analytics review. Use `video-editing-workflow` for edit planning and `media-production` for rendering. Use the local `tools/yt-research` CLI when it is available and its database is populated.

Never copy or closely imitate another creator's footage, audio, script, title wording, thumbnail composition, branding or distinctive sequence. Do not promise views or virality. Use licensed assets and disclose AI-generated/altered content when required.

## Evidence base

The initial research snapshot contains 1,188 recent uploads from 44 channels (first upload page, about 30 videos per channel; 1,069 had view counts), captured 2026-12-06. It is not a full channel-history census. Game classification was inferred from title keywords, and channel size, upload age, recommendations and paid promotion are confounders.

Directional findings:
- GTA 5: 197 sampled videos; median 99K views. The 3–10 minute bucket had the strongest median views/subscriber ratio (1.63).
- RDR2: 114 sampled videos; median 11K views. Hidden-moment compilations around 9.5 minutes and counterfactual Shorts both appeared among stronger examples.
- GTA 6: 303 sampled videos; median 7.4K views. It had the most uploads and lowest median in this snapshot, suggesting a crowded sample rather than proving the game itself is weak.
- Other GTA: 72 sampled videos; median 18K. Other/non-game: 383; median 14K.

High-performing sampled formats included GTA 5 NPC/AI behavior tests, game-to-game comparisons, NPC-perspective series, RDR2 counterfactual Shorts, hidden/cut-content compilations, developer easter eggs, and small-choice consequence tests. See the installed pack's `gaming-content-patterns.md` for the detailed sample, limitations and examples.

Treat these as hypotheses to test against the target game's mechanics and the channel's own analytics. Views/subscribers is a rough discovery signal, not a causal measure or expected result.

## Workflow

### 1. Research the opportunity

1. Confirm the game, target audience, language, format and available footage.
2. Search the research database for recent examples using title, game, duration and views filters. Refresh metadata before drawing current conclusions.
3. Prefer full-history API ingestion where a YouTube Data API key is available; otherwise label first-page samples as partial.
4. Separate observed facts from inferred game labels, creative hypotheses and unknowns.
5. Check whether the mechanic, scene, secret or comparison is real. Use gameplay evidence or reliable sources; do not invent secrets or outcomes.
6. Identify audience intent: curiosity, surprise, nostalgia, debate, mastery, humor or emotional connection.

### 2. Select a repeatable format

Choose one primary format and explain why it fits:
- **Behavior test:** test how NPCs, police, drivers, animals or factions react to a controlled action.
- **Perspective series:** retell a known event from an NPC, witness or secondary character's point of view.
- **Comparison:** test one specific mechanic or design choice across two games or versions.
- **Counterfactual Short:** change one variable in a recognizable situation and show the plausible result.
- **Hidden/cut detail:** demonstrate a verifiable detail, unused feature or rare interaction.
- **Developer easter egg:** explain a subtle intentional detail and show the evidence.
- **Choice consequence:** compare outcomes caused by one small player decision.
- **Player-experience humor:** build a concise, recognizable situation around a genuine gameplay moment.

Do not force a pattern if the game has no verifiable mechanic or footage to support it.

### 3. Build the concept and titles

Write a one-sentence premise with:
- the viewer's question;
- the specific mechanic or event;
- the test or reveal;
- the evidence needed to deliver the promise.

Generate 5 distinct title candidates. Prefer concrete nouns and verbs, a clear curiosity gap and a truthful payoff. Avoid keyword stuffing, fabricated urgency, unsupported claims and near-copies of sample titles. Keep the title understandable without knowing the source creator.

Score each candidate (1–5) for clarity, curiosity, specificity, credibility and fit with the footage. Select the strongest and explain the trade-off. Do not optimize only for click-through rate: the video must satisfy the title promise.

### 4. Design an original thumbnail

Provide a production-ready thumbnail brief:
- one dominant subject or character;
- one readable action, contrast or mystery;
- a clear focal hierarchy and clean background;
- expressive but authentic emotion where relevant;
- optional 0–3 words, only if they add information;
- strong contrast and legibility at mobile size;
- no fake UI, fabricated gameplay, misleading arrows/circles or false scene claims.

Specify 16:9 video or 9:16 Short composition, focal placement, background, lighting, palette, text and what must be excluded. Do not recreate a reference creator's layout. If asked to generate the image, create a new composition from the brief rather than tracing a sample.

### 5. Write the video

For a 2–10 minute video, adapt duration to the idea rather than padding to a fixed target:
- 0–3 s: strongest visual or question;
- 3–15 s: explain the test and stakes;
- body: show evidence in escalating steps, remove dead time, add concise context;
- payoff: answer the question with the clearest result;
- ending: concise conclusion and a relevant next-video prompt.

For a behavior test, keep test conditions comparable and show enough attempts to avoid cherry-picking. For a comparison, compare equivalent situations. For a hidden detail, show where and how to reproduce it. Use chapters when useful, especially beyond five minutes.

### 6. Write the Short

Target 15–60 seconds unless platform requirements or the concept justify otherwise:
- first frame: immediate visual question or surprising result;
- first 1–3 s: no logo or generic introduction;
- middle: one clear escalation or proof sequence;
- ending: payoff, concise context and an optional loop to the opening;
- captions: readable, accurately synchronized and inside platform safe areas.

Do not cut a long video into a Short unless the selected segment has a complete hook and payoff of its own.

### 7. Package and QA

Deliver:
1. Research evidence and its limitations.
2. Chosen format and original premise.
3. Five title candidates with scores and recommendation.
4. Thumbnail brief and optional image-generation prompt.
5. Long-form outline/script with timestamps, or Short script with on-screen text.
6. Footage capture checklist and edit notes.
7. Description, source/credit notes and a small set of relevant hashtags.
8. Two follow-up concepts that extend the same audience interest without repeating the same video.

Before approval, verify the opening delivers the title promise, every factual claim is supported, the thumbnail represents the actual content, footage/music/fonts/voices are licensed, and the final cut has no dead opening or misleading edit.

### 8. Learn from channel analytics

After publication, compare like-for-like videos and record the measurement window:
- impressions and click-through rate for long-form;
- viewed vs swiped away for Shorts;
- average view duration and retention curve;
- views per unique viewer, returning viewers and traffic sources;
- comments that reveal unanswered questions.

Run one controlled packaging or structure experiment at a time. Do not attribute a result to a title or thumbnail change when topic, upload timing, audience or distribution also changed. Update the pattern notes only from repeated evidence, not one viral outlier.

## Required output style

Be specific and production-ready. Label every claim as observed, sourced, inferred or a creative hypothesis. If research data or source footage is unavailable, state the gap and produce a clearly qualified plan rather than inventing evidence.
