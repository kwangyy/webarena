"""Each adapter against its agent's own code, without a model, sites or display.

Run in each agent's venv; the agents that are not installed there are skipped:

    .venv-agent-s3/bin/python -m pytest other_agents/tests/test_adapters.py
    .venv-vlaa-gui/bin/python -m pytest other_agents/tests/test_adapters.py
    .venv-os-symphony/bin/python -m pytest other_agents/tests/test_adapters.py

It checks what the WebArena runs rely on, through the agents' own code paths:
the model is offered done(answer) and not the hidden actions; the action the
model writes (``agent.done(answer=...)``) goes through the agent's own
create_pyautogui_code and records the answer; a hidden action is refused; and
the pyautogui code of click / type / scroll passes the action guard. No
request is sent: grounding is replaced by fixed coordinates. Moving an agent's
pin in setup_server.sh: rerun this.
"""
from __future__ import annotations

import importlib
import inspect
import os
import sys

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO_ROOT)

from other_agents import action_guard  # noqa: E402
from other_agents.adapters import Models  # noqa: E402

MODELS = Models(model="test/model", api_base="http://127.0.0.1:9/v1", api_key="test",
                ground_model="bytedance/ui-tars-1.5-7b", ground_api_base="http://127.0.0.1:9/v1",
                ground_api_key="test", grounding_width=1920, grounding_height=1080)
SCREEN = (1920, 1080)
HIDDEN = ("open", "switch_applications", "set_cell_values", "call_code_agent", "call_search_agent")


def adapter_or_skip(name: str, tmp_path):
    try:
        module = importlib.import_module(f"other_agents.adapters.{name}")
    except ImportError as exc:
        pytest.skip(f"{name} is not installed in this venv ({exc})")
    return module, module.Adapter(MODELS, SCREEN, str(tmp_path))


def offered(cls) -> set[str]:
    """The actions the agents' prompt builders list: methods marked by @agent_action."""
    return {n for n in dir(cls) if callable(getattr(cls, n, None)) and getattr(getattr(cls, n), "is_agent_action", False)}


def create_code(name: str, aci, code: str):
    """The agent's own create_pyautogui_code: how its worker turns the model's code into an action."""
    utils = {"agent_s3": "gui_agents.s3.utils.common_utils",
             "vlaa_gui": "vlaa_gui.utils.common_utils",
             "os_symphony": "mm_agents.os_symphony.utils.common_utils"}[name]
    result = importlib.import_module(utils).create_pyautogui_code(aci, code, {"screenshot": b""})
    return result[0] if isinstance(result, tuple) else result


@pytest.mark.parametrize("name", ["agent_s3", "vlaa_gui", "os_symphony"])
def test_done_takes_the_answer_and_hidden_actions_are_gone(name, tmp_path):
    _, adapter = adapter_or_skip(name, tmp_path)
    actions = offered(type(adapter.aci))
    assert {"done", "fail", "click", "type", "scroll", "hotkey"} <= actions
    assert not actions & set(HIDDEN)
    assert "answer" in inspect.signature(type(adapter.aci).done).parameters

    assert create_code(name, adapter.aci, 'agent.done(answer="Quest Lumaflex Band, 25.99")') == "DONE"
    assert adapter.answer == "Quest Lumaflex Band, 25.99"
    assert create_code(name, adapter.aci, "agent.fail()") == "FAIL"
    for hidden in ("open", "call_code_agent", "call_search_agent"):
        if hasattr(adapter.aci, hidden):
            with pytest.raises(Exception):
                create_code(name, adapter.aci, f"agent.{hidden}('x')")


def test_agent_s3_prompt_lists_done_with_answer(tmp_path):
    _, adapter = adapter_or_skip("agent_s3", tmp_path)
    from gui_agents.s3.memory.procedural_memory import PROCEDURAL_MEMORY

    prompt = PROCEDURAL_MEMORY.construct_simple_worker_procedural_memory(type(adapter.aci), skipped_actions=[])
    assert "def done(self, answer: str = '')" in prompt
    assert "def open(" not in prompt and "def switch_applications(" not in prompt


def test_os_symphony_prompt_follows_the_webarena_tool_config(tmp_path):
    module, adapter = adapter_or_skip("os_symphony", tmp_path)
    from mm_agents.os_symphony.memory.procedural_memory import PROCEDURAL_MEMORY

    prompt = PROCEDURAL_MEMORY.construct_simple_worker_procedural_memory(
        type(adapter.aci), skipped_actions=[], tool_config=module.TOOL_CONFIG, platform="linux")
    assert "def done(self, answer: str = '')" in prompt
    for gone in ("def open(", "def call_code_agent(", "def call_search_agent("):
        assert gone not in prompt
    eager = PROCEDURAL_MEMORY.construct_eager_mode_procedural_memory(type(adapter.aci))
    assert "def done(self, answer: str = '')" in eager


@pytest.mark.parametrize("name", ["agent_s3", "vlaa_gui", "os_symphony"])
def test_gui_actions_pass_the_guard(name, tmp_path, monkeypatch):
    _, adapter = adapter_or_skip(name, tmp_path)
    aci = adapter.aci
    grounder = getattr(aci, "grounder_agent", aci)  # OS-Symphony grounds in a separate agent
    monkeypatch.setattr(grounder, "generate_coords", lambda *a, **k: [960, 540], raising=True)
    for code in ('agent.click("the Search button", 1, "left")',
                 'agent.type("the search box", "café au lait", overwrite=True, enter=True)',
                 'agent.scroll("the product list", -5)',
                 "agent.hotkey(['ctrl', 'l'])"):
        action = create_code(name, aci, code)
        action_guard.check(action_guard.normalize(action))
