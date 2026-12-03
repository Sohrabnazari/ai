#!/usr/bin/env python3
"""Local live view of the task ledger. Standard library only; loopback only; no network calls out.

    python3 tools/ledger_server.py --ledger .ai/tasks.json --port 8765 [--token SECRET]

    GET  /          live page (open it in any browser pane: Claude desktop, T3 Code, Cursor Simple Browser)
    GET  /state     JSON view model of the ledger
    GET  /events    server-sent events: the current state on connect, then on every ledger change
    POST /event     one agent-neutral event as JSON (see task_ledger.EVENT_KINDS); 204 on success

The ledger file stays the source of truth. The server refuses to bind anything but a loopback address, checks the
Host and Origin headers, caps request bodies, and with --token requires the X-Ledger-Token header on POST /event.
It stores no prompts and no tool output.
"""
from __future__ import annotations

import argparse
import hmac
import ipaddress
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import task_ledger as tl  # noqa: E402

MAX_BODY = 16 * 1024
POLL_SECONDS = 0.4
HEARTBEAT_SECONDS = 15.0


def is_loopback(host: str) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def view(path: Path) -> dict:
    """The state the page renders. Built from the ledger on every request; never cached."""
    data = tl.load(path)
    counts = tl.counts(data) if data["milestones"] else {"done": 0, "blocked": 0, "in_progress": 0, "todo": 0, "total": 0, "progress": 0}
    running = [r for r in data.get("subtasks", []) if r["status"] == "running"]
    recent = [r for r in data.get("subtasks", []) if r["status"] != "running"][-8:]
    critical = []
    if data["milestones"]:
        try:
            critical = tl.critical_path(data)[:6]
        except (OSError, ValueError, KeyError):
            critical = []
    return {"counts": counts, "current": data.get("current"), "running": running, "recent": recent[::-1],
            "critical": critical, "synced_at": data.get("synced_at", ""), "log": data.get("log", [])[-10:][::-1]}


