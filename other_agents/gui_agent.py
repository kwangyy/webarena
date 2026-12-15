#!/usr/bin/env python3
"""The agent process: one screenshot agent on one WebArena task.

Started by other_agents/run_task.py with the agent's own venv, on the task's X
display (DISPLAY). It never touches WebArena's code or graders, nor the
browser's debugging port (only to note the front tab's URL in the
trajectory). It runs the loop of the agents' own OSWorld runners
(lib_run_single.run_single_example):

    screenshot -> agent.predict -> run the pyautogui code -> wait -> again

until the agent calls done() or fail(), or the step limit. done(answer=...)
is WebArena's ``stop [answer]``; fail() is the answer N/A. Both are written to
``answer.json``, which the parent grades.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import time
import traceback
import urllib.request
from typing import Any

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(REPO_ROOT, ".env"))

from other_agents import action_guard  # noqa: E402
from other_agents.model_guard import ModelUnavailable, install as guard_model_calls  # noqa: E402
from other_agents.protocol import ANSWER_FILE, EXIT_MODEL_UNAVAILABLE, EXIT_NO_ANSWER, SUMMARY_FILE  # noqa: E402
from other_agents.prompt import build_instruction  # noqa: E402

MARKERS = {"DONE", "FAIL", "WAIT", "NEXT"}
WAIT_SECONDS = 5.0  # what VLAA-GUI's run_agent waits on WAIT


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser()
    p.add_argument("--agent", required=True)
    p.add_argument("--task-id", required=True)
    p.add_argument("--instruction-file", required=True)
    p.add_argument("--results-dir", required=True)
    p.add_argument("--max-steps", type=int, default=100)
    p.add_argument("--screen-size", default="1920x1080")
    p.add_argument("--sleep-after", type=float, default=1.0)
    p.add_argument("--cdp-url", default="")
    p.add_argument("--start-url", action="append", default=[])
    p.add_argument("--skills-dir", default="")
    p.add_argument("--max-failed-calls", type=int, default=10)
    return p.parse_args(argv)


def marker(code: str) -> str | None:
    """DONE / FAIL / WAIT / NEXT when the action is one of the agents' markers, else None (pyautogui code)."""
    text = (code or "").strip()
    return text if text in MARKERS else None


def screenshot_png() -> bytes:
    from PIL import ImageGrab

    image = ImageGrab.grab(xdisplay=os.environ["DISPLAY"])
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def front_tab_url(cdp_url: str) -> str | None:
    """The most recently activated tab's URL, from DevTools' /json/list (read-only)."""
    if not cdp_url:
        return None
    try:
        with urllib.request.urlopen(cdp_url.rstrip("/") + "/json/list", timeout=5) as resp:
            targets = json.load(resp)
    except Exception:  # noqa: BLE001 - a URL in the log is a nicety, never a failed step
        return None
    return next((t.get("url") for t in targets if t.get("type") == "page"), None)


