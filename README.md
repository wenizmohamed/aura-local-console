# AURA Local Console

A local-first multi-agent console that runs a five-agent workflow entirely on your own machine, served by AMD's [Lemonade](https://lemonade-server.ai) runtime. No cloud calls, no API keys, no data leaving the PC.

Built by Mohamed SidAhmed (BERWAQA Gaming Development Services - L.L.C., Dubai) for the AMD Lemonade Developer Challenge.

## What it is

AURA Local Console takes the agent pattern behind AURA Agentic Web (orchestrator, researcher, builder, verifier, critic) and runs it against a model served locally by Lemonade through its OpenAI-compatible API:

1. **Orchestrator** breaks a user task into a short plan and assigns steps.
2. **Researcher** gathers and condenses the working material for each step (from user-provided text/files; no web access needed).
3. **Builder** drafts the deliverable (document, code sketch, checklist, message) step by step.
4. **Verifier** checks the draft against the original task and the plan, flagging gaps and contradictions.
5. **Critic** scores clarity and usefulness, and sends the draft back for one revision pass if it falls short.

The console shows the full run live: which agent is speaking, what it produced, how long each call took, and token counts, so the whole pipeline is inspectable. A run finishes with the final deliverable plus a complete local trace you can save as Markdown.

## Why local-first

Agent workflows usually assume a cloud model. This project shows the same structured, multi-role pattern working end to end on a consumer PC through Lemonade, with privacy (nothing leaves the machine), zero per-call cost, and full offline operation after the model is downloaded.

## How it runs on Lemonade

- Install Lemonade (Windows, Linux, macOS, or Docker) and pull a chat model, for example a Llama or Qwen instruct model sized to your machine.
- Lemonade serves an OpenAI-compatible API locally. Point the console at it with one environment variable:

```bash
LEMONADE_BASE_URL=http://localhost:8000/api/v1   # default; confirm against your installed Lemonade version
LEMONADE_MODEL=<model-name-as-listed-by-lemonade>
```

- Start the console, open the local web UI, type a task, and watch the five agents run.

Any OpenAI-compatible client works with Lemonade; this project only relies on the chat completions endpoint, so the same console runs on any hardware Lemonade supports (CPU, GPU, or NPU backends are Lemonade's job, not the app's).

## Run it

Requires Python 3.10+; standard library only, nothing to install.

Against a real Lemonade server:

```bash
LEMONADE_BASE_URL=http://localhost:8000/api/v1 LEMONADE_MODEL=<your-model> python3 server.py
# open http://127.0.0.1:8765
```

Demo mode, no Lemonade and no model needed. This starts a bundled stub
model endpoint with canned, rule-based responses and points the console
at it, so the full five-agent flow (including the revision loop) runs
anywhere. The UI shows a clear DEMO MODE banner; the stub is not a real
model and its output is illustrative only:

```bash
python3 server.py --demo
# open http://127.0.0.1:8765
```

Every run is saved under `runs/` as JSON plus a Markdown trace, and the
trace is downloadable from the UI after a run finishes.

## Tests

```bash
python3 -m unittest discover -s tests
```

12 tests cover the agent loop (pipeline order, revision loop on verifier
failure and on low critic score, the one-revision cap, the plan-size
guardrail, trace timing/token accounting) and the Markdown trace export.
All 12 pass.

## Layout

- `agents.py` — the five agent prompts and per-agent call wrappers
- `runner.py` — the pipeline and the trace event stream
- `client.py` — the small OpenAI-compatible chat client
- `server.py` — HTTP server: UI, `/health`, `/run` (SSE), `/runs/<id>`
- `trace.py` — Markdown trace rendering and run persistence
- `stub_server.py` — the demo-mode stub model endpoint
- `ui/index.html` — the framework-free console page

## Status

Built and verified locally in both modes (real-endpoint mode against an
OpenAI-compatible endpoint, and demo mode). See `PLAN.md` for the demo
script and `SUBMISSION_CHECKLIST.md` for the challenge requirements and
their status. Not yet submitted: the recorded demo, the Discord join,
and the member-site form remain, per the checklist.

## License

MIT License. Copyright (c) 2026 Mohamed SidAhmed.

This project is submitted to the AMD Lemonade Developer Challenge under an open-source license, as the challenge requires: all submissions must allow project access under an open source license.
