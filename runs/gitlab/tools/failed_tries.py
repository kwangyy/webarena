"""End an os_symphony run after $SA_FAILED_TRIES steps in a row without a usable action (user's rule, 2026-12-24).

A failed try is a step whose action the Worker replaced with its own 1.333 s wait, after its own retries, or that
came back without any action. A step with a usable action resets the count. At the limit a marker file is written in
the run's results directory (the agent process's cwd); the run ends at the start of the next step, before any model
call, so the last failed step is still in trajectory.jsonl. The driver turns the marker into score 0.
"""
import functools
import importlib.abc
import json
import os
import re
import sys

MARKER = "failed_tries.json"
EXIT_CODE = 5
WORKER = "mm_agents.os_symphony.agents.worker"
_FALLBACK = re.compile(r"^\s*import time;\s*time\.sleep\(1\.333\);?\s*$")


def failed(info, actions):
    code = (actions[0] if actions else "") or ""
    if not code.strip():
        return True
    # the agent asking for exactly this wait itself would be a usable action
    return bool(_FALLBACK.match(code)) and "1.333" not in str((info or {}).get("plan_code") or "")


def wrap(func, limit, marker):
    state = {"row": 0, "step": 0}

    @functools.wraps(func)
    def generate_next_action(*args, **kwargs):
        if state["row"] >= limit:
            print(f"Stopped: {limit} failed tries in a row", flush=True)
            raise SystemExit(EXIT_CODE)
        out = func(*args, **kwargs)
        state["step"] += 1
        info, actions = out
        state["row"] = state["row"] + 1 if failed(info, actions) else 0
        if state["row"]:
            print(f"Failed try {state['row']} in a row (step {state['step']})", flush=True)
        if state["row"] >= limit:
            with open(marker, "w") as f:
                json.dump({"failed_tries_in_a_row": state["row"], "at_step": state["step"]}, f)
        return out
    return generate_next_action


def install(limit, marker):
    if os.path.exists(marker):
        os.remove(marker)  # from an earlier try of the same run

    class Finder(importlib.abc.MetaPathFinder):
        def find_spec(self, name, search, target=None):
            if name != WORKER:
                return None
            for f in sys.meta_path:
                spec = None if f is self or not hasattr(f, "find_spec") else f.find_spec(name, search, target)
                if spec is None:
                    continue
                run = spec.loader.exec_module

                def exec_module(mod, run=run):
                    run(mod)
                    mod.Worker.generate_next_action = wrap(mod.Worker.generate_next_action, limit, marker)
                    print(f"Rule on: {limit} failed tries in a row end the run", flush=True)
                spec.loader.exec_module = exec_module
                return spec
            return None
    sys.meta_path.insert(0, Finder())
