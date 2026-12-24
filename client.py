"""Minimal OpenAI-compatible chat client for a Lemonade server.

Talks only to LEMONADE_BASE_URL (default http://localhost:8000/api/v1).
Standard library only. A custom transport callable can be injected for
tests and for the bundled stub model server.
"""

import json
import os
import time
import urllib.request
import urllib.error
from dataclasses import dataclass


@dataclass
class ChatResult:
    content: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float


def _estimate_tokens(text):
    # Rough fallback when the server does not report usage (~4 chars/token).
    return max(1, len(text) // 4)


class ChatClient:
    def __init__(self, base_url=None, model=None, timeout=120, max_tokens=1024,
                 transport=None):
        self.base_url = (base_url or os.environ.get(
            "LEMONADE_BASE_URL", "http://localhost:8000/api/v1")).rstrip("/")
        self.model = model or os.environ.get("LEMONADE_MODEL", "local-model")
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.transport = transport  # callable(payload_dict) -> response_dict

    def _post_chat(self, payload):
        if self.transport is not None:
            return self.transport(payload)
        url = self.base_url + "/chat/completions"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def chat(self, system, user):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "max_tokens": self.max_tokens,
            "temperature": 0.4,
        }
        start = time.perf_counter()
        raw = self._post_chat(payload)
        latency_ms = (time.perf_counter() - start) * 1000.0
        content = raw["choices"][0]["message"]["content"]
        usage = raw.get("usage") or {}
        prompt_tokens = usage.get("prompt_tokens")
        completion_tokens = usage.get("completion_tokens")
        if prompt_tokens is None:
            prompt_tokens = _estimate_tokens(system + user)
        if completion_tokens is None:
            completion_tokens = _estimate_tokens(content)
        return ChatResult(content=content,
                          prompt_tokens=int(prompt_tokens),
                          completion_tokens=int(completion_tokens),
                          latency_ms=latency_ms)

    def health_check(self):
        """True if the configured endpoint answers like an OpenAI API."""
        if self.transport is not None:
            return True
        url = self.base_url + "/models"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status == 200
        except Exception:
            return False
