"""AURA run pipeline.

task -> orchestrator plan -> per step (researcher notes -> builder draft)
     -> verifier check -> critic score -> at most ONE revision loop
     -> final assembly.

Every model call emits trace events through the on_event callback so the
console UI (or a test) can watch the run live and inspect it afterwards.
"""

import time
import uuid

from agents import Agents

MAX_STEPS = 5
CRITIC_PASS_SCORE = 7  # drafts scoring below this get one revision pass


class Trace:
    def __init__(self, run_id, task):
        self.run_id = run_id
        self.task = task
        self.events = []
        self.started_at = time.time()
        self._seq = 0

    def emit(self, on_event, event_type, agent=None, step=None, **fields):
        self._seq += 1
        event = {"seq": self._seq, "type": event_type, "agent": agent,
                 "step": step, "t": round(time.time() - self.started_at, 3)}
        event.update(fields)
        self.events.append(event)
        if on_event:
            on_event(event)
        return event

    def call(self, on_event, agent, step, fn):
        """Run one agent call, emitting start/end trace events."""
        self.emit(on_event, "call_start", agent=agent, step=step)
        result, chat = fn()
        self.emit(on_event, "call_end", agent=agent, step=step,
                  latency_ms=round(chat.latency_ms, 1),
                  prompt_tokens=chat.prompt_tokens,
                  completion_tokens=chat.completion_tokens,
                  content=chat.content)
        return result

    def totals(self):
        ends = [e for e in self.events if e["type"] == "call_end"]
        return {
            "calls": len(ends),
            "latency_ms": round(sum(e["latency_ms"] for e in ends), 1),
            "prompt_tokens": sum(e["prompt_tokens"] for e in ends),
            "completion_tokens": sum(e["completion_tokens"] for e in ends),
        }


def run_task(client, task, material="", on_event=None):
    """Run the full five-agent pipeline. Returns a run record dict."""
    agents = Agents(client)
    run_id = uuid.uuid4().hex[:12]
    trace = Trace(run_id, task)
    trace.emit(on_event, "run_start", task=task)

    steps = trace.call(on_event, "orchestrator", None,
                       lambda: agents.orchestrator(task, material))
    if len(steps) > MAX_STEPS:
        steps = steps[:MAX_STEPS]
        trace.emit(on_event, "info",
                   message="Plan truncated to %d steps (guardrail)." % MAX_STEPS)
    trace.emit(on_event, "plan", steps=steps)

    sections = []
    for idx, step in enumerate(steps, start=1):
        notes = trace.call(on_event, "researcher", idx,
                           lambda s=step: agents.researcher(task, s, material))
        draft = trace.call(on_event, "builder", idx,
                           lambda s=step, n=notes: agents.builder(task, s, n))
        verdict = trace.call(on_event, "verifier", idx,
                             lambda s=step, d=draft: agents.verifier(task, s, d))
        score = trace.call(on_event, "critic", idx,
                           lambda d=draft: agents.critic(task, d))

        needs_revision = (not verdict["passed"]) or score["score"] < CRITIC_PASS_SCORE
        revised = False
        if needs_revision:
            feedback_parts = []
            if verdict["issues"]:
                feedback_parts.append("Verifier issues: " + "; ".join(verdict["issues"]))
            if score["feedback"]:
                feedback_parts.append("Critic feedback (%d/10): %s"
                                      % (score["score"], score["feedback"]))
            feedback = "\n".join(feedback_parts)
            trace.emit(on_event, "revision_start", step=idx, feedback=feedback)
            draft = trace.call(
                on_event, "builder", idx,
                lambda s=step, n=notes, f=feedback: agents.builder(
                    task, s, n, revision_feedback=f))
            verdict = trace.call(on_event, "verifier", idx,
                                 lambda s=step, d=draft: agents.verifier(task, s, d))
            score = trace.call(on_event, "critic", idx,
                               lambda d=draft: agents.critic(task, d))
            revised = True
            trace.emit(on_event, "revision_end", step=idx,
                       passed=verdict["passed"], score=score["score"])

        sections.append({"step": step, "notes": notes, "draft": draft,
                         "verdict": verdict, "score": score, "revised": revised})

    deliverable = "\n\n".join(
        "## %s\n\n%s" % (s["step"], s["draft"]) for s in sections)
    totals = trace.totals()
    trace.emit(on_event, "run_end", totals=totals)

    return {"run_id": run_id, "task": task, "steps": steps,
            "sections": sections, "deliverable": deliverable,
            "events": trace.events, "totals": totals}
