"""End a VLAA-GUI run after FAILED_TRIES_LIMIT failed tries in a row. Does nothing without that variable.

A failed try is a step with no usable action after the agent's own retries: the worker's 1.333 s wait
(vlaa_gui/agents/worker.py), or no reply at all (LLMRetryExhaustedError, which used to crash the run at once and
now counts as one failed try). A step with a usable action resets the count. At the limit it writes
failed_tries.json in the run's folder and the run stops before its next step; the driver then records score 0.

If every model call since the count began raised an API error, the run is left to model_guard.py (dead key, model
down), so an outage is still reported as "stopped early: no model call succeeded".
"""
import importlib.abc
import importlib.util
import json
import os
import sys

TARGET = "other_agents.adapters.vlaa_gui"
WAIT = "import time; time.sleep(1.333)"
MARKER = "failed_tries.json"
EXIT_FAILED_TRIES = 5
CALLS = {"ok": 0}  # model calls that returned; sitecustomize.py adds to it


def patch(module, limit):
    from vlaa_gui.core.engine import LLMRetryExhaustedError

    cls = module.Adapter
    predict = cls.predict

    def counted(self, *args, **kwargs):
        st = self.__dict__.setdefault("_failed_tries", {"row": 0, "ok_before": 0, "step": 0, "end": False})
        if st["end"]:
            print(f"Ended: {limit} failed tries in a row", flush=True)
            sys.stdout.flush()
            raise SystemExit(EXIT_FAILED_TRIES)
        st["step"] += 1
        if st["row"] == 0:
            st["ok_before"] = CALLS["ok"]
        ex = self.agent.executor
        turn = ex.turn_count
        agents = [a for a in (getattr(ex, "generator_agent", None), getattr(ex, "reflection_agent", None)) if a]
        saved = [(a, list(a.messages), getattr(a, "system_prompt", None)) for a in agents]
        try:
            info, code = predict(self, *args, **kwargs)
        except LLMRetryExhaustedError as exc:
            if self.agent.executor is ex and ex.turn_count == turn:  # half a turn: drop its unanswered messages
                for a, messages, prompt in saved:
                    a.messages, a.system_prompt = messages, prompt
            self.aci.final_answer = None
            info, code = {"no_reply": str(exc)[:500]}, WAIT
        failed = not (code or "").strip() or code.strip() == WAIT
        st["row"] = st["row"] + 1 if failed else 0
        if failed:
            info = {**(info or {}), "failed_tries_in_a_row": st["row"]}
            print(f"Failed try {st['row']} in a row (step {st['step']})", flush=True)
            if st["row"] >= limit and CALLS["ok"] > st["ok_before"]:
                with open(os.path.join(self._results_dir, MARKER), "w") as f:
                    json.dump({"failed_tries_in_a_row": st["row"], "step": st["step"]}, f)
                st["end"] = True
        return info, code

    init = cls.__init__

    def with_dir(self, models, screen, results_dir):
        init(self, models, screen, results_dir)
        self._results_dir = results_dir

    cls.__init__, cls.predict = with_dir, counted


class Finder(importlib.abc.MetaPathFinder):
    def __init__(self, limit):
        self.limit = limit

    def find_spec(self, name, search_path=None, target=None):
        if name != TARGET:
            return None
        sys.meta_path.remove(self)  # needed once; the normal finders answer
        spec = importlib.util.find_spec(name)
        if spec is None or spec.loader is None:
            return spec
        run = spec.loader.exec_module

        def exec_module(module):
            run(module)
            patch(module, self.limit)  # an error here fails the run loudly: never run without the rule
        spec.loader.exec_module = exec_module
        return spec


def install():
    limit = int(os.environ.get("FAILED_TRIES_LIMIT") or 0)
    if limit:
        sys.meta_path.insert(0, Finder(limit))
