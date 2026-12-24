"""Per-run usage: the environment that turns logging on, and the "usage" block for result.json."""
import json
import os
import time

HOME = "/root/gl_os_driver"
FAILED_TRIES = 3  # failed tries in a row that end a run (usage_hook/failed_tries.py)
FAILED_STATUS = f"failed: {FAILED_TRIES} failed tries in a row"


def log_path(agent, task, t):
    return os.path.join(HOME, "usage", f"{agent}_{task}_{t}.jsonl")


def run_env(agent, task, t):
    p = log_path(agent, task, t)
    if os.path.exists(p):  # an earlier try of the same run: keep it, apart
        os.replace(p, f"{p}.old-{int(time.time())}")
    old = os.environ.get("PYTHONPATH")
    return {**os.environ, "SA_USAGE_LOG": p, "SA_FAILED_TRIES": str(FAILED_TRIES),
            "PYTHONPATH": os.path.join(HOME, "usage_hook") + (os.pathsep + old if old else "")}


def summary(path):
    keys = ("prompt_tokens", "completion_tokens", "cached_tokens", "reasoning_tokens")

    def blank():
        return {"calls": 0, "failed_calls": 0, **{k: 0 for k in keys}, "cost": 0.0, "calls_without_cost": 0}
    tot, by = blank(), {}
    for line in open(path):
        r = json.loads(line)
        for b in (tot, by.setdefault(f"{r['role']}:{r.get('model')}", blank())):
            b["calls"] += 1
            if not r["ok"]:
                b["failed_calls"] += 1
                continue
            for k in keys:
                b[k] += r.get(k) or 0
            if r.get("cost") is None:
                b["calls_without_cost"] += 1
            else:
                b["cost"] = round(b["cost"] + float(r["cost"]), 8)
    return {**tot, "by_model": by}


def apply_rule(result):
    """Record the rule in result.json; a run it ended is marked failed with score 0."""
    d = json.load(open(result, encoding="utf-8"))
    d["failed_tries_rule"] = FAILED_TRIES
    marker = os.path.join(os.path.dirname(result), "failed_tries.json")
    if os.path.exists(marker) and d.get("agent_status") != FAILED_STATUS:
        d.update({"graded_score": d.get("score"), "score": 0.0, "status_before_rule": d.get("agent_status"),
                  "agent_status": FAILED_STATUS, "ended_by": "failed_tries", **json.load(open(marker))})
    tmp = result + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)
    os.replace(tmp, result)


def add_to_result(agent, task, t, result):
    """Add the usage block to result.json; never raises."""
    try:
        p = log_path(agent, task, t)
        if not os.path.exists(p):
            return None
        d = json.load(open(result, encoding="utf-8"))
        d["usage"] = summary(p)
        tmp = result + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)
        os.replace(tmp, result)
        return d["usage"]
    except Exception as exc:
        print(f"usage block not added: {type(exc).__name__}: {exc}", flush=True)
        return None
