---
name: gaming-short-video-creator
description: Create original short gaming YouTube videos (under 10 minutes) and Shorts for any game (GTA 5, GTA 6, RDR2, or others), plus titles, thumbnails and scripts. Uses viewer-hook patterns measured from 1,188 videos across 44 gaming channels (behavior tests, NPC-perspective series, "A did better than B" comparisons, counterfactual "if X had Y" Shorts, developer easter eggs, hidden-moment compilations, all-choices). Use when the user asks for gaming video ideas, titles, thumbnails, scripts or short-form clips.
---

# Gaming Short Video Creator

Makes new, original gaming videos under 10 minutes and Shorts for any game. The data comes from GTA 5, GTA 6 and RDR2 channels; the patterns transfer to other games. Use the patterns, never the content: no source footage, audio, script, thumbnail, title wording or branding.

Reference data (repo root): `youtube-pattern-analysis.md` (full findings), `youtube-video-sample.md` (41 videos), `youtube-channels-sorted.md` (46 channels). Scrape date 2026-12-06.

## Format target
- Video: 1-10 minutes. Best window in the data: 3-9 minutes for behavior tests and comparisons, 3-5 minutes for POV series.
- Short: 15-60 s, vertical. Best for counterfactual one-liners.

## Patterns that over-performed (views vs. channel size)

| Pattern | Example shape | Evidence | When to use |
|---|---|---|---|
| Behavior / AI test | "How smart are [NPC group] in [game]?" | 0.96M-3.9M views; up to 626x channel subs (GTA 5) | Any game with AI, police, or traffic |
| Comparison | "Things [old game] did better than [new game]" | 1.3M-1.4M | Series or remake debates |
| NPC / other-character POV series | "[Event] From an NPC's Perspective #N" | 2.9M-4.7M; same format worked in GTA 5 and RDR2 | Games with story deaths or scenes |
| Counterfactual Short | "Ending of X if [character] had [item]" | 2.7M at 39 s (RDR2) | Famous scene plus one twist |
| Hidden / cut content | "Yes... These Moments Actually Happen in [game]" | 417K-950K at about 9.5 min | Compilations of verified details |
| Developer easter egg | "[Studio] knew somebody would try this..." | 1.1M on a 50K-sub channel | A detail that looks intentional |
| Small-choice consequence | "If [character] does [small thing], [reaction]" | 190K at 58 s | Games with branching reactions |
| Graphics / mod comparison | "[Game] [platform A] vs [platform B / mod]" | 0.9M | Remasters, mods, patches |
| All outcomes / choices | "[Character] [A] vs [B] - All Outcomes" | 1.27M (GTA 6) | Branching narratives |
| AI-reimagined scene | "[Scene] reimagined by AI" | 239K | Famous cutscene with an AI visual twist |
| Funny NPC / reaction | "NPC [does funny thing]" | 87K | Quick punchline Short |

What did not work: long customization builds without a hook (5K-60K views), and generic "GTA 6 [thing]" uploads in a crowded topic (GTA 6 had the most uploads and lowest median views).

## Do not make these
- Sexual-content scene clips and torture/gore series. They show up as high-ratio hits, but they risk age-restriction, demonetization or removal.
- Copies of a specific video, title or thumbnail.

## Inputs to confirm (ask only if missing)
1. Game (or "any")
2. Format: Short or 1-10 min video
3. Pattern or hook: behavior test, comparison, POV, counterfactual, hidden detail, easter egg
4. Title language (English default)

## Process

### 1. Pick the pattern and make a game-specific angle
Name the pattern. Tie it to a real mechanic, character or location in the game. If the game lacks a known secret, define a test the viewer can verify, for example "I tested how [group] reacts to [action]".

### 2. Write three original titles (40-60 characters)
- Test: `How Smart Is [X] in [game]?`
- Comparison: `Things [A] did better than [B]`
- POV series: `[Event] From [character]'s Perspective #[N]`
- Counterfactual: `[Scene] if [character] had [item]`
- Hidden detail: `Yes... [Detail] is actually in [game]`
- Easter egg: `[Studio] knew somebody would try this...`

### 3. Thumbnail concept
- One close-up face or subject with an emotion that matches the hook
- 2-4 bold words, high contrast, readable on a phone
- One in-game element that shows the test or twist
- 1280x720 for videos, 1080x1920 for Shorts
- Compose it fresh; do not match another channel's layout

### 4. Script (1-10 min)
- 0-10 s: state the question or twist
- Middle: one test, scene or outcome per segment; short narration; numbered "#N" for series
- Last 20%: the answer or twist payoff, then a "next video" line
- Chapters over 5 minutes

### 5. Short (15-60 s)
- Frame 1: the counterfactual or hook as text and the first visual
- Seconds 1-3: the surprising moment, no intro
- Last 2 s: punchline or loop to frame 1
- Caption under 100 characters, one hashtag

### 6. Output
1. Pattern used and why it fits the game
2. Three titles
3. Thumbnail concept
4. Script beats with timestamps, or Short beats
5. Two more ideas using the same pattern

## Guardrails
- Original footage, voice and thumbnails only
- Do not name the sample creators in titles, captions or scripts
- Do not promise views; the data is a 2026-12-06 snapshot of recent uploads, with game labels from title keywords
- If asked to copy a specific video, decline and offer the pattern version
