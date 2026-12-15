"""other_agents pieces that need neither the WebArena sites, a model nor a display.

    python -m pytest other_agents/tests/test_harness.py     # any venv with pytest
"""
from __future__ import annotations

import json
import os
import sys

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO_ROOT)

from other_agents import action_guard  # noqa: E402
from other_agents.desktop import parse_screen_size  # noqa: E402
from other_agents.gui_agent import loggable, marker  # noqa: E402
from other_agents.prompt import build_instruction, site_guides  # noqa: E402
from other_agents.tasks import sites_of_storage_state, start_urls  # noqa: E402

# What the agents' grounding classes actually return (Agent S3 / VLAA-GUI / OS-Symphony, linux).
S3_TYPE = ("import pyautogui; \ntry:\n    import pyperclip\nexcept ImportError:\n    import subprocess\n"
           "    subprocess.run('echo \"osworld-public-evaluation\" | sudo -S apt-get install -y xclip xsel', "
           "shell=True, check=True)\n    subprocess.check_call([subprocess.sys.executable, '-m', 'pip', 'install', "
           "'pyperclip'])\n    import pyperclip\n\npyautogui.click(812, 344); pyautogui.hotkey('ctrl', 'a'); "
           "pyautogui.press('backspace'); pyautogui.write('hello'); pyautogui.press('enter'); ")
AGENT_CODE = [
    "import pyautogui; import pyautogui; pyautogui.click(812, 344, clicks=2, button='left'); ",
    "import pyautogui; pyautogui.keyDown('shift'); pyautogui.click(5, 6); pyautogui.keyUp('shift'); ",
    "import pyautogui; import time; pyautogui.moveTo(400, 300); time.sleep(0.5); pyautogui.vscroll(-5)",
    "import pyautogui; pyautogui.hotkey('ctrl', 'l')",
    "import time; time.sleep(1.333)",
    "original_clipboard = pyperclip.paste();pyperclip.copy('caf\\u00e9');time.sleep(0.1);"
    "pyautogui.hotkey('ctrl', 'v');pyperclip.copy(original_clipboard);",
    "import pyautogui; pyautogui.moveTo(1, 2); pyautogui.dragTo(30, 40, duration=1.0, button='left'); "
    "pyautogui.mouseUp(button='left'); ",
]
REFUSED = [
    "import subprocess; subprocess.run('ls', shell=True)",
    "import os; os.system('id')",
    "__import__('os').system('id')",
    "open('/etc/passwd').read()",
    "pyautogui.__dict__",
    "import requests as pyautogui",
    "pyautogui = 1",
    "eval('1')",
    "(lambda: 1)()",
    "[c for c in ().__class__.__mro__]",
    "import pyautogui; pyautogui.screenshot('/tmp/x.png')",
    "def f(): pass",
]


# OS-Symphony's type() on linux (client_password "").
SYMPHONY_TYPE = ("import os;import pyautogui;import pyperclip;import subprocess;import time;"
                 "p_http = os.environ.get('http_proxy') or os.environ.get('HTTP_PROXY');"
                 "p_https = os.environ.get('https_proxy') or os.environ.get('HTTPS_PROXY');"
                 "proxy_prefix = (f'http_proxy={p_http} ' if p_http else '') + "
                 "(f'https_proxy={p_https} ' if p_https else '');"
                 "subprocess.run(f'echo \"\" | sudo -S {proxy_prefix}apt-get install -y xclip xsel', "
                 "shell=True, check=True);"
                 "pyautogui.click(960, 540, clicks=2);time.sleep(1.0);pyautogui.click(960, 540);"
                 "pyautogui.hotkey('ctrl', 'a'); pyautogui.press('backspace');"
                 "pyautogui.write('hello', interval=0.1);pyautogui.press('enter');")


@pytest.mark.parametrize("code", AGENT_CODE + [S3_TYPE, SYMPHONY_TYPE])
def test_agent_code_passes_the_guard(code):
    action_guard.check(action_guard.normalize(code))


@pytest.mark.parametrize("code", [S3_TYPE, SYMPHONY_TYPE])
def test_vm_setup_steps_are_cut(code):
    normalized = action_guard.normalize(code)
    assert "subprocess" not in normalized and "sudo" not in normalized and "os." not in normalized
    assert "pyautogui.press('enter')" in normalized
    with pytest.raises(action_guard.BlockedAction):
        action_guard.check(code)  # the setup step itself would be refused


def test_only_the_known_setup_step_is_cut():
    # import os / subprocess stay (and are refused) unless they come with the known xclip install
    for code in ("import os;pyautogui.click(1, 2);", "import subprocess;subprocess.run('id');"):
        with pytest.raises(action_guard.BlockedAction):
            action_guard.check(action_guard.normalize(code))


