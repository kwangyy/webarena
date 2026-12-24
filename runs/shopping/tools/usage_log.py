"""Used by driver.py: environment for a logged run, and the usage block for its result.json."""
import json
import os

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usage_hook")
MAX_FAILED_TRIES = "3"  # usage_hook/fail_rule.py
TOKENS = ("prompt_tokens", "completion_tokens", "cached_tokens", "reasoning_tokens")


def run_env(path: str) -> dict:
    """Environment for one run; starts its log file empty."""
    open(path, "w").close()
    old = os.environ.get("PYTHONPATH")
    return {**os.environ, "SA_USAGE_LOG": path, "SA_MAX_FAILED_TRIES": MAX_FAILED_TRIES, "PYTHONPATH": HOOK + (os.pathsep + old if old else "")}


def _blank() -> dict:
    return {"calls": 0, "failed_calls": 0, "empty_replies": 0, **{k: 0 for k in TOKENS}, "cost": 0.0, "calls_without_cost": 0}


def summarize(path: str) -> dict:
    total, by = _blank(), {}
    for line in open(path):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        for b in (total, by.setdefault(f"{r['side']}:{r['model']}", _blank())):
            b["calls"] += 1
            if not r["ok"]:
                b["failed_calls"] += 1
                continue
            b["empty_replies"] += bool(r.get("empty"))
            for k in TOKENS:
                b[k] += r.get(k) or 0
            if r.get("cost") is None:
                b["calls_without_cost"] += 1
            else:
                b["cost"] = round(b["cost"] + r["cost"], 8)
    return {**total, "by_model": by}


def add_to_result(result_path: str, log_path: str) -> None:
    """Add the usage block to a finished run's result.json. Never raises."""
    try:
        d = json.load(open(result_path))
        d["usage"] = summarize(log_path)
        d["failed_tries_limit"] = int(MAX_FAILED_TRIES)
        ft = os.path.join(os.path.dirname(result_path), "failed_tries.json")
        if os.path.exists(ft):
            d["failed_tries"] = {k: v for k, v in json.load(open(ft)).items() if k in ("failed_tries", "longest", "no_call_steps")}
        tmp = result_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)
        os.replace(tmp, result_path)
    except Exception as exc:
        print(f"usage not added to {result_path}: {exc}", flush=True)
