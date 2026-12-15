"""Stop a run whose model calls keep failing, instead of letting it wait out the time budget.

The agents retry failed calls on their own (Agent S3 3 times, VLAA-GUI 10
times with backoff) and then carry on to the next step, so a dead key or a
model that is down leaves a run retrying until --time-budget, with nothing on
screen to show it. Every agent reaches its models (the agent's and the
grounding one) through the OpenAI client's chat.completions.create; this
wraps that one method and counts failures in a row. When ``limit`` calls in
a row have failed and none has succeeded for MIN_FAILING_SECONDS, it raises
ModelUnavailable. That is a BaseException, so the agents' own
``except Exception`` retries do not swallow it; gui_agent.py stops the run.

Imported only by the agent process (the agents' venvs); no openai import
until install().
"""
from __future__ import annotations

import functools
import time
from typing import Any, Callable, Optional

# A short outage (a few 502s, a rate limit) passes; a key that is out of credit stops the run after this long.
MIN_FAILING_SECONDS = 60.0


class ModelUnavailable(BaseException):
    """No model call has succeeded for a while: stop the run."""


class CallGuard:
    def __init__(self, limit: int, min_seconds: float = MIN_FAILING_SECONDS,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self.limit = limit  # failures in a row; 0 = never stop
        self.min_seconds = min_seconds
        self.clock = clock
        self.failures = 0
        self.successes = 0
        self.last_success = clock()  # the run's start counts as one, so a dead key stops after min_seconds
        self.last_error = ""
        self.tripped: Optional[str] = None

    def wrap(self, func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def guarded(*args: Any, **kwargs: Any) -> Any:
            if self.tripped:  # every later call too, including one from another thread
                raise ModelUnavailable(self.tripped)
            try:
                out = func(*args, **kwargs)
            except Exception as exc:
                self.failures += 1
                self.last_error = f"{type(exc).__name__}: {exc}"[:500]
                if self.limit and self.failures >= self.limit \
                        and self.clock() - self.last_success >= self.min_seconds:
                    self.tripped = (f"{self.failures} model calls in a row failed and none succeeded for "
                                    f"{self.clock() - self.last_success:.0f} s; last error: {self.last_error}")
                    raise ModelUnavailable(self.tripped) from exc
                raise
            self.failures, self.successes, self.last_success = 0, self.successes + 1, self.clock()
            return out

        return guarded


def install(limit: int) -> Optional[CallGuard]:
    """Guard every chat.completions.create of the OpenAI client (openai >= 1). None when limit is 0."""
    if not limit:
        return None
    from openai.resources.chat.completions import Completions

    guard = CallGuard(limit)
    Completions.create = guard.wrap(Completions.create)
    return guard
