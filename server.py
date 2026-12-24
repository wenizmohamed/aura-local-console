"""AURA Local Console server.

Standard library only. Endpoints:
  GET  /            the single-page console UI
  GET  /health      {demo, lemonade_ok, model, base_url}
  POST /run         starts a run; responds with a Server-Sent Events
                    stream of trace events, ending with a "done" event
  GET  /runs/<id>   saved Markdown trace (?format=json for the JSON record)

Normal mode talks to a Lemonade server at LEMONADE_BASE_URL.
Demo mode (--demo or DEMO_MODE=1) starts the bundled stub model server
on a local port and points the console at it. DEMO MODE IS CLEARLY
LABELED in the UI and uses canned responses, not a real model.
"""

import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUNS_DIR = os.path.join(BASE_DIR, "runs")
sys.path.insert(0, BASE_DIR)

from client import ChatClient          # noqa: E402
from runner import run_task            # noqa: E402
from trace import save_run             # noqa: E402

DEMO = "--demo" in sys.argv or os.environ.get("DEMO_MODE") == "1"
STUB_PORT = int(os.environ.get("STUB_PORT", "8001"))
PORT = int(os.environ.get("PORT", "8765"))


def make_client():
    if DEMO:
        return ChatClient(base_url="http://127.0.0.1:%d" % STUB_PORT,
                          model="stub-model")
    return ChatClient()


def start_stub_if_demo():
    if not DEMO:
        return
    import stub_server
    server = ThreadingHTTPServer(("127.0.0.1", STUB_PORT), stub_server.StubHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print("DEMO MODE: stub model server on http://127.0.0.1:%d" % STUB_PORT)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def _send(self, status, body, content_type):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(BASE_DIR, "ui", "index.html"),
                      encoding="utf-8") as fh:
                self._send(200, fh.read(), "text/html; charset=utf-8")
        elif self.path == "/health":
            client = make_client()
            self._send(200, json.dumps({
                "demo": DEMO,
                "lemonade_ok": client.health_check(),
                "model": client.model,
                "base_url": client.base_url,
            }), "application/json")
        elif self.path.startswith("/runs/"):
            run_id = self.path[len("/runs/"):].split("?")[0]
            want_json = "format=json" in self.path
            ext = ".json" if want_json else ".md"
            path = os.path.join(RUNS_DIR, run_id + ext)
            if os.path.isfile(path):
                ctype = "application/json" if want_json else "text/markdown; charset=utf-8"
                with open(path, encoding="utf-8") as fh:
                    self._send(200, fh.read(), ctype)
            else:
                self._send(404, "run not found", "text/plain")
        else:
            self._send(404, "not found", "text/plain")

    def do_POST(self):
        if self.path != "/run":
            self._send(404, "not found", "text/plain")
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            body = {}
        task = (body.get("task") or "").strip()
        material = body.get("material") or ""
        if not task:
            self._send(400, json.dumps({"error": "task is required"}),
                       "application/json")
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True

        def send_event(event):
            try:
                self.wfile.write(("data: %s\n\n" % json.dumps(event)).encode())
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass

        client = make_client()
        try:
            record = run_task(client, task, material, on_event=send_event)
            save_run(record, RUNS_DIR)
            send_event({"type": "done", "run_id": record["run_id"],
                        "deliverable": record["deliverable"],
                        "totals": record["totals"], "demo": DEMO})
        except Exception as exc:  # surface the failure in the stream
            send_event({"type": "error", "message": str(exc)})


def main():
    start_stub_if_demo()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    mode = "DEMO (stub model)" if DEMO else "Lemonade at %s" % make_client().base_url
    print("AURA Local Console on http://127.0.0.1:%d  [%s]" % (PORT, mode))
    server.serve_forever()


if __name__ == "__main__":
    main()
