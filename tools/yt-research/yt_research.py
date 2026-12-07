#!/usr/bin/env python3
"""Store YouTube video metadata in SQLite and search it later for content ideas.

Stdlib only. Commands:
  ingest-json FILE            load videos from a JSON list (id,title,channel,views,dur,age,game,ratio)
  ingest-page HANDLE...       scrape the first page of /videos for channel handles (no key, ~30 videos each)
  ingest-api CHANNEL_ID...    full uploads playlist through the YouTube Data API (needs YT_API_KEY)
  search QUERY [--game G] [--max-min N] [--min-views N] [--limit N]
  top [--game G] [--max-min N] [--by ratio|views] [--limit N]
  ideas GAME [--limit N]      top patterns for a game, formatted as idea seeds
  stats
"""
import argparse, json, os, re, sqlite3, sys, urllib.request, urllib.parse
from pathlib import Path

DB = Path(os.environ.get("YT_RESEARCH_DB", Path(__file__).parent / "data" / "yt.db"))
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"}


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.executescript("""
    CREATE TABLE IF NOT EXISTS videos(
      id TEXT PRIMARY KEY, channel TEXT, title TEXT, views INTEGER, dur INTEGER,
      age TEXT, game TEXT, ratio REAL, published TEXT, scraped TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS channels(handle TEXT PRIMARY KEY, subs INTEGER);
    CREATE VIRTUAL TABLE IF NOT EXISTS vfts USING fts5(title, channel, content='videos', content_rowid='rowid');
    """)
    return c


def classify(t):
    t = (t or "").lower()
    if re.search(r"gta ?(6|vi)\b|grand theft auto (6|vi)|lucia", t): return "GTA 6"
    if re.search(r"rdr ?2|red dead|arthur|dutch|marston", t): return "RDR2"
    if re.search(r"gta ?5|gta ?v\b|gta online|franklin|trevor|los santos", t): return "GTA 5"
    if re.search(r"gta|vice city|san andreas|liberty city", t): return "Other GTA"
    return "Other"


def upsert(c, v):
    v.setdefault("game", classify(v.get("title")))
    c.execute("""INSERT INTO videos(id,channel,title,views,dur,age,game,ratio,published)
                 VALUES(:id,:channel,:title,:views,:dur,:age,:game,:ratio,:published)
                 ON CONFLICT(id) DO UPDATE SET channel=excluded.channel, title=excluded.title, views=excluded.views, dur=excluded.dur, age=excluded.age, game=excluded.game, ratio=excluded.ratio, published=excluded.published""",
              {k: v.get(k) for k in ("id", "channel", "title", "views", "dur", "age", "game", "ratio", "published")})


def reindex(c):
    c.execute("INSERT INTO vfts(vfts) VALUES('rebuild')")
    c.commit()


def parse_count(s):
    m = re.fullmatch(r"([\d.,]+)\s*([KMB])?", (s or "").strip())
    if not m: return None
    return int(float(m.group(1).replace(",", "")) * {"K": 1e3, "M": 1e6, "B": 1e9, None: 1}[m.group(2)])


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")


def walk(o, f):
    if isinstance(o, dict):
        f(o)
        for x in o.values(): walk(x, f)
    elif isinstance(o, list):
        for x in o: walk(x, f)


def cmd_ingest_json(a):
    c = connect()
    for v in json.load(open(a.file)):
        v.pop("game", None); v.setdefault("published", None)
        upsert(c, v)
    reindex(c); print("ok")


def cmd_ingest_page(a):
    c = connect()
    for h in a.handles:
        h = h.lstrip("@")
        t = fetch(f"https://www.youtube.com/@{h}/videos")
        m = re.search(r"var ytInitialData = (\{.*?\});</script>", t, re.S)
        if not m: print(h, "no data"); continue
        d = json.loads(m.group(1))
        subs = None
        for s in re.findall(r'"content":"([\d.,]+[KMB]?) subscribers?"', t) or []:
            subs = parse_count(s); break
        if subs: c.execute("INSERT OR REPLACE INTO channels VALUES(?,?)", (h, subs))
        n = 0
        def f(o):
            nonlocal n
            if "lockupViewModel" not in o: return
            l = o["lockupViewModel"]; vid = l.get("contentId")
            md = l.get("metadata", {}).get("lockupMetadataViewModel", {})
            title = md.get("title", {}).get("content")
            rows = []
            walk(md, lambda x: rows.append(x["content"]) if isinstance(x.get("content"), str) else None)
            views = next((parse_count(r) for r in rows[1:4] if parse_count(r) is not None), None)
            age = next((r for r in rows if "ago" in r), None)
            dur = None
            walk(l.get("contentImage", {}), lambda x: None)
            for b in re.findall(r'"text":"(\d+(?::\d+)+)"', json.dumps(l)):
                p = [int(z) for z in b.split(":")]; dur = 0
                for z in p: dur = dur * 60 + z
                break
            ratio = round(views / subs, 2) if views and subs else None
            if vid and title:
                upsert(c, dict(id=vid, channel=h, title=title, views=views, dur=dur, age=age, ratio=ratio)); n += 1
        walk(d, f)
        print(h, n)
    reindex(c)


