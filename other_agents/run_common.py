"""Parent-side helpers: which agents there are, starting the agent process, the run record.

Each agent runs in its own venv (their dependencies conflict with WebArena's
and with each other's); this process runs in WebArena's .venv. They share
nothing but the X display, the task's instruction and files in the run's
results directory.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
from typing import Any

from other_agents.protocol import EXIT_MODEL_UNAVAILABLE, EXIT_NO_ANSWER

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHILD = os.path.join(REPO_ROOT, "other_agents", "gui_agent.py")
RESULTS_ROOT = os.path.join(REPO_ROOT, "results", "other_agents")

# agent name -> its venv in the repository root (other_agents/setup_agents.sh creates them)
AGENT_VENVS = {
    "agent_s3": ".venv-agent-s3",
    "vlaa_gui": ".venv-vlaa-gui",
    "os_symphony": ".venv-os-symphony",
}
# "scripted" (adapters/scripted.py) plays SCRIPTED_ACTIONS without a model: a smoke test of display, actions and
# grading. It needs no agent package, so it runs in whichever agent venv exists.
AGENTS = tuple(AGENT_VENVS) + ("scripted",)


def agent_python(agent: str) -> str:
    venvs = [AGENT_VENVS[agent]] if agent in AGENT_VENVS else list(AGENT_VENVS.values())
    paths = [os.path.join(REPO_ROOT, venv, "bin", "python") for venv in venvs]
    return next((p for p in paths if os.path.isfile(p)), paths[0])


def results_dir_of(agent: str, task_id: int, tag: str) -> str:
    return os.path.join(RESULTS_ROOT, agent, f"{task_id}_{tag}")


def run_agent_child(args: argparse.Namespace, display: str, cdp_url: str, task: dict[str, Any],
                    start_urls: list[str], results_dir: str) -> str:
    """Run the agent process; return 'completed', 'timeout' or why it stopped."""
    instruction_file = os.path.join(results_dir, "instruction.txt")
    with open(instruction_file, "w", encoding="utf-8") as f:
        f.write(task["intent"])
    cmd = [agent_python(args.agent), CHILD, "--agent", args.agent, "--task-id", str(task["task_id"]),
           "--instruction-file", instruction_file, "--results-dir", results_dir,
           "--max-steps", str(args.max_steps), "--screen-size", args.screen_size,
           "--sleep-after", str(args.sleep_after), "--max-failed-calls", str(args.max_failed_calls),
           # Only to log the front tab's URL with each step; the agent never drives the browser over CDP.
           "--cdp-url", cdp_url]
    for url in start_urls:
        cmd += ["--start-url", url]
    if args.skills_dir:
        cmd += ["--skills-dir", args.skills_dir]
    env = {**os.environ, "DISPLAY": display, "PYTHONIOENCODING": "utf-8", "PYTHONUNBUFFERED": "1"}
    log_path = os.path.join(results_dir, "agent.log")
    print(f"Agent log: {log_path}", flush=True)
    with open(log_path, "w", encoding="utf-8") as log:
        proc = subprocess.Popen(cmd, cwd=results_dir, stdout=log, stderr=subprocess.STDOUT, env=env,
                                start_new_session=True)
        try:
            code = proc.wait(timeout=args.time_budget or None)  # 0 = no limit
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)  # the whole tree
            proc.wait()
            return "timeout"
    if code == EXIT_NO_ANSWER:
        return "stopped at the step limit without done() or fail()"
    if code == EXIT_MODEL_UNAVAILABLE:
        return "stopped early: no model call succeeded"
    return "completed" if code == 0 else f"failed (exit {code})"


def save_run_record(results_dir: str, record: dict[str, Any]) -> None:
    with open(os.path.join(results_dir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
