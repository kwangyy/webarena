"""The whole run_task path on a real display, without the WebArena sites or a model.

Run with WebArena's .venv on Linux, after setup_agents.sh (any one agent venv is enough):

    webarena/.venv/bin/python -m pytest other_agents/tests/test_desktop.py

As jiuwen_arena's tests/test_jiuwen_arena.py, a local HTTP server stands in for
the sites. It starts Xvfb and a headed Chromium (desktop.py), sets the task up
over CDP, runs gui_agent.py in an agent venv with the scripted adapter (real
screenshots, real pyautogui through X, the action guard, answer.json), then
grades with WebArena's own string_match, url_match and program_html evaluators.
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import shutil
import sys
import threading

import pytest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO_ROOT)

# browser_env/env_config.py asserts these at import (the graders import it).
for _var in ("REDDIT", "SHOPPING", "SHOPPING_ADMIN", "GITLAB", "WIKIPEDIA", "MAP", "HOMEPAGE"):
    os.environ.setdefault(_var, f"http://{_var.lower()}.test:1234")

from other_agents.run_common import agent_python, run_agent_child  # noqa: E402

pytestmark = pytest.mark.skipif(not sys.platform.startswith("linux") or not shutil.which("Xvfb")
                                or not os.path.isfile(agent_python("scripted")),
                                reason="needs Linux, Xvfb and an agent venv (other_agents/setup_agents.sh)")

PAGES = {
    "/a": "<html><head><title>A</title></head><body><p id='who'>"
          "<script>document.write(document.cookie)</script></p></body></html>",
    "/form": "<html><head><title>Form</title></head><body><input id='q' autofocus></body></html>",
    "/b": "<html><head><title>B</title></head><body>b</body></html>",
}


@pytest.fixture(scope="module")
def site():
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            body = PAGES.get(self.path.split("?")[0], "<html><body>other</body></html>").encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture()
def desktop():
    from other_agents.desktop import TaskDesktop

    d = TaskDesktop(screen=(1280, 800))
    d.start()
    yield d
    d.close()


def run_scripted(desktop, tmp_path, actions, answer, urls):
    script = tmp_path / "script.json"
    script.write_text(json.dumps({"actions": actions, "answer": answer}), encoding="utf-8")
    os.environ["SCRIPTED_ACTIONS"] = str(script)
    args = argparse.Namespace(agent="scripted", max_steps=len(actions) + 2, screen_size="1280x800",
                              sleep_after=0.5, skills_dir="", time_budget=120, max_failed_calls=10)
    status = run_agent_child(args, desktop.display, desktop.cdp_url, {"task_id": 0, "intent": "test"}, urls,
                             str(tmp_path))
    return status, json.loads((tmp_path / "answer.json").read_text(encoding="utf-8"))


def config(tmp_path, site, eval_block):
    cfg = {"task_id": 9999, "sites": ["test"], "intent": "test", "storage_state": None,
           "start_url": f"{site}/a", "geolocation": None, "eval": eval_block}
    path = tmp_path / "config.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    return str(path)


def test_setup_opens_start_tabs_with_cookies(desktop, site, tmp_path):
    state = tmp_path / "state.json"
    state.write_text(json.dumps({"cookies": [{"name": "session", "value": "s3cr3t", "domain": "127.0.0.1",
                                              "path": "/", "expires": -1, "httpOnly": False, "secure": False,
                                              "sameSite": "Lax"}], "origins": []}), encoding="utf-8")
    desktop.setup_task({"storage_state": str(state)}, [f"{site}/a", f"{site}/b"])
    assert [p.url for p in desktop.context.pages] == [f"{site}/a", f"{site}/b"]  # the launch tab is gone
    assert "session=s3cr3t" in desktop.context.pages[0].inner_text("#who")
    assert desktop.grading_page().url == f"{site}/a"  # the first tab is in front


def test_agent_acts_through_the_screen_and_is_graded(desktop, site, tmp_path):
    from other_agents.run_task import grade

    desktop.setup_task({}, [f"{site}/a"])
    status, answer = run_scripted(desktop, tmp_path, [
        "import pyautogui; pyautogui.hotkey('ctrl', 'l')",
        f"import pyautogui; pyautogui.write({site + '/form'!r}); pyautogui.press('enter')",
        "import time; time.sleep(1.5)",
        "import pyautogui; pyautogui.write('hello')",
        "import subprocess; subprocess.run(['true'])",  # refused by the action guard, the run goes on
    ], "Quest Band", [f"{site}/a"])
    assert status == "completed"
    assert answer == {"answer": "Quest Band", "by": "done", "steps": 6, "blocked_actions": 1}
    assert len(list((tmp_path / "screenshots").glob("step_*.png"))) == 6
    steps = [json.loads(line) for line in (tmp_path / "trajectory.jsonl").read_text(encoding="utf-8").splitlines()]
    assert steps[-2]["blocked"].startswith("import of subprocess") and steps[-1]["kind"] == "done"

    string_cfg = config(tmp_path, site, {"eval_types": ["string_match"],
                                         "reference_answers": {"exact_match": "Quest Band"},
                                         "reference_url": "", "program_html": [], "string_note": ""})
    assert grade(desktop, string_cfg, answer["answer"], str(tmp_path)) == 1.0
    url_cfg = config(tmp_path, site, {"eval_types": ["url_match"], "reference_answers": None,
                                      "reference_url": f"{site}/form", "url_note": "GOLD in PRED", "program_html": []})
    assert grade(desktop, url_cfg, "", str(tmp_path)) == 1.0
    html_cfg = config(tmp_path, site, {"eval_types": ["program_html"], "reference_answers": None,
                                       "reference_url": "", "program_html": [
                                           {"url": "last", "locator": "document.querySelector('#q').value",
                                            "required_contents": {"must_include": ["hello"]}}]})
    assert grade(desktop, html_cfg, "", str(tmp_path)) == 1.0


def test_graded_tab_is_the_one_on_screen(desktop, site, tmp_path):
    desktop.setup_task({}, [f"{site}/a", f"{site}/b"])
    status, _ = run_scripted(desktop, tmp_path, ["import pyautogui; pyautogui.hotkey('ctrl', '2')",
                                                 "import time; time.sleep(1)"], "Done", [f"{site}/a", f"{site}/b"])
    assert status == "completed"
    assert desktop.grading_page().url == f"{site}/b"