def cmd_ingest_api(a):
    key = os.environ.get("YT_API_KEY")
    if not key: sys.exit("set YT_API_KEY")
    c = connect()
    api = lambda p, **q: json.load(urllib.request.urlopen("https://www.googleapis.com/youtube/v3/" + p + "?" + urllib.parse.urlencode(dict(q, key=key))))
    for cid in a.channel_ids:
        ch = api("channels", part="contentDetails,statistics,snippet", id=cid)["items"][0]
        subs = int(ch["statistics"].get("subscriberCount", 0)); name = ch["snippet"]["title"]
        c.execute("INSERT OR REPLACE INTO channels VALUES(?,?)", (name, subs))
        pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]; tok = None; n = 0
        while True:
            r = api("playlistItems", part="contentDetails", playlistId=pl, maxResults=50, **({"pageToken": tok} if tok else {}))
            ids = ",".join(i["contentDetails"]["videoId"] for i in r["items"])
            for v in api("videos", part="snippet,statistics,contentDetails", id=ids)["items"]:
                dm = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"])
                dur = int(dm.group(1) or 0) * 3600 + int(dm.group(2) or 0) * 60 + int(dm.group(3) or 0)
                views = int(v["statistics"].get("viewCount", 0))
                upsert(c, dict(id=v["id"], channel=name, title=v["snippet"]["title"], views=views, dur=dur, age=None,
                               ratio=round(views / subs, 2) if subs else None, published=v["snippet"]["publishedAt"][:10])); n += 1
            tok = r.get("nextPageToken")
            if not tok or (a.max and n >= a.max): break
        print(name, n)
    reindex(c)


def fmt(r):
    return f"{(r[3] or 0):>10,} {(r[7] or 0):>7}x {int((r[4] or 0)/60):>3}m {r[6]:9} {r[1][:14]:14} {r[2][:80]}  https://youtu.be/{r[0]}"


def where(a, params):
    w = []
    if getattr(a, "game", None): w.append("game=?"); params.append(a.game)
    if getattr(a, "max_min", None): w.append("dur<=?"); params.append(a.max_min * 60)
    if getattr(a, "min_views", None): w.append("views>=?"); params.append(a.min_views)
    return w


def cmd_search(a):
    c = connect(); p = [a.query]; w = ["rowid IN (SELECT rowid FROM vfts WHERE vfts MATCH ?)"] + where(a, p)
    for r in c.execute(f"SELECT * FROM videos WHERE {' AND '.join(w)} ORDER BY views DESC LIMIT {a.limit}", p): print(fmt(r))


def cmd_top(a):
    c = connect(); p = []; w = where(a, p); w.append(f"{a.by} IS NOT NULL")
    for r in c.execute(f"SELECT * FROM videos WHERE {' AND '.join(w)} ORDER BY {a.by} DESC LIMIT {a.limit}", p): print(fmt(r))


def cmd_ideas(a):
    c = connect()
    rows = [r for r in c.execute("SELECT * FROM videos WHERE game=? AND ratio IS NOT NULL AND dur<=600 ORDER BY ratio DESC", (a.game,))
            if not re.search(r"torture|brutal|gore|sex|adult|nude|kiss|naked", r[2], re.I)][:a.limit]
    print(f"# Idea seeds for {a.game}: reshape these patterns, do not copy the video\n")
    for r in rows:
        pat = re.sub(r"\b(gta ?[5v6i]+|rdr ?2|red dead redemption ?2?)\b", "[game]", r[2], flags=re.I)
        pat = re.sub(r"#\d+", "#N", pat)
        print(f"- pattern: {pat}  ({r[3]:,} views, {r[7]}x subs, {int(r[4]/60)} min)")


def cmd_stats(a):
    c = connect()
    print(c.execute("SELECT COUNT(*), COUNT(DISTINCT channel) FROM videos").fetchone())
    for g, n, m in c.execute("SELECT game, COUNT(*), CAST(AVG(views) AS INT) FROM videos GROUP BY game"): print(g, n, m)


p = argparse.ArgumentParser(); s = p.add_subparsers(dest="cmd", required=True)
x = s.add_parser("ingest-json"); x.add_argument("file"); x.set_defaults(f=cmd_ingest_json)
x = s.add_parser("ingest-page"); x.add_argument("handles", nargs="+"); x.set_defaults(f=cmd_ingest_page)
x = s.add_parser("ingest-api"); x.add_argument("channel_ids", nargs="+"); x.add_argument("--max", type=int, default=0, help="optional maximum videos per channel; default: all available uploads"); x.set_defaults(f=cmd_ingest_api)
x = s.add_parser("search"); x.add_argument("query"); x.set_defaults(f=cmd_search)
x = s.add_parser("top"); x.add_argument("--by", choices=["ratio", "views"], default="ratio"); x.set_defaults(f=cmd_top)
for x in (s.choices["search"], s.choices["top"]):
    x.add_argument("--game"); x.add_argument("--max-min", type=int); x.add_argument("--min-views", type=int); x.add_argument("--limit", type=int, default=15)
x = s.add_parser("ideas"); x.add_argument("game"); x.add_argument("--limit", type=int, default=15); x.set_defaults(f=cmd_ideas)
x = s.add_parser("stats"); x.set_defaults(f=cmd_stats)
a = p.parse_args(); a.f(a)
