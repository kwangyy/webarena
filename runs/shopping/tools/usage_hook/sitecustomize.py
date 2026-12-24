"""Per-call usage log. Does nothing unless SA_USAGE_LOG is set.

Wraps the one call every model request goes through: openai >= 1 Completions.create (agents) and openai 0.27
ChatCompletion.create (WebArena's grader). Appends one JSON line per call to SA_USAGE_LOG. Arguments, results and
exceptions pass through unchanged; an error in the logging itself is swallowed.
"""
import os
import sys

# This file shadows the system's sitecustomize: do what Ubuntu's does.
try:
    import apport_python_hook
except ImportError:
    pass
else:
    apport_python_hook.install()

if os.environ.get("SA_USAGE_LOG"):
    import functools
    import importlib.abc
    import importlib.util
    import json
    import time

    _PATH = os.environ["SA_USAGE_LOG"]
    _RULE = None
    if os.environ.get("SA_MAX_FAILED_TRIES"):  # fail_rule.py: end the run after N failed tries in a row
        import fail_rule as _RULE
    _V1 = ("openai.resources.chat.completions.completions", "openai.resources.chat.completions")
    _V0 = ("openai.api_resources.chat_completion",)

    def _as_dict(x):
        if x is None or isinstance(x, dict):
            return x
        return x.model_dump() if hasattr(x, "model_dump") else dict(x)

    def _log(side, kwargs, t0, out=None, exc=None):
        try:
            row = {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "side": side,
                   "model": kwargs.get("model"), "seconds": round(time.time() - t0, 2), "ok": exc is None}
            if exc is not None:
                row["error"] = type(exc).__name__
                row["http_status"] = getattr(exc, "status_code", None) or getattr(exc, "http_status", None)
            else:
                d = _as_dict(out) or {}
                u = _as_dict(d.get("usage")) or {}
                row.update(served_model=d.get("model"), provider=d.get("provider"),
                           prompt_tokens=u.get("prompt_tokens"), completion_tokens=u.get("completion_tokens"),
                           cached_tokens=(_as_dict(u.get("prompt_tokens_details")) or {}).get("cached_tokens"),
                           reasoning_tokens=(_as_dict(u.get("completion_tokens_details")) or {}).get("reasoning_tokens"),
                           cost=u.get("cost"))
                ch = d.get("choices") or [{}]
                row["finish_reason"] = ch[0].get("finish_reason")
                row["empty"] = not (ch[0].get("message") or {}).get("content")
            with open(_PATH, "a") as f:
                f.write(json.dumps(row) + "\n")
        except Exception:
            pass

    def _wrap(func, side):
        @functools.wraps(func)
        def logged(*args, **kwargs):
            seen, t0 = dict(kwargs), time.time()
            try:
                out = func(*args, **kwargs)
            except Exception as exc:
                _log(side, seen, t0, exc=exc)
                raise
            _log(side, seen, t0, out=out)
            if _RULE is not None:
                _RULE.ok_calls[0] += 1
            return out
        logged._usage_logged = True
        return logged

    def _patch(name, mod):
        if name in _V1:
            c = getattr(mod, "Completions", None)
            if c is not None and not getattr(c.create, "_usage_logged", False):
                c.create = _wrap(c.create, "agent")
        else:
            c = getattr(mod, "ChatCompletion", None)
            if c is not None and not getattr(c.create, "_usage_logged", False):
                c.create = staticmethod(_wrap(c.create, "grader"))  # c.create is already bound to the class

    class _Finder(importlib.abc.MetaPathFinder):
        busy = False

        def find_spec(self, name, path=None, target=None):
            if self.busy or name not in _V1 + _V0:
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
                try:
                    _patch(name, mod)
                except Exception:
                    pass
            spec.loader.exec_module = exec_module
            return spec

    sys.meta_path.insert(0, _Finder())
