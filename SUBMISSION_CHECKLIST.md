# Submission Checklist — AMD Lemonade Developer Challenge

Source: official challenge page, fetched live 2026-12-25:
https://www.amd.com/en/developer/resources/technical-articles/2026/join-the-lemonade-developer-challenge.html
(Page "Updated: 2026-03-25". Cross-checked against ~/workspace/research_notes/hardware-funding-sweep4-20261225/report.md, Category 1.)

## The prize and the clock (page's own wording)

- Prize: "if we love it, you may be eligible to receive an AMD HP Ryzen™ AI Max+ 395 (Strix Halo) laptop."
- Deadline / supplies, verbatim: "**Challenge starts February 15, 2026, and continues until supplies are exhausted. Hurry, supply is limited!**"
- There is NO fixed closing date. Whether any laptops remain in December 2026 is UNVERIFIED. Award is at AMD's discretion ("if we love it"), judged, not a draw.

## Requirements, one by one

| # | Requirement (from the official page) | Status |
|---|---|---|
| 1 | Project built or being built with Lemonade: "Submit a cool project you've built or you're building with Lemonade" | BUILT — AURA Local Console is working code built around Lemonade's OpenAI-compatible API (single `LEMONADE_BASE_URL` config). Five agents, one revision loop, live trace UI, Markdown trace export. Verified end to end in demo mode and in normal mode against an OpenAI-compatible endpoint; a run against a real Lemonade install is still to be done on Mohamed's machine |
| 2 | Open-source license: "This is an open-source initiative, all submissions must allow project access under an open source license." | DONE — MIT LICENSE file is in the project root |
| 3 | "Build on any hardware you like, the focus is on impact on the local AI ecosystem." | COVERED — project builds and demos on his current machine; no specific hardware needed |
| 4 | Submission type: one of the page's example shapes, or your own: blog/YouTube showcase; integrate Lemonade into an app/workflow and demo it; deep-dive performance eval | COVERED BY DESIGN — this entry is the "integrate Lemonade into an app/workflow and demo it" shape (five-agent console) |
| 5 | Judging criteria: "Community impact (docs, clarity, usefulness)", "Technical depth & quality", "Creativity" | ADDRESSED IN PLAN — README-first docs, full trace transparency for technical depth, five-agent local pattern for creativity; final judging is AMD's call |
| 6 | Entry step 1: "Ensure you are a member of the AMD AI Developer Program" | DONE — he is a member (and holds the ROCm Certified Associate); this is the only eligibility gate the page states. No country, age, residency, or nationality restriction is stated on the page |
| 7 | Entry step 2: "Join the Lemonade Discord channel and follow along on #AMDDevChallenge for updates, support and more." | NOT DONE — deliberately not joined during preparation (preparation-only scope). To do at build/submit time |
| 8 | Entry step 3: "Fill out the submission form found on the AMD AI Developer Program member site and share details about your project." | NOT DONE — form is behind member sign-in at account.amd.com; its exact fields are NOT published on the public page, so they cannot be listed here. Nothing submitted |
| 9 | Bonus: "Bonus points for recorded demos or links to work." | PLANNED — 2-3 minute recorded demo scripted in PLAN.md; public repo link to be added |

## What the submission will need ready (prepared in this folder)

- [x] Project concept fitted to his real work (AURA five-agent pattern) — README.md
- [x] Build plan with steps, run layout, demo script — PLAN.md
- [x] Working code (Day 1-3 of PLAN.md) — built 2026-12-25: `agents.py`, `runner.py`, `client.py`, `server.py`, `trace.py`, `ui/index.html`, plus `stub_server.py` demo mode; 12 automated tests, all passing (`python3 -m unittest discover -s tests`); smoke-tested over HTTP in both modes, sample traces in `runs/`
- [x] LICENSE file (MIT) in the project root
- [ ] Public GitHub repo link
- [ ] Recorded demo video link
- [ ] Discord join (#AMDDevChallenge) — his account, his action at submit time
- [ ] Submission form on the AMD member site — his signed-in session, at submit time

## Honest gaps

- December 2026 laptop availability: UNVERIFIED. The page has said "until supplies are exhausted" since February 2026 with a March 2026 last update.
- Exact submission form fields: not public; only discoverable inside the member site after sign-in.
- UAE eligibility: not explicitly confirmed on the page; equally, nothing on the page excludes a UAE resident, and no nationality restriction is stated (unlike AMD's separate monthly sweepstakes, which is a random draw and excluded under his rules — this challenge is judged, not a draw).