def signature(path: Path) -> tuple:
    try:
        st = path.stat()
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return (0, 0)


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Task ledger</title>
<style>
:root{color-scheme:light dark;--bg:#faf9f5;--fg:#1f1e1d;--mut:#6f6e68;--line:#d8d6cc;--acc:#d97757;--ok:#2f7d4f;--bad:#b3402a}
@media (prefers-color-scheme:dark){:root{--bg:#262624;--fg:#faf9f5;--mut:#b0aea5;--line:#4a4944;--acc:#d97757;--ok:#6fbf8b;--bad:#e07a65}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.45 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:16px}
h1{font-size:1.25rem;margin:0 0 4px}h2{font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:20px 0 6px}
.bar{height:10px;border-radius:5px;background:var(--line);overflow:hidden}.bar i{display:block;height:100%;background:var(--acc)}
.kpis{display:flex;gap:16px;flex-wrap:wrap;margin-top:8px;color:var(--mut)}.kpis b{color:var(--fg)}
ul{list-style:none;margin:0;padding:0}li{padding:6px 0;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
.mut{color:var(--mut)}.pill{display:inline-block;padding:0 8px;border-radius:999px;border:1px solid var(--line);font-size:.8rem}
#conn{float:right;font-size:.8rem}#conn.on{color:var(--ok)}#conn.off{color:var(--bad)}
</style>
<main>
<span id="conn" class="off">connecting</span>
<h1>Task ledger</h1>
<div class="bar"><i id="bar" style="width:0%"></i></div>
<div class="kpis" id="kpis"></div>
<h2>Current task</h2><div id="current" class="mut">none</div>
<h2>Running now</h2><ul id="running"></ul>
<h2>Recently finished</h2><ul id="recent"></ul>
<h2>Critical path</h2><ul id="critical"></ul>
</main>
<script>
const $=id=>document.getElementById(id);
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function render(v){
  const c=v.counts;$('bar').style.width=c.progress+'%';
  $('kpis').innerHTML='<span><b>'+c.progress+'%</b> progress</span><span><b>'+c.done+'</b>/'+c.total+' done</span><span><b>'+c.in_progress+'</b> in progress</span><span><b>'+c.blocked+'</b> blocked</span><span><b>'+c.todo+'</b> to do</span>';
  const cur=v.current;
  $('current').innerHTML=cur?'<b>'+esc(cur.id)+'</b> '+esc(cur.title)+'<ul>'+(cur.steps||[]).slice(-5).map(s=>'<li class="mut">'+esc(s.text)+'</li>').join('')+'</ul>':'none';
  $('running').innerHTML=v.running.length?v.running.map(r=>'<li><span class="pill">'+esc(r.task_id)+'</span> <b>'+esc(r.agent)+'</b> '+esc(r.description)+'</li>').join(''):'<li class="mut">nothing is running</li>';
  $('recent').innerHTML=v.recent.length?v.recent.map(r=>'<li><span class="pill">'+esc(r.status)+'</span> '+esc(r.task_id)+' <b>'+esc(r.agent)+'</b> '+esc(r.description)+'</li>').join(''):'<li class="mut">none yet</li>';
  $('critical').innerHTML=v.critical.length?v.critical.map(r=>'<li><b>'+esc(r.id)+'</b> '+esc(r.title)+' <span class="mut">holds up '+r.total+(r.detail?' · '+esc(r.detail):'')+'</span></li>').join(''):'<li class="mut">no critical path data (run task_ledger.py sync)</li>';
}
function connect(){
  const es=new EventSource('/events');
  es.addEventListener('state',e=>{$('conn').textContent='live';$('conn').className='on';render(JSON.parse(e.data));});
  es.onerror=()=>{$('conn').textContent='reconnecting';$('conn').className='off';};
}
connect();
</script></html>"""


class Handler(BaseHTTPRequestHandler):
    server_version = "ledger-server"
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # keep the terminal quiet
        pass

    # --- guards -----------------------------------------------------------------------------------------
    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        return is_loopback(host)

    def _origin_ok(self) -> bool:
        origin = self.headers.get("Origin")
        if not origin:
            return True
        host = urlsplit(origin).hostname or ""
        return is_loopback(host)

    def _send(self, code: int, body: bytes = b"", ctype: str = "application/json", extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body:
            self.wfile.write(body)

    # --- routes -----------------------------------------------------------------------------------------
    def do_GET(self):
        if not self._host_ok():
            return self._send(403, b'{"error":"host not allowed"}')
        route = urlsplit(self.path).path
        if route == "/":
            return self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        if route == "/state":
            return self._send(200, json.dumps(view(self.server.ledger)).encode())
        if route == "/events":
            return self._stream()
        self._send(404, b'{"error":"not found"}')

    def _stream(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        path, last, beat = self.server.ledger, None, time.monotonic()
        try:
            while not self.server.stopping.is_set():
                sig = signature(path)
                if sig != last:
                    last = sig
                    payload = json.dumps(view(path))
                    self.wfile.write(f"event: state\ndata: {payload}\n\n".encode())
                    self.wfile.flush()
                    beat = time.monotonic()
                elif time.monotonic() - beat > HEARTBEAT_SECONDS:
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
                    beat = time.monotonic()
                time.sleep(POLL_SECONDS)
        except (BrokenPipeError, ConnectionResetError, OSError):
            return

    def do_POST(self):
        if not self._host_ok() or not self._origin_ok():
            return self._send(403, b'{"error":"host or origin not allowed"}')
        if urlsplit(self.path).path != "/event":
            return self._send(404, b'{"error":"not found"}')
        token = self.server.token
        if token and not hmac.compare_digest(self.headers.get("X-Ledger-Token", ""), token):
            return self._send(401, b'{"error":"token required"}')
        if (self.headers.get("Content-Type") or "").split(";")[0].strip() != "application/json":
            return self._send(415, b'{"error":"content type must be application/json"}')
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._send(400, b'{"error":"bad content length"}')
        if length <= 0 or length > MAX_BODY:
            return self._send(413 if length > MAX_BODY else 400, b'{"error":"body size not accepted"}')
        try:
            event = json.loads(self.rfile.read(length))
            if not isinstance(event, dict):
                raise ValueError("body must be an object")
            with tl.locked(self.server.ledger):
                data = tl.load(self.server.ledger)
                tl.apply_event(data, event)
                tl.save(self.server.ledger, data)
        except (ValueError, json.JSONDecodeError) as error:
            return self._send(422, json.dumps({"error": str(error)[:200]}).encode())
        except Exception:  # never leak internals or kill the connection thread
            return self._send(500, b'{"error":"internal error"}')
        self._send(204)


class LedgerServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, ledger: Path, host: str = "127.0.0.1", port: int = 8765, token: str | None = None):
        if not is_loopback(host):
            raise ValueError(f"refusing to bind {host}: the ledger server only listens on loopback")
        super().__init__((host, port), Handler)
        self.ledger, self.token, self.stopping = ledger, token, threading.Event()

    def shutdown(self) -> None:
        self.stopping.set()
        super().shutdown()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ledger", default=".ai/tasks.json")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--token", default=None, help="require this value in X-Ledger-Token on POST /event")
    a = ap.parse_args(argv)
    try:
        server = LedgerServer(Path(a.ledger), a.host, a.port, a.token)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"ledger live view on http://{a.host}:{server.server_address[1]}/  (ledger: {a.ledger})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
