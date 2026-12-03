import http.client, json, socket, sys, tempfile, threading, time, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import ledger_server as ls  # noqa: E402
import task_ledger as tl  # noqa: E402


def request(port, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    payload = json.dumps(body) if isinstance(body, (dict, list)) else body
    conn.request(method, path, payload, headers or {})
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    return resp.status, data


JSON = {"Content-Type": "application/json"}


class ApplyEventTests(unittest.TestCase):
    def fresh(self):
        return {"milestones": [], "current": None, "overrides": {}, "log": [], "subtasks": []}

    def test_subagent_lifecycle_for_any_agent(self):
        data = self.fresh()
        tl.apply_event(data, {"agent": "cursor", "kind": "subagent_start", "id": "a1", "text": "map schemas"})
        self.assertEqual((data["subtasks"][0]["agent"], data["subtasks"][0]["status"]), ("cursor", "running"))
        tl.apply_event(data, {"agent": "cursor", "kind": "subagent_stop", "id": "a1"})
        self.assertEqual(data["subtasks"][0]["status"], "done")

    def test_same_id_from_two_agents_does_not_collide(self):
        data = self.fresh()
        tl.apply_event(data, {"agent": "cursor", "kind": "subagent_start", "id": "1"})
        tl.apply_event(data, {"agent": "codex", "kind": "subagent_start", "id": "1"})
        self.assertEqual(len(data["subtasks"]), 2)
        tl.apply_event(data, {"agent": "codex", "kind": "subagent_stop", "id": "1"})
        self.assertEqual(sorted(r["status"] for r in data["subtasks"]), ["done", "running"])

    def test_step_goes_on_current_task_only(self):
        data = self.fresh()
        tl.apply_event(data, {"agent": "codex", "kind": "step", "text": "x"})
        self.assertEqual(data["current"], None)
        data["current"] = {"id": "B", "title": "b", "steps": []}
        tl.apply_event(data, {"agent": "codex", "kind": "step", "text": "wrote schema"})
        self.assertEqual(data["current"]["steps"][0]["text"], "codex: wrote schema")

    def test_malformed_events_are_refused(self):
        data = self.fresh()
        for bad in ({}, {"agent": "x y", "kind": "step"}, {"agent": "a", "kind": "nope"}, {"agent": "a", "kind": "subagent_start"},
                    {"agent": "a", "kind": "subagent_start", "id": "bad id!"}, {"agent": "a", "kind": "step", "text": 5}):
            with self.assertRaises(ValueError):
                tl.apply_event(data, bad)

    def test_text_is_clipped_and_extra_fields_are_not_stored(self):
        data = self.fresh()
        tl.apply_event(data, {"agent": "a", "kind": "subagent_start", "id": "i", "text": "x" * 500, "prompt": "SECRET", "cwd": "/home/u"})
        self.assertEqual(len(data["subtasks"][0]["description"]), 80)
        self.assertNotIn("SECRET", json.dumps(data))
        self.assertNotIn("/home/u", json.dumps(data))


class ServerTests(unittest.TestCase):
    def start(self, token=None):
        self.dir = tempfile.TemporaryDirectory()
        self.ledger = Path(self.dir.name, "tasks.json")
        self.srv = ls.LedgerServer(self.ledger, port=0, token=token)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.addCleanup(self.stop)

    def stop(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.dir.cleanup()

    def test_refuses_non_loopback_bind(self):
        for host in ("0.0.0.0", "192.168.1.5", "example.com"):
            with self.assertRaises(ValueError):
                ls.LedgerServer(Path("x.json"), host=host, port=0)

    def test_page_state_and_404(self):
        self.start()
        status, body = request(self.port, "GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"EventSource('/events')", body)
        status, body = request(self.port, "GET", "/state")
        self.assertEqual((status, json.loads(body)["counts"]["total"]), (200, 0))
        self.assertEqual(request(self.port, "GET", "/nope")[0], 404)

    def test_post_event_updates_state(self):
        self.start()
        ev = {"agent": "cursor", "kind": "subagent_start", "id": "z", "text": "work"}
        self.assertEqual(request(self.port, "POST", "/event", ev, JSON)[0], 204)
        running = json.loads(request(self.port, "GET", "/state")[1])["running"]
        self.assertEqual([r["agent"] for r in running], ["cursor"])

    def test_guards_on_post(self):
        self.start(token="s3cret")
        ev = {"agent": "a", "kind": "subagent_start", "id": "z"}
        self.assertEqual(request(self.port, "POST", "/event", ev, JSON)[0], 401)
        self.assertEqual(request(self.port, "POST", "/event", ev, {**JSON, "X-Ledger-Token": "wrong"})[0], 401)
        ok = {**JSON, "X-Ledger-Token": "s3cret"}
        self.assertEqual(request(self.port, "POST", "/event", ev, {**ok, "Origin": "https://evil.example"})[0], 403)
        self.assertEqual(request(self.port, "POST", "/event", ev, {**ok, "Host": "evil.example"})[0], 403)
        self.assertEqual(request(self.port, "POST", "/event", ev, {"X-Ledger-Token": "s3cret", "Content-Type": "text/plain"})[0], 415)
        self.assertEqual(request(self.port, "POST", "/event", {"agent": "a", "kind": "bogus"}, ok)[0], 422)
        self.assertEqual(request(self.port, "POST", "/event", "{not json", ok)[0], 422)
        self.assertEqual(request(self.port, "POST", "/event", "[]", ok)[0], 422)
        self.assertEqual(request(self.port, "POST", "/event", "x" * (ls.MAX_BODY + 1), ok)[0], 413)
        self.assertEqual(request(self.port, "POST", "/event", ev, {**ok, "Origin": "http://localhost:3000"})[0], 204)

    def test_events_stream_pushes_on_change(self):
        self.start()
        sock = socket.create_connection(("127.0.0.1", self.port), timeout=5)
        sock.sendall(b"GET /events HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        buf = b""
        deadline = time.time() + 5
        while b"event: state" not in buf and time.time() < deadline:
            buf += sock.recv(65536)
        self.assertIn(b"text/event-stream", buf)
        self.assertIn(b"event: state", buf)
        first_count = buf.count(b"event: state")
        ev = {"agent": "codex", "kind": "subagent_start", "id": "live", "text": "pushed"}
        self.assertEqual(request(self.port, "POST", "/event", ev, JSON)[0], 204)
        deadline = time.time() + 5
        while buf.count(b"event: state") <= first_count and time.time() < deadline:
            buf += sock.recv(65536)
        sock.close()
        self.assertGreater(buf.count(b"event: state"), first_count)
        self.assertIn(b"pushed", buf)

    def test_concurrent_posts_are_not_lost(self):
        self.start()
        errors = []

        def post(i):
            ev = {"agent": "a", "kind": "subagent_start", "id": f"id{i}", "text": "x"}
            if request(self.port, "POST", "/event", ev, JSON)[0] != 204:
                errors.append(i)

        threads = [threading.Thread(target=post, args=(i,)) for i in range(20)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(errors, [])
        self.assertEqual(len(json.loads(request(self.port, "GET", "/state")[1])["running"]), 20)


if __name__ == "__main__":
    unittest.main()
