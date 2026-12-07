# YouTube research CLI

Local SQLite + FTS5 index for public YouTube video/channel metadata. Python standard library only; SQLite must include FTS5. The database is local and ignored by Git.

## Commands

```bash
python3 tools/yt-research/yt_research.py ingest-page GTASHOW TheGoldenNeck
YT_API_KEY=... python3 tools/yt-research/yt_research.py ingest-api UCxxxx
python3 tools/yt-research/yt_research.py search "perspective" --game "GTA 5" --max-min 10
python3 tools/yt-research/yt_research.py top --by ratio --game RDR2 --max-min 10
python3 tools/yt-research/yt_research.py ideas "GTA 5"
python3 tools/yt-research/yt_research.py stats
```

- `ingest-page HANDLE...`: best-effort public uploads-page extraction (usually around 30 recent uploads per channel); YouTube markup can change.
- `ingest-api CHANNEL_ID...`: paginates the channel uploads playlist and fetches video statistics. By default it continues through the full playlist. Use `--max N` to cap videos per channel. Requires a YouTube Data API v3 key in `YT_API_KEY`; quota applies.
- `search`: full-text title/channel search, with optional game, duration and minimum-view filters.
- `top --by ratio|views`: ranks by views/subscriber ratio or raw views. Ratio is only meaningful when subscriber counts are available.
- `ideas GAME`: prints high-ratio examples as research seeds and filters obvious sexual/gore terms. It does not generate or guarantee successful ideas.

Refresh ingestion to update metadata. Data can be incomplete, hidden or stale. Respect YouTube terms, API quota and rate limits. Do not store credentials in the database or commit the database file.
