"""One adapter per agent, each run in that agent's own venv by gui_agent.py.

An adapter builds the agent as its own OSWorld runner does and exposes:

    adapter.predict(instruction, screenshot_png, last_step) -> (info: dict, code: str)
    adapter.answer  # the text given to done(), once the agent has called it

``code`` is the agent's action as it would go to OSWorld's env.step: pyautogui
code, or one of the markers DONE, FAIL, WAIT, NEXT.

What every adapter changes, and nothing more:

* The grounding class is subclassed so that ``done()`` takes the answer
  (jiuwen_arena's submit_answer: WebArena grades a question by that text) and
  so that actions with no place on a single browser window (open an app, switch
  apps, spreadsheet cells) are not offered. A method is offered when it carries
  the agents' ``@agent_action`` mark; the subclass redefines these without it.
* The code agent (runs Python/Bash on the machine) and the web search agent
  (searches the public internet) are left off: WebArena tasks are done through
  the sites' own UI, as jiuwen_arena keeps openjiuwen's storage and network
  tools off.

Models come from the environment (.env), shared by all three agents:

    OPENROUTER_API_KEY, OPENROUTER_API_BASE   as for jiuwen_arena
    OTHER_AGENT_MODEL                          main model (default: MODEL_NAME, jiuwen_arena's model)
    GROUND_MODEL                               grounding model (default bytedance/ui-tars-1.5-7b)
    GROUND_API_BASE, GROUND_API_KEY            grounding endpoint (default: the OpenRouter ones)
    GROUNDING_WIDTH, GROUNDING_HEIGHT          the grounding model's coordinate space (default 1920x1080,
                                               right for UI-TARS-1.5-7B; 1000x1000 for UI-TARS-72B)
"""
from __future__ import annotations

import importlib
import os
from dataclasses import dataclass

HIDDEN_ACTION_ERROR = "This action is not available here: the screen is a single browser window."


@dataclass
class Models:
    model: str
    api_base: str
    api_key: str
    ground_model: str
    ground_api_base: str
    ground_api_key: str
    grounding_width: int
    grounding_height: int

    @classmethod
    def from_env(cls) -> "Models":
        def env(name: str, default: str = "") -> str:
            return (os.environ.get(name) or default).strip().strip('"')

        base, key = env("OPENROUTER_API_BASE", "https://openrouter.ai/api/v1"), env("OPENROUTER_API_KEY")
        model = env("OTHER_AGENT_MODEL", env("MODEL_NAME"))
        if not model or not key:
            raise SystemExit("Set OPENROUTER_API_KEY and MODEL_NAME (or OTHER_AGENT_MODEL) in .env")
        return cls(model=model, api_base=base, api_key=key,
                   ground_model=env("GROUND_MODEL", "bytedance/ui-tars-1.5-7b"),
                   ground_api_base=env("GROUND_API_BASE", base), ground_api_key=env("GROUND_API_KEY", key),
                   grounding_width=int(env("GROUNDING_WIDTH", "1920")),
                   grounding_height=int(env("GROUNDING_HEIGHT", "1080")))


# "scripted" plays a fixed list of actions (adapters/scripted.py): tests and model-free smoke runs.
MODULES = {"agent_s3": "agent_s3", "vlaa_gui": "vlaa_gui", "os_symphony": "os_symphony", "scripted": "scripted"}


def build(agent: str, models: Models, screen: tuple[int, int], results_dir: str):
    """The adapter for ``agent``. Imported here, so each venv only needs its own agent installed."""
    module = importlib.import_module(f"other_agents.adapters.{MODULES[agent]}")
    return module.Adapter(models, screen, results_dir)
