#!/usr/bin/env python3
"""Run one WebArena task with another computer-use agent, then grade it.

Run with WebArena's own .venv from the repository root::

    webarena/.venv/bin/python other_agents/run_task.py 27 --agent agent_s3 --tag smoke

The same steps as jiuwen_arena/run_task.py, with a screen instead of a CDP hand-over:

1. Fill the task's site URLs and renew its login (other_agents/tasks.py).
2. Start an Xvfb display with a headed Chromium on it; set the cookies and
   start tabs over CDP (other_agents/desktop.py).
3. Run other_agents/gui_agent.py in the agent's venv on that display. It
   loops screenshot -> agent -> pyautogui, and records the answer the agent
   gives with done() (fail() is the answer N/A).
4. Grade with WebArena's own evaluator_router on the tab the agent ended on,
   with the answer as the trajectory's final stop action, as run.py does.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback

from dotenv import load_dotenv

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)
load_dotenv(os.path.join(REPO_ROOT, ".env"))

from other_agents.desktop import TaskDesktop, parse_screen_size  # noqa: E402
from other_agents.protocol import ANSWER_FILE, FINAL_URL_FILE, SUMMARY_FILE  # noqa: E402
from other_agents.run_common import (AGENTS, agent_python, results_dir_of, run_agent_child,  # noqa: E402
                                     save_run_record)
from other_agents.tasks import WEBARENA_ROOT, load_task, renew_login, start_urls, write_task_config  # noqa: E402
from other_agents.watch import Watcher, add_watch_args  # noqa: E402

sys.path.insert(1, WEBARENA_ROOT)  # browser_env, evaluation_harness (also importable if WebArena is pip install -e'd)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("task_id", type=int, help="task_id in config_files/test.raw.json (0-811)")
    p.add_argument("--agent", required=True, choices=AGENTS)
    p.add_argument("--tag", default="run", help="results go to results/other_agents/<agent>/<task_id>_<tag>/")
    p.add_argument("--max-steps", type=int, default=100,
                   help="agent steps (one screenshot and one action each); 100, as jiuwen_arena's --max-iterations "
                        "(openjiuwen's agent turns)")
    p.add_argument("--time-budget", type=int, default=1800, help="seconds for the agent; 0 = no limit")
    p.add_argument("--screen-size", default="1920x1080",
                   help="the display, which the browser window fills (OSWorld's default, which the agents and "
                        "UI-TARS grounding were tuned on)")
    p.add_argument("--sleep-after", type=float, default=1.0, help="seconds to wait after each action")
    p.add_argument("--skills-dir", default="",
                   help="inline the site guides from this folder (<site>/SKILL.md, e.g. jiuwen_arena/skills of a "
                        "jiuwen-agent checkout) into the instruction; default none")
    p.add_argument("--max-failed-calls", type=int, default=10,
                   help="stop the agent when this many model calls in a row have failed and none has succeeded "
                        "for 60 s (a dead key, a model that is down); 0 = never")
    p.add_argument("--chrome-path", default="", help="Chromium binary (default: CHROME_PATH or newest Playwright one)")
    p.add_argument("--no-renew-login", action="store_true",
                   help="use the task's .auth/ cookie file as is instead of logging in afresh")
    add_watch_args(p)
    args = p.parse_args(argv)
    parse_screen_size(args.screen_size)
    if args.skills_dir:
        args.skills_dir = os.path.abspath(args.skills_dir)
    return args


def read_json(path: str) -> dict:
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def answer_of(results_dir: str) -> tuple[str, bool]:
    """The recorded answer, and whether the agent gave one at all."""
    record = read_json(os.path.join(results_dir, ANSWER_FILE))
    return str(record.get("answer", "")), bool(record)


def use_grader_model() -> None:
    """Let GRADER_MODEL replace gpt-4-1106-preview in the LLM graders, as on the jiuwen-agent branch.

    That branch edits evaluation_harness/helper_functions.py to read GRADER_MODEL; upstream WebArena (what
    setup_server.sh clones) hard-codes the model, so the same switch is made here, in this process only.
    """
    grader = os.environ.get("GRADER_MODEL", "").strip()
    if not grader:
        return
    from evaluation_harness import helper_functions

    original = helper_functions.generate_from_openai_chat_completion
    if getattr(original, "_grader_model", None) == grader:
        return

    def with_grader_model(*args, **kwargs):
        kwargs["model"] = grader
        return original(*args, **kwargs)

    with_grader_model._grader_model = grader
    helper_functions.generate_from_openai_chat_completion = with_grader_model


def grade(desktop: TaskDesktop, config_file: str, answer: str, results_dir: str) -> float:
    # Imported here: evaluation_harness pulls in nltk/transformers, slow and only needed now.
    from browser_env.actions import create_stop_action
    from evaluation_harness import evaluator_router

    use_grader_model()
    page = desktop.grading_page()
    with open(os.path.join(results_dir, FINAL_URL_FILE), "w", encoding="utf-8") as f:
        f.write(page.url)
    # The graders read the last action (the answer) and nothing earlier; a
    # placeholder state stands in for the observations run.py would keep.
    trajectory = [{"observation": {}, "info": {}}, create_stop_action(answer)]
    evaluator = evaluator_router(config_file)
    return float(evaluator(trajectory=trajectory, config_file=config_file, page=page,
                           client=desktop.cdp_session(page)))


def run(args: argparse.Namespace) -> int:
    if not os.path.isfile(agent_python(args.agent)):
        raise SystemExit(f"{agent_python(args.agent)} not found; run other_agents/setup_agents.sh "
                         "(other_agents/README.md).")
    results_dir = results_dir_of(args.agent, args.task_id, args.tag)
    os.makedirs(results_dir, exist_ok=True)
    for stale in (ANSWER_FILE, FINAL_URL_FILE, SUMMARY_FILE, "result.json", "trajectory.jsonl"):
        if os.path.exists(os.path.join(results_dir, stale)):
            os.remove(os.path.join(results_dir, stale))

    task = load_task(args.task_id)
    print(f"Task {args.task_id} ({', '.join(task['sites'])}): {task['intent']}", flush=True)
    if not args.no_renew_login:
        task = renew_login(task, os.path.join(results_dir, "auth"))
    config_file = write_task_config(task, results_dir)
    urls = start_urls(task)

    record: dict = {"task_id": args.task_id, "sites": task["sites"], "intent": task["intent"],
                    "eval_types": task["eval"]["eval_types"], "benchmark": "webarena", "agent": args.agent,
                    "model": os.environ.get("OTHER_AGENT_MODEL") or os.environ.get("MODEL_NAME", ""),
                    "ground_model": os.environ.get("GROUND_MODEL", ""), "max_steps": args.max_steps,
                    "screen_size": args.screen_size, "site_guidance": bool(args.skills_dir)}
    watcher = start_watcher(args, results_dir)
    desktop = TaskDesktop(args.chrome_path, screen=parse_screen_size(args.screen_size))
    try:
        desktop.start()
        print(f"Display {desktop.display}, Chromium {desktop.cdp_url} ({desktop.chrome_path})", flush=True)
        desktop.setup_task(task, urls)
        if watcher:
            watcher.display, watcher.status = desktop.display, "running"

        started = time.monotonic()
        status = run_agent_child(args, desktop.display, desktop.cdp_url, task, urls, results_dir)
        agent_seconds = round(time.monotonic() - started)
        print(f"Agent {status} after {agent_seconds}s", flush=True)
        answer, submitted = answer_of(results_dir)
        summary = read_json(os.path.join(results_dir, SUMMARY_FILE))
        print(f"Answer: {answer!r} (by {summary.get('ended_by')})" if submitted
              else "Agent gave no answer; grading with an empty one.", flush=True)

        print("Evaluating...", flush=True)
        try:
            score = grade(desktop, config_file, answer, results_dir)
            grade_error = None
        except Exception as exc:  # noqa: BLE001 - a grader crash is a recorded 0, not a lost run
            score, grade_error = 0.0, f"{exc!r}\n{traceback.format_exc()}"
            print(f"Grader error: {exc!r}", flush=True)
        print(f"RESULT score={score} agent={status}", flush=True)
        record.update({"score": score, "agent_status": status, "agent_seconds": agent_seconds,
                       "answer": answer, "answer_submitted": submitted, "ended_by": summary.get("ended_by"),
                       "steps": summary.get("steps"), "blocked_actions": summary.get("blocked_actions"),
                       "exec_errors": summary.get("exec_errors"), "grade_error": grade_error})
        save_run_record(results_dir, record)
        return 0
    finally:
        if watcher:
            watcher.finish("graded" if os.path.isfile(os.path.join(results_dir, "result.json")) else "stopped")
        desktop.close()
        if watcher:
            time.sleep(3)  # let an open page fetch the final state before the server goes
            watcher.stop()
            print(f"Replay: python other_agents/watch.py {os.path.relpath(results_dir, REPO_ROOT)}", flush=True)


def start_watcher(args: argparse.Namespace, results_dir: str) -> Watcher | None:
    """The live page (watch.py), if --watch. A port in use (another run's page) falls back to a free one."""
    if args.watch is None:
        return None
    title = f"{args.agent} · task {args.task_id} · {args.tag}"
    try:
        watcher = Watcher(results_dir, port=args.watch, host=args.watch_host, title=title)
    except OSError:
        watcher = Watcher(results_dir, port=0, host=args.watch_host, title=title)
    watcher.status = "starting"
    watcher.start()
    print(f"Watch: {watcher.url}", flush=True)
    return watcher


def main() -> None:
    sys.exit(run(parse_args()))


if __name__ == "__main__":
    main()
