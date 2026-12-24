"""Stub OpenAI-compatible model server for DEMO MODE.

This is NOT a real model and NOT a Lemonade server. It returns small,
rule-based canned responses keyed by the agent ROLE tag, so the full
AURA pipeline (including the verifier/critic revision loop) can be
demoed on any machine with nothing installed. The first Builder draft
deliberately omits a "Milestones and risks" section; the Verifier flags
it, the Critic scores it low, and the revision adds it, so the loop is
visible on every demo run.

Run standalone:  python3 stub_server.py [port]   (default 8001)
Or let server.py --demo start it in-process.
"""

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MILESTONE_MARKER = "Milestones and risks"


def _role_of(messages):
    for m in messages:
        if m.get("role") == "system":
            match = re.search(r"ROLE:\s*(\w+)", m.get("content", ""))
            if match:
                return match.group(1)
    return "unknown"


def _user_text(messages):
    return "\n".join(m.get("content", "") for m in messages
                     if m.get("role") == "user")


def stub_response(payload):
    """OpenAI-shaped chat completion response from canned logic."""
    messages = payload.get("messages", [])
    role = _role_of(messages)
    user = _user_text(messages)

    if role == "orchestrator":
        content = json.dumps({"steps": [
            "Draft the main body of the deliverable",
            "Add %s and closing next steps" % MILESTONE_MARKER.lower(),
        ]})
    elif role == "researcher":
        step = user.split("Plan step:")[-1].strip().split("\n")[0]
        content = ("Notes for '%s': keep it concrete and short; address the "
                   "task directly; a complete draft needs a %s section."
                   % (step, MILESTONE_MARKER.lower()))
    elif role == "builder":
        if "REVISION" in user:
            content = ("Main body: the deliverable drafted in full, addressing "
                       "the task directly with concrete detail.\n\n"
                       "## %s\n\n- Milestone 1: draft complete and reviewed.\n"
                       "- Milestone 2: feedback incorporated, final version "
                       "shared.\n- Risk: scope creep; mitigated by fixing "
                       "requirements up front.\n\nClosing next steps: share "
                       "the draft, collect feedback, finalise."
                       % MILESTONE_MARKER)
        else:
            content = ("Main body: the deliverable drafted in full, addressing "
                       "the task directly with concrete detail. (First draft: "
                       "structure and closing still to come.)")
    elif role == "verifier":
        if MILESTONE_MARKER in user:
            content = json.dumps({"passed": True, "issues": []})
        else:
            content = json.dumps({"passed": False, "issues": [
                "Draft has no '%s' section" % MILESTONE_MARKER.lower()]})
    elif role == "critic":
        if MILESTONE_MARKER in user:
            content = json.dumps({"score": 9, "feedback":
                                  "Clear, complete, and usable as drafted."})
        else:
            content = json.dumps({"score": 6, "feedback":
                                  "Solid start but incomplete: it needs a "
                                  "milestones and risks section to be usable."})
    else:
        content = "Stub response."

    prompt_tokens = max(1, len(json.dumps(messages)) // 4)
    completion_tokens = max(1, len(content) // 4)
    return {
        "id": "stub-completion",
        "object": "chat.completion",
        "model": payload.get("model", "stub-model"),
        "choices": [{"index": 0,
                     "message": {"role": "assistant", "content": content},
                     "finish_reason": "stop"}],
        "usage": {"prompt_tokens": prompt_tokens,
                  "completion_tokens": completion_tokens,
                  "total_tokens": prompt_tokens + completion_tokens},
    }


def make_transport():
    """In-process transport with the same logic, for tests and demo mode."""
    def transport(payload):
        return stub_response(payload)
    return transport


class StubHandler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path.endswith("/models"):
            body = json.dumps({"object": "list", "data": [
                {"id": "stub-model", "object": "model"}]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path.endswith("/chat/completions"):
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            body = json.dumps(stub_response(payload)).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()


def serve(port=8001):
    server = ThreadingHTTPServer(("127.0.0.1", port), StubHandler)
    print("Stub model server (DEMO ONLY) on http://127.0.0.1:%d" % port)
    server.serve_forever()


if __name__ == "__main__":
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8001)
