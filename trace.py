"""Render a completed run record as a Markdown trace document."""

import json
import time


def render_markdown(record):
    lines = []
    lines.append("# AURA Local Console — Run Trace")
    lines.append("")
    lines.append("- Run ID: `%s`" % record["run_id"])
    lines.append("- Task: %s" % record["task"])
    lines.append("- Exported: %s" % time.strftime("%Y-%m-%d %H:%M:%S"))
    t = record["totals"]
    lines.append("- Model calls: %d" % t["calls"])
    lines.append("- Total latency: %.1f ms" % t["latency_ms"])
    lines.append("- Tokens: %d prompt + %d completion = %d total"
                 % (t["prompt_tokens"], t["completion_tokens"],
                    t["prompt_tokens"] + t["completion_tokens"]))
    lines.append("")
    lines.append("## Plan")
    lines.append("")
    for i, step in enumerate(record["steps"], start=1):
        lines.append("%d. %s" % (i, step))
    lines.append("")
    lines.append("## Call trace")
    lines.append("")
    lines.append("| # | Agent | Step | Latency (ms) | Prompt tokens | Completion tokens |")
    lines.append("|---|-------|------|--------------|---------------|-------------------|")
    for e in record["events"]:
        if e["type"] == "call_end":
            lines.append("| %d | %s | %s | %.1f | %d | %d |" % (
                e["seq"], e["agent"],
                e["step"] if e["step"] is not None else "-",
                e["latency_ms"], e["prompt_tokens"], e["completion_tokens"]))
    lines.append("")
    lines.append("## Agent outputs")
    for s in record["sections"]:
        lines.append("")
        lines.append("### Step: %s" % s["step"])
        lines.append("")
        lines.append("**Researcher notes**")
        lines.append("")
        lines.append(s["notes"])
        lines.append("")
        lines.append("**Builder draft**%s" % (" (revised once)" if s["revised"] else ""))
        lines.append("")
        lines.append(s["draft"])
        lines.append("")
        lines.append("**Verifier**: %s%s" % (
            "passed" if s["verdict"]["passed"] else "flagged",
            (" — issues: " + "; ".join(s["verdict"]["issues"]))
            if s["verdict"]["issues"] else ""))
        lines.append("")
        lines.append("**Critic**: %d/10 — %s" % (s["score"]["score"], s["score"]["feedback"]))
    lines.append("")
    lines.append("## Final deliverable")
    lines.append("")
    lines.append(record["deliverable"])
    lines.append("")
    return "\n".join(lines)


def save_run(record, runs_dir):
    import os
    os.makedirs(runs_dir, exist_ok=True)
    json_path = os.path.join(runs_dir, record["run_id"] + ".json")
    md_path = os.path.join(runs_dir, record["run_id"] + ".md")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2)
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(render_markdown(record))
    return json_path, md_path
