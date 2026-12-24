#!/usr/bin/env python3
"""Write the shopping benchmark report from the result.json files (works on partial results too)."""
import json
import os
import statistics
import sys
import time

R = os.path.expanduser("~/webarena/results/other_agents")
STATE = "/root/sh_os_driver/state"
READERS = [int(x) for line in open(f"{R}/shopping_readers.txt") if not line.startswith("#") for x in line.split()]
WRITERS = [int(x) for line in open(f"{R}/shopping_writers.txt") if not line.startswith("#") for x in line.split()]
FUZZY = [int(x) for line in open(f"{R}/shopping_fuzzy.txt") if not line.startswith("#") for x in line.split()]
COMBOS = [("agent_s3", "noskills"), ("os_symphony", "noskills"), ("vlaa_gui", "noskills"),
          ("agent_s3", "skills"), ("os_symphony", "skills"), ("vlaa_gui", "skills")]


def load(agent, setting, p, kind, ids):
    out = {}
    for t in ids:
        f = f"{R}/{agent}/{t}_sh_{setting}_{p}_{kind}/result.json"
        if os.path.isfile(f):
            out[t] = json.load(open(f))
    return out


def fmt(res, n):
    s = sum((d.get("score") or 0) for d in res.values())
    note = "" if len(res) == n else f" ({len(res)}/{n} run)"
    return f"{s:g}/{n} = {100 * s / n:.1f}%{note}"


lines = [f"# shopping benchmark report ({time.strftime('%F %T', time.gmtime())} UTC)", "",
         "Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.",
         ""]
lines += ["| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | 3 failed tries | Stopped early | Gave up | Median s/task |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
fuzzy_rows = []
for agent, setting in COMBOS:
    tot = {"r": [], "w": [], "all": []}
    for p in ("a", "b"):
        r = load(agent, setting, p, "r", READERS)
        w = load(agent, setting, p, "w", WRITERS)
        allr = list(r.values()) + list(w.values())
        if not allr:
            lines.append(f"| {agent} | {setting} | {p} | not run | | | | | | | |")
            continue
        to = sum("timeout" in (d.get("agent_status") or "") for d in allr)
        ft = sum("failed tries in a row" in (d.get("agent_status") or "") for d in allr)
        se = sum("stopped early" in (d.get("agent_status") or "") for d in allr) - ft
        gu = sum(1 for f in os.listdir(STATE) if f.startswith(f"gaveup_{agent}_") and f"_sh_{setting}_{p}_" in f) \
            if os.path.isdir(STATE) else 0
        secs = [d["agent_seconds"] for d in allr if isinstance(d.get("agent_seconds"), (int, float))]
        med = f"{statistics.median(secs):.0f}" if secs else "-"
        all_res = {**{("r", k): v for k, v in r.items()}, **{("w", k): v for k, v in w.items()}}
        lines.append(f"| {agent} | {setting} | {p} | {fmt(r, 130)} | {fmt(w, 57)} | {fmt(all_res, 187)} | {to} | {ft} | {se} | {gu} | {med} |")
        tot["r"].append(sum((d.get("score") or 0) for d in r.values()))
        tot["w"].append(sum((d.get("score") or 0) for d in w.values()))
        tot["all"].append(tot["r"][-1] + tot["w"][-1])
        fz = {t: r[t] for t in FUZZY if t in r}
        fz.update({t: w[t] for t in FUZZY if t in w})
        fuzzy_rows.append(f"| {agent} | {setting} | {p} | {sum((d.get('score') or 0) for d in fz.values()):g}/{len(FUZZY)}"
                          f"{'' if len(fz) == len(FUZZY) else f' ({len(fz)} run)'} |")
    if len(tot["all"]) == 2:
        a = {k: sum(v) / 2 for k, v in tot.items()}
        lines.append(f"| {agent} | {setting} | **avg** | {a['r']:.1f}/130 = {100 * a['r'] / 130:.1f}% | "
                     f"{a['w']:.1f}/57 = {100 * a['w'] / 57:.1f}% | {a['all']:.1f}/187 = {100 * a['all'] / 187:.1f}% | | | | | |")
lines += ["", f"## The {len(FUZZY)} LLM-graded tasks (fuzzy_match)", "", "| Agent | Skills | Pass | Score |", "|---|---|---|---|"]
lines += fuzzy_rows
text = "\n".join(lines) + "\n"
out = sys.argv[1] if len(sys.argv) > 1 else f"{R}/REPORT.md"
open(out, "w").write(text)
print(text)