def loggable(value: Any, limit: int = 20000) -> Any:
    """``value`` with images and other bytes replaced by their size, and long strings cut, for the JSON log."""
    if isinstance(value, (bytes, bytearray)):
        return f"<{len(value)} bytes>"
    if isinstance(value, str):
        return value if len(value) <= limit else value[:limit] + f"... <{len(value) - limit} more chars>"
    if isinstance(value, dict):
        return {str(k): loggable(v, limit) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [loggable(v, limit) for v in value]
    if value is None or isinstance(value, (int, float, bool)):
        return value
    return loggable(str(value), limit)


def write_json(path: str, data: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def run(args: argparse.Namespace) -> int:
    from other_agents.adapters import Models, build
    from other_agents.desktop import parse_screen_size

    import pyautogui  # needs DISPLAY
    import pyperclip

    pyautogui.FAILSAFE = False  # a click in a screen corner is a click, not an abort
    modules = {"pyautogui": pyautogui, "time": time, "pyperclip": pyperclip}

    with open(args.instruction_file, encoding="utf-8") as f:
        intent = f.read().strip()
    instruction = build_instruction(intent, args.start_url, args.skills_dir)
    with open(os.path.join(args.results_dir, "instruction_full.txt"), "w", encoding="utf-8") as f:
        f.write(instruction)
    shots = os.path.join(args.results_dir, "screenshots")
    os.makedirs(shots, exist_ok=True)

    screen = parse_screen_size(args.screen_size)
    if args.agent == "scripted":  # no model: placeholders, unused
        models = Models("scripted", "", "", "", "", "", 0, 0)
    else:
        models = Models.from_env()
        guard_model_calls(args.max_failed_calls)
    print(f"Agent {args.agent}: model={models.model}, grounding={models.ground_model} "
          f"({models.grounding_width}x{models.grounding_height}), screen={screen}, display={os.environ.get('DISPLAY')}, "
          f"max_steps={args.max_steps}", flush=True)
    adapter = build(args.agent, models, screen, args.results_dir)

    summary: dict[str, Any] = {"agent": args.agent, "steps": 0, "blocked_actions": 0, "exec_errors": 0,
                               "ended_by": "step_limit"}
    answer: str | None = None
    stopped_early = False
    trajectory = open(os.path.join(args.results_dir, "trajectory.jsonl"), "a", encoding="utf-8")
    try:
        for step in range(1, args.max_steps + 1):
            png = screenshot_png()
            with open(os.path.join(shots, f"step_{step}.png"), "wb") as f:
                f.write(png)
            entry: dict[str, Any] = {"step": step, "url": front_tab_url(args.cdp_url), "screenshot": f"step_{step}.png"}
            started = time.monotonic()
            info, code = adapter.predict(instruction, png, step == args.max_steps)
            entry.update({"predict_seconds": round(time.monotonic() - started, 1), "code": code, "info": loggable(info)})
            summary["steps"] = step
            kind = marker(code)
            entry["kind"] = (kind or "action").lower()
            print(f"Step {step}: {entry['kind']} {'' if kind else code!r}", flush=True)
            if kind == "DONE":
                answer = adapter.answer or ""
                summary["ended_by"] = "done"
            elif kind == "FAIL":
                answer = "N/A"  # WebArena's answer for an unachievable task
                summary["ended_by"] = "fail"
            elif kind == "WAIT":
                time.sleep(WAIT_SECONDS)
            elif kind is None:
                try:
                    action_guard.run(action_guard.normalize(code), modules)
                except action_guard.BlockedAction as exc:
                    summary["blocked_actions"] += 1
                    entry["blocked"] = str(exc)
                    print(f"  blocked: {exc}", flush=True)
                except Exception as exc:  # noqa: BLE001 - a failed action is the agent's to notice on screen
                    summary["exec_errors"] += 1
                    entry["exec_error"] = repr(exc)
                    print(f"  action raised: {exc!r}", flush=True)
                time.sleep(args.sleep_after)
            trajectory.write(json.dumps(entry, ensure_ascii=False) + "\n")
            trajectory.flush()
            if answer is not None:
                break
    except ModelUnavailable as exc:
        stopped_early = True
        summary["ended_by"] = "model_unavailable"
        summary["error"] = str(exc)
        print(f"Stopped early: {exc}", flush=True)
    except Exception:
        summary["ended_by"] = "error"
        summary["error"] = traceback.format_exc()
        raise
    finally:
        trajectory.close()
        if answer is not None:
            write_json(os.path.join(args.results_dir, ANSWER_FILE),
                       {"answer": answer, "by": summary["ended_by"], "steps": summary["steps"],
                        "blocked_actions": summary["blocked_actions"]})
        write_json(os.path.join(args.results_dir, SUMMARY_FILE), summary)
    print(f"Ended by {summary['ended_by']} after {summary['steps']} step(s); answer: {answer!r}", flush=True)
    if stopped_early:
        return EXIT_MODEL_UNAVAILABLE
    return 0 if answer is not None else EXIT_NO_ANSWER


def main() -> None:
    sys.exit(run(parse_args()))


if __name__ == "__main__":
    main()
