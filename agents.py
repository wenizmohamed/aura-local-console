"""The five AURA agents.

Each agent is one chat completion call with a strict output shape.
Every system prompt opens with a role tag line ("ROLE: <name>") so logs,
traces and stub servers can identify the caller unambiguously.
"""

import json
import re

ORCHESTRATOR_SYSTEM = """ROLE: orchestrator
You are the AURA Orchestrator agent. Break the user's task into a short,
ordered plan of at most 5 concrete steps. Reply with ONLY a JSON object:
{"steps": ["step 1", "step 2", ...]}. No other text."""

RESEARCHER_SYSTEM = """ROLE: researcher
You are the AURA Researcher agent. For the given plan step, condense the
working material into short, factual notes the Builder can use: key facts,
constraints, and anything that must not be missed. Plain text, no preamble."""

BUILDER_SYSTEM = """ROLE: builder
You are the AURA Builder agent. Draft the deliverable section for the given
plan step, using the research notes. Write the actual content, not a
description of it. Plain text or light Markdown."""

VERIFIER_SYSTEM = """ROLE: verifier
You are the AURA Verifier agent. Check the draft against the original task
and the plan step it serves. Flag gaps, contradictions, and missing pieces.
Reply with ONLY a JSON object:
{"passed": true or false, "issues": ["issue", ...]}. No other text."""

CRITIC_SYSTEM = """ROLE: critic
You are the AURA Critic agent. Score the draft for clarity and usefulness
to the person who asked for the task. Reply with ONLY a JSON object:
{"score": <integer 0-10>, "feedback": "one or two sentences"}. No other text."""


def _extract_json(text):
    """Best-effort JSON object extraction from a model reply."""
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return None
    return None


class Agents:
    """Wraps a ChatClient; each method performs exactly one model call
    and returns (parsed_result, ChatResult)."""

    def __init__(self, client):
        self.client = client

    def orchestrator(self, task, material=""):
        user = "Task: %s" % task
        if material:
            user += "\n\nWorking material provided by the user:\n%s" % material
        res = self.client.chat(ORCHESTRATOR_SYSTEM, user)
        data = _extract_json(res.content)
        steps = []
        if data and isinstance(data.get("steps"), list):
            steps = [str(s).strip() for s in data["steps"] if str(s).strip()]
        if not steps:
            # Fallback: treat non-empty lines as steps.
            steps = [ln.strip("-* 0123456789.").strip()
                     for ln in res.content.splitlines() if ln.strip()]
        return steps, res

    def researcher(self, task, step, material=""):
        user = "Original task: %s\n\nPlan step: %s" % (task, step)
        if material:
            user += "\n\nWorking material:\n%s" % material
        res = self.client.chat(RESEARCHER_SYSTEM, user)
        return res.content.strip(), res

    def builder(self, task, step, notes, revision_feedback=None):
        user = "Original task: %s\n\nPlan step: %s\n\nResearch notes:\n%s" % (
            task, step, notes)
        if revision_feedback:
            user += ("\n\nThis is a REVISION. A verifier/critic review asked "
                     "for these fixes; apply them and return the improved "
                     "draft in full:\n%s" % revision_feedback)
        res = self.client.chat(BUILDER_SYSTEM, user)
        return res.content.strip(), res

    def verifier(self, task, step, draft):
        user = ("Original task: %s\n\nPlan step: %s\n\nDraft to verify:\n%s"
                % (task, step, draft))
        res = self.client.chat(VERIFIER_SYSTEM, user)
        data = _extract_json(res.content)
        if data and "passed" in data:
            issues = [str(i) for i in data.get("issues", [])]
            return {"passed": bool(data["passed"]), "issues": issues}, res
        passed = "pass" in res.content.lower() and "fail" not in res.content.lower()
        return {"passed": passed, "issues": [] if passed else [res.content.strip()]}, res

    def critic(self, task, draft):
        user = "Original task: %s\n\nDraft to score:\n%s" % (task, draft)
        res = self.client.chat(CRITIC_SYSTEM, user)
        data = _extract_json(res.content)
        if data and "score" in data:
            try:
                score = int(data["score"])
            except (TypeError, ValueError):
                score = 0
            return {"score": score, "feedback": str(data.get("feedback", ""))}, res
        match = re.search(r"\b(10|[0-9])\b", res.content)
        score = int(match.group(1)) if match else 0
        return {"score": score, "feedback": res.content.strip()}, res