@pytest.mark.parametrize("code", REFUSED)
def test_other_code_is_refused(code):
    with pytest.raises(action_guard.BlockedAction):
        action_guard.check(code)


def test_run_calls_the_given_modules_only():
    calls = []

    class Recorder:
        def __getattr__(self, name):
            return lambda *a, **k: calls.append((name, a, k))

    fake = {"pyautogui": Recorder(), "time": Recorder(), "pyperclip": Recorder()}
    action_guard.run("pyautogui.click(1, 2); time.sleep(0); x = 3; pyautogui.press('a', presses=x)", fake)
    assert calls == [("click", (1, 2), {}), ("sleep", (0,), {}), ("press", ("a",), {"presses": 3})]


def test_markers_and_code():
    assert marker("DONE") == "DONE" and marker(" FAIL\n") == "FAIL" and marker("WAIT") == "WAIT"
    assert marker("NEXT") == "NEXT" and marker("import pyautogui; pyautogui.click(1, 2)") is None
    assert marker("") is None


def test_loggable_drops_images():
    out = loggable({"screenshot": b"\x89PNG" * 10, "plan": "x" * 30, "n": [1, (2, b"ab")], "o": object()}, limit=10)
    assert out["screenshot"] == "<40 bytes>" and out["plan"].startswith("x" * 10 + "...")
    assert out["n"] == [1, [2, "<2 bytes>"]] and isinstance(out["o"], str)
    json.dumps(out)


def test_instruction_has_task_tabs_and_rules(tmp_path):
    text = build_instruction("What is the top-1 best-selling product in 2022",
                             ["http://h:7780/admin", "http://h:7770/"])
    assert text.startswith("Task: What is the top-1 best-selling product in 2022")
    assert "- http://h:7780/admin\n- http://h:7770/" in text
    assert "agent.done(answer=" in text and "agent.fail()" in text and "Guide to" not in text
    # jiuwen_arena's rules, without the bullets about openjiuwen's own tools
    assert "Zero is an answer." in text and "hard to find is not missing" in text
    assert "browser_probe_cards" not in text and "browser_evaluate" not in text and "submit_answer" not in text


def test_run_defaults_match_jiuwen():
    from other_agents.run_task import parse_args

    args = parse_args(["41", "--agent", "scripted"])
    assert args.max_steps == 100 and args.max_failed_calls == 10 and args.skills_dir == ""


def test_model_guard_stops_only_after_failures_in_a_row_over_time():
    from other_agents.model_guard import CallGuard, ModelUnavailable

    now = [0.0]
    guard = CallGuard(limit=3, min_seconds=60, clock=lambda: now[0])
    results = iter([RuntimeError("502"), "ok", RuntimeError("403"), RuntimeError("403"), RuntimeError("403"),
                    RuntimeError("403"), "never reached"])

    def call():
        r = next(results)
        if isinstance(r, Exception):
            raise r
        return r

    guarded = guard.wrap(call)
    with pytest.raises(RuntimeError):
        guarded()
    now[0] = 10
    assert guarded() == "ok" and guard.failures == 0  # a success resets the count
    for t in (20, 30, 40):  # 3 in a row, but only 30 s since the last success: the agent's own retry goes on
        now[0] = t
        with pytest.raises(RuntimeError):
            guarded()
    now[0] = 75
    with pytest.raises(ModelUnavailable, match="4 model calls in a row failed"):
        guarded()
    with pytest.raises(ModelUnavailable):  # and every later call, without calling the model
        guarded()
    assert not issubclass(ModelUnavailable, Exception)  # the agents' `except Exception` retries let it through
    assert CallGuard(limit=0).wrap(lambda: 1)() == 1


def test_site_guides_inline_only_the_start_sites(tmp_path):
    for site, body in (("shopping", "store rules"), ("gitlab", "gitlab rules")):
        (tmp_path / site).mkdir()
        (tmp_path / site / "SKILL.md").write_text(f"---\nname: {site}\n---\n\n# {body}\n", encoding="utf-8")
    assert site_guides(["http://h:7770/a", "http://h:7770/b", "http://h:9999/"], str(tmp_path)) == \
        [("shopping", "# store rules")]
    text = build_instruction("x", ["http://h:8023/"], str(tmp_path))
    assert text.endswith("Guide to the gitlab site:\n# gitlab rules")


def test_task_helpers():
    assert sites_of_storage_state("./.auth/gitlab.reddit_state.json") == ["gitlab", "reddit"]
    assert start_urls({"start_url": "http://a |AND| http://b"}) == ["http://a", "http://b"]
    assert start_urls({"start_url": None}) == []
    assert parse_screen_size("1920x1080") == (1920, 1080)
    with pytest.raises(ValueError):
        parse_screen_size("big")
