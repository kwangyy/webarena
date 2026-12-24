"""Log the tokens and cost of every model call to $SA_USAGE_LOG (one JSON line per call); does nothing when unset.

Wraps openai 1.x+ Completions.create (agents) and openai 0.27 ChatCompletion.create (the grader) once their
modules are imported. Arguments, results and exceptions pass through unchanged; logging errors are swallowed.
"""
import os
import sys


def _chain():
    # this file shadows any other sitecustomize (e.g. the distribution's): run that one too
    here = os.path.dirname(os.path.abspath(__file__))
    for p in sys.path:
        f = os.path.join(p or ".", "sitecustomize.py")
        if os.path.abspath(p or ".") != here and os.path.isfile(f):
            with open(f) as fh:
                exec(compile(fh.read(), f, "exec"), {"__name__": "sitecustomize", "__file__": f})
            return


def _install(path):
    import functools
    import importlib.abc
    import importlib.util
    import json
    import time

    def get(o, *names):
        for n in names:
            if o is None:
                return None
            o = o.get(n) if isinstance(o, dict) else getattr(o, n, None)
        return o

    def write(row):
        try:
            line = (json.dumps(row, default=str) + "\n").encode()
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
            try:
                os.write(fd, line)
            finally:
                os.close(fd)
        except Exception:
            pass

    def wrap(func, role):
        @functools.wraps(func)
        def create(*args, **kwargs):
            row = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "role": role,
                   "model": kwargs.get("model")}
            t0 = time.monotonic()
            try:
                out = func(*args, **kwargs)
            except BaseException as exc:
                write({**row, "ok": False, "seconds": round(time.monotonic() - t0, 2),
                       "error": type(exc).__name__,
                       "http_status": getattr(exc, "status_code", None) or getattr(exc, "http_status", None)})
                raise
            try:
                u = get(out, "usage")
                write({**row, "ok": True, "seconds": round(time.monotonic() - t0, 2),
                       "served_model": get(out, "model"), "provider": get(out, "provider"),
                       "prompt_tokens": get(u, "prompt_tokens"), "completion_tokens": get(u, "completion_tokens"),
                       "cached_tokens": get(u, "prompt_tokens_details", "cached_tokens"),
                       "reasoning_tokens": get(u, "completion_tokens_details", "reasoning_tokens"),
                       "cost": get(u, "cost")})
            except Exception:
                pass
            return out
        return create

    def patch_new(mod):
        mod.Completions.create = wrap(mod.Completions.create, "agent")

    def patch_old(mod):
        mod.ChatCompletion.create = staticmethod(wrap(mod.ChatCompletion.create, "grader"))

    targets = {"openai.resources.chat.completions.completions": patch_new,  # newer 1.x and later
               "openai.resources.chat.completions": patch_new,              # early 1.x: a plain module
               "openai.api_resources.chat_completion": patch_old}

    class Finder(importlib.abc.MetaPathFinder):
        def find_spec(self, name, search, target=None):
            patch = targets.get(name)
            if patch is None:
                return None
            for f in sys.meta_path:
                if f is self or not hasattr(f, "find_spec"):
                    continue
                spec = f.find_spec(name, search, target)
                if spec is None:
                    continue
                if name == "openai.resources.chat.completions" and spec.submodule_search_locations:
                    return spec  # a package: its .completions submodule is the one patched
                run = spec.loader.exec_module

                def exec_module(mod, run=run):
                    run(mod)
                    try:
                        patch(mod)
                    except Exception as exc:
                        write({"role": "hook", "ok": False, "error": f"patch failed: {type(exc).__name__}"})
                spec.loader.exec_module = exec_module
                return spec
            return None

    sys.meta_path.insert(0, Finder())


try:
    if os.environ.get("SA_USAGE_LOG"):
        _install(os.environ["SA_USAGE_LOG"])
except Exception:
    pass
# only the agent process (gui_agent.py); not swallowed: a run without the rule must not pass as one with it
if os.environ.get("SA_FAILED_TRIES") and any(a.endswith("gui_agent.py") for a in getattr(sys, "orig_argv", [])):
    import failed_tries
    failed_tries.install(int(os.environ["SA_FAILED_TRIES"]), os.path.join(os.getcwd(), failed_tries.MARKER))
_chain()
