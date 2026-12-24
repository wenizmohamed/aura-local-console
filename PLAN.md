# AURA Local Console — Build Plan

Scope target: buildable in days, not weeks. One developer, one machine, no cloud services.

## Concept in one line

Mohamed's five-agent AURA pattern (orchestrator, researcher, builder, verifier, critic) running as an offline console against a Lemonade-served local model, with a live, inspectable trace of every agent call.

## What runs where

| Piece | Runs on | Notes |
|---|---|---|
| Lemonade server | The same PC (any OS) | Serves the model via its OpenAI-compatible API. Handles CPU/GPU/NPU backend selection itself. Installed and model pulled once; works offline after that. |
| Console backend | Same PC, small Python (FastAPI or stdlib-only) or Node service | Holds the five agent prompts, the run state machine, and the trace log. Talks only to `LEMONADE_BASE_URL`. No other network calls. |
| Console UI | Browser on the same PC | Single-page UI: task input, live agent feed, per-call timing/tokens, final deliverable pane, "save trace as Markdown" button. Server-sent events or simple polling for the live feed. |
| Data | Local files only | Runs saved as JSON + Markdown under `./runs/`. No database. |

## Architecture (deliberately small)

- `agents.py` — five system prompts + one function per agent; each agent is a single chat completion call with a strict output shape (plan steps, notes, draft, verdict, score).
- `runner.py` — the pipeline: task → orchestrator plan → per step (researcher notes → builder draft) → verifier check → critic score → at most one revision loop → final assembly. Emits trace events as it goes.
- `server.py` — two endpoints: `POST /run` (starts a run, streams events), `GET /runs/:id` (saved trace). Config from env: `LEMONADE_BASE_URL`, `LEMONADE_MODEL`.
- `ui/` — one HTML page + vanilla JS. No build step, no framework.
- Guardrails: max steps (default 5), max tokens per call, hard timeout per call, and a visible "all inference is local" indicator driven by an actual health check against the Lemonade endpoint at startup.

## Build steps

1. **Day 1 — plumbing.** Install Lemonade, pull a mid-size instruct model, confirm the chat completions endpoint answers with a plain script. Write `runner.py` with the orchestrator + builder only, end to end, printing the trace to terminal.
2. **Day 2 — the full five.** Add researcher, verifier, critic prompts and the single revision loop. Tune prompts on 3 sample tasks (one writing, one planning, one code-adjacent) until the verifier's flags are genuinely useful.
3. **Day 3 — console UI.** Server + single-page UI with the live agent feed, timings, token counts, and Markdown trace export.
4. **Day 4 — harden and document.** Offline test (network disabled) to prove zero cloud calls, README run instructions with screenshots, short recorded demo (see below), MIT LICENSE file, public GitHub repo.
5. **Submit.** Join the Lemonade Discord #AMDDevChallenge, fill the member-site submission form, link the repo and the recorded demo.

## Demo script outline (recorded demo, target 2-3 minutes)

1. (0:00) One line: what AURA Local Console is; show the Lemonade desktop app running and the model loaded locally.
2. (0:20) Show the machine is offline (network off / airplane mode on).
3. (0:35) Enter a real task, e.g. "Draft a one-page project plan for a client who wants a voice receptionist for their studio, with milestones and risks."
4. (0:45) Walk the live feed as each agent works: orchestrator plan, researcher notes, builder draft, verifier flags a missing milestone, critic requests the fix, revision lands.
5. (2:00) Show the final deliverable and the saved Markdown trace; show per-call timings and token counts from the trace.
6. (2:30) Close on the point: five-agent workflow, zero cloud calls, runs on a regular PC through Lemonade; repo link on screen.

## Risks and mitigations

- **Supplies may already be exhausted** (challenge runs "until supplies are exhausted"; December 2026 availability unverified). Mitigation: the project is worth having regardless; it doubles as a portfolio piece and a local demo of the AURA pattern.
- **Small local model quality.** Mitigation: tasks in the demo are drafting/planning shaped, prompts are strict, and the verifier/critic loop is the visible value, not raw model brilliance.
- **Form fields unknown until login.** The submission form sits on the AMD AI Developer Program member site behind member sign-in; its exact fields are not public. Mitigation: checklist keeps every public requirement covered so the form is a copy-paste exercise once opened.
