"""End a run after N failed tries in a row (the user's rule, 24 Dec 2026). Active only when SA_MAX_FAILED_TRIES is set.

A failed try is a step where the agent got no usable action after its own retries: OS-Symphony then substitutes a
1.333 s wait. A usable action resets the count. A step in which no model call succeeded at all (dead key, model down)
neither counts nor resets: other_agents/model_guard.py stops those runs, as before.
Agent process: counts, writes failed_tries.json, exits at the start of the step after the Nth failed try.
Parent process (run_task.py): sets the status and records score 0 without calling the grader.
"""
import functools
import importlib.abc
import importlib.util
import json
import os
import sys

LIMIT = int(os.environ["SA_MAX_FAILED_TRIES"])
FILE = "failed_tries.json"
STATUS = f"stopped early: {LIMIT} failed tries in a row"
ok_calls = [0]  # model calls that returned; sitecustomize's call log adds to it


def is_failed(info, code):
    if not (code or "").strip():
        return True
    plan = str((info or {}).get("plan_code") or "").strip()
    return code.replace(" ", "") == "importtime;time.sleep(1.333);" and not plan.startswith("agent.wait(")


def patch_adapter(mod):
    init, predict = mod.Adapter.__init__, mod.Adapter.predict

    @functools.wraps(init)
    def new_init(self, models, screen, results_dir, *a, **k):
        self._ft = {"limit": LIMIT, "failed_tries": 0, "in_a_row": 0, "longest": 0, "no_call_steps": 0, "stopped": False}
        self._ft_path = os.path.join(results_dir, FILE)
        init(self, models, screen, results_dir, *a, **k)

    @functools.wraps(predict)
    def new_predict(self, *a, **k):
        s = self._ft
        if s["stopped"]:
            print(STATUS, flush=True)
            raise SystemExit(5)
        before = ok_calls[0]
        info, code = predict(self, *a, **k)
        if not is_failed(info, code):
            s["in_a_row"] = 0
        elif ok_calls[0] == before:
            s["no_call_steps"] += 1
        else:
            s["failed_tries"] += 1
            s["in_a_row"] += 1
            s["longest"] = max(s["longest"], s["in_a_row"])
            s["stopped"] = s["in_a_row"] >= LIMIT
            print(f"Failed try {s['in_a_row']} in a row (limit {LIMIT})", flush=True)
        with open(self._ft_path, "w") as f:
            json.dump(s, f)
        return info, code

    mod.Adapter.__init__, mod.Adapter.predict = new_init, new_predict


def patch_run_common(mod):
    run = mod.run_agent_child

    @functools.wraps(run)
    def new_run(args, display, cdp_url, task, start_urls, results_dir):
        path = os.path.join(results_dir, FILE)
        if os.path.exists(path):
            os.remove(path)
        status = run(args, display, cdp_url, task, start_urls, results_dir)
        try:
            stopped = json.load(open(path))["stopped"]
        except (OSError, ValueError, KeyError):
            stopped = False
        # An answer given on a later step can't exist: the process exits before that step.
        if not stopped:
            return status
        summary = os.path.join(results_dir, "agent_summary.json")
        try:
            d = json.load(open(summary))
        except (OSError, ValueError):
            d = {}
        d["ended_by"] = "failed_tries"
        json.dump(d, open(summary, "w"), indent=2)
        sys.modules["__main__"].grade = lambda *a, **k: 0.0  # run_task.py's grade(): the task is failed
        return STATUS

    mod.run_agent_child = new_run


PATCHES = {"other_agents.adapters.os_symphony": patch_adapter, "other_agents.run_common": patch_run_common}


class Finder(importlib.abc.MetaPathFinder):
    busy = False

    def find_spec(self, name, path=None, target=None):
        if self.busy or name not in PATCHES:
            return None
        self.busy = True
        try:
            spec = importlib.util.find_spec(name)
        finally:
            self.busy = False
        if spec is None or spec.loader is None:
            return None
        orig = spec.loader.exec_module

        def exec_module(mod):
            orig(mod)
            PATCHES[name](mod)
        spec.loader.exec_module = exec_module
        return spec


sys.meta_path.insert(0, Finder())
