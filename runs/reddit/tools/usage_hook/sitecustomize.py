"""Log the token usage of every model call to the JSONL file named by SA_USAGE_LOG. Does nothing without it.

Put this folder first on PYTHONPATH. Wraps, when the openai package is imported:
  openai >= 1 : openai.resources.chat.completions.completions.Completions.create   (the agent)  -> role "agent"
  openai 0.27 : openai.api_resources.chat_completion.ChatCompletion.create         (the grader) -> role "grader"
Arguments, results and exceptions pass through unchanged, and a logging error never reaches the caller. No prompt,
answer or header is written. The client's own silent retries inside one call count as one call.
"""
import os
import sys

import failed_tries


def _run_shadowed():
    # Python imports only the first sitecustomize on the path; run the one this file hides, if any.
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

    targets = {"openai.resources.chat.completions.completions": ("Completions", "agent"),
               "openai.api_resources.chat_completion": ("ChatCompletion", "grader")}

    def as_dict(x):
        if x is None:
            return {}
        if isinstance(x, dict):
            return x
        return x.model_dump() if hasattr(x, "model_dump") else {}

    def record(role, kwargs, t0, resp=None, exc=None):
        try:
            row = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "role": role,
                   "model": kwargs.get("model"), "ok": exc is None, "seconds": round(time.time() - t0, 2)}
            if exc is not None:
                row["error"] = type(exc).__name__
                row["http_status"] = getattr(exc, "status_code", None) or getattr(exc, "http_status", None)
            else:
                get = resp.get if isinstance(resp, dict) else (lambda k: getattr(resp, k, None))
                u = as_dict(get("usage"))
                row.update({"served_model": get("model"), "provider": get("provider"), "has_usage": bool(u),
                            "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
                            "cached_tokens": as_dict(u.get("prompt_tokens_details")).get("cached_tokens"),
                            "reasoning_tokens": as_dict(u.get("completion_tokens_details")).get("reasoning_tokens"),
                            "cost": u.get("cost")})
            line = (json.dumps(row, default=str) + "\n").encode()
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
            try:
                os.write(fd, line)  # one append, so parallel threads do not mix lines
            finally:
                os.close(fd)
        except Exception:
            pass

    def wrap(func, role):
        @functools.wraps(func)
        def create(*args, **kwargs):
            t0 = time.time()
            try:
                resp = func(*args, **kwargs)
            except Exception as exc:
                record(role, kwargs, t0, exc=exc)
                raise
            record(role, kwargs, t0, resp=resp)
            failed_tries.CALLS["ok"] += 1
            return resp
        return create

    def patch(module, cls_name, role):
        cls = getattr(module, cls_name)
        raw = cls.__dict__["create"]
        if isinstance(raw, classmethod):
            cls.create = classmethod(wrap(raw.__func__, role))
        else:
            cls.create = wrap(raw, role)

    class Finder(importlib.abc.MetaPathFinder):
        def find_spec(self, name, search_path=None, target=None):
            if name not in targets:
                return None
            sys.meta_path.remove(self)  # let the normal finders answer, then patch after the module has run
            try:
                spec = importlib.util.find_spec(name)
            finally:
                sys.meta_path.insert(0, self)
            if spec is None or spec.loader is None:
                return spec
            run = spec.loader.exec_module

            def exec_module(module):
                run(module)
                try:
                    patch(module, *targets[name])
                except Exception:
                    print("usage hook: could not patch " + name, file=sys.stderr)
            spec.loader.exec_module = exec_module
            return spec

    sys.meta_path.insert(0, Finder())


try:
    _run_shadowed()
except Exception:
    pass
if os.environ.get("SA_USAGE_LOG"):
    _install(os.environ["SA_USAGE_LOG"])
failed_tries.install()
