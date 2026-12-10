# yt-research

SQLite + full-text search store for YouTube video metadata, used to generate content ideas. Stdlib Python only. Database: `data/yt.db` (ignored by git; override with `YT_RESEARCH_DB`).

```bash
python3 yt_research.py ingest-page GTASHOW TheGoldenNeck      # first ~30 uploads per channel, no key
YT_API_KEY=... python3 yt_research.py ingest-api UCxxxx       # full history, YouTube Data API v3 (free quota)
python3 yt_research.py search "perspective" --game "GTA 5" --max-min 10
python3 yt_research.py top --by ratio --game RDR2 --max-min 10   # views per subscriber
python3 yt_research.py ideas "GTA 5"                              # pattern seeds for the skill
python3 yt_research.py stats
```

Re-run ingest to refresh view counts. `ideas` filters out sexual and gore titles. Use the output as pattern seeds; do not copy the videos.
