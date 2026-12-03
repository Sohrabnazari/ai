# Timeline workflow

1. Ingest: copy sources read-only, checksum, log frame rate, resolution, codec, audio layout. Create proxies if the source is heavy.
2. Project setup: set timeline frame rate and resolution to the delivery target; name tracks (V1 main, V2 b-roll, V3 titles, A1 dialogue, A2 music, A3 SFX).
3. Assembly: lay selects in story order, then cut to the hook. Remove dead air.
4. Rough cut review: story, pacing, length against the brief.
5. Fine cut: J/L cuts, match cuts, remove filler, check continuity.
6. Audio: dialogue first, then music ducked 12-18 dB under speech, SFX last; normalise to the loudness target.
7. Graphics and titles inside safe areas.
8. Captions: see `captions-subtitles-qa.md`.
9. Colour: see `colour-checklist.md`.
10. Lock picture, version the project file, then export per `delivery-checklist.md`.

Keep version names `project_v01`, `v02`; never overwrite a locked cut.
