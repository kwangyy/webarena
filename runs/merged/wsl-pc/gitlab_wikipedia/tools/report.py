#!/usr/bin/env python3
"""Write the gitlab + wikipedia benchmark report from the result.json files (works on partial results too)."""
import json
import os
import statistics
import sys
import time

R = os.path.expanduser("~/webarena/results/other_agents")
STATE = "/home/femi/sa_driver_wiki/state"
READERS = []
WRITERS = [int(x) for line in open(f"{R}/wikipedia_gitlab_writers.txt") if not line.startswith("#") for x in line.split()]
FUZZY = []
NR, NW = len(READERS), len(WRITERS)
COMBOS = [("agent_s3", "noskills"), ("os_symphony", "noskills"), ("vlaa_gui", "noskills"),
          ("agent_s3", "skills"), ("os_symphony", "skills"), ("vlaa_gui", "skills")]


def load(agent, setting, p, kind, ids):
    out = {}
    for t in ids:
        f = f"{R}/{agent}/{t}_wk_{setting}_{p}_{kind}/result.json"
        if os.path.isfile(f):
            out[t] = json.load(open(f))
    return out


def fmt(res, n):
    s = sum((d.get("score") or 0) for d in res.values())
    note = "" if len(res) == n else f" ({len(res)}/{n} run)"
    return "-" if not n else f"{s:g}/{n} = {100 * s / n:.1f}%{note}"


lines = [f"# gitlab + wikipedia benchmark report ({time.strftime('%F %T', time.gmtime())} UTC)", "",
         f"Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of {NR} readers, {NW} writers, {NR + NW} total.",
         ""]
lines += ["| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |",
          "|---|---|---|---|---|---|---|---|---|---|"]
fuzzy_rows = []
for agent, setting in COMBOS:
    tot = {"r": [], "w": [], "all": []}
    for p in ("a", "b"):
        r = load(agent, setting, p, "r", READERS)
        w = load(agent, setting, p, "w", WRITERS)
        allr = list(r.values()) + list(w.values())
        if not allr:
            lines.append(f"| {agent} | {setting} | {p} | not run | | | | | | |")
            continue
        to = sum("timeout" in (d.get("agent_status") or "") for d in allr)
        se = sum("stopped early" in (d.get("agent_status") or "") for d in allr)
        gu = sum(1 for f in os.listdir(STATE) if f.startswith(f"gaveup_{agent}_") and f"_wk_{setting}_{p}_" in f) \
            if os.path.isdir(STATE) else 0
        secs = [d["agent_seconds"] for d in allr if isinstance(d.get("agent_seconds"), (int, float))]
        med = f"{statistics.median(secs):.0f}" if secs else "-"
        all_res = {**{("r", k): v for k, v in r.items()}, **{("w", k): v for k, v in w.items()}}
        lines.append(f"| {agent} | {setting} | {p} | {fmt(r, NR)} | {fmt(w, NW)} | {fmt(all_res, NR + NW)} | {to} | {se} | {gu} | {med} |")
        tot["r"].append(sum((d.get("score") or 0) for d in r.values()))
        tot["w"].append(sum((d.get("score") or 0) for d in w.values()))
        tot["all"].append(tot["r"][-1] + tot["w"][-1])
        fz = {t: r[t] for t in FUZZY if t in r}
        fz.update({t: w[t] for t in FUZZY if t in w})
        fuzzy_rows.append(f"| {agent} | {setting} | {p} | {sum((d.get('score') or 0) for d in fz.values()):g}/{len(FUZZY)}"
                          f"{'' if len(fz) == len(FUZZY) else f' ({len(fz)} run)'} |")
    if len(tot["all"]) == 2:
        a = {k: sum(v) / 2 for k, v in tot.items()}
        lines.append(f"| {agent} | {setting} | **avg** | {a['r']:.1f}/{NR} = {100 * a['r'] / max(NR, 1):.1f}% | "
                     f"{a['w']:.1f}/{NW} = {100 * a['w'] / NW:.1f}% | {a['all']:.1f}/{NR + NW} = {100 * a['all'] / (NR + NW):.1f}% | | | | |")
lines += ["", f"## The {len(FUZZY)} LLM-graded tasks (fuzzy_match)", "", "| Agent | Skills | Pass | Score |", "|---|---|---|---|"]
lines += fuzzy_rows
text = "\n".join(lines) + "\n"
out = sys.argv[1] if len(sys.argv) > 1 else f"{R}/REPORT.md"
open(out, "w").write(text)
print(text)
