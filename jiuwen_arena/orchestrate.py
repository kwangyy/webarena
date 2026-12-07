#!/usr/bin/env python3
"""Loop WebArena / VisualWebArena tasks through openJiuwen: prepare -> agent -> evaluate.

Standard library only; run it with any Python 3.9+. Each task gets a fresh
Chrome (fresh profile, own CDP port), so no state leaks between tasks except
what the agent wrote into the sites themselves (reset the sites after a full run).

    python orchestrate.py \
        --vwa-root ~/visualwebarena --vwa-python ~/venvs/vwa/bin/python \
        --jiuwen-python ~/venvs/jiuwen/bin/python \
        --configs ~/visualwebarena/config_files/vwa/test_classifieds \
        --start 0 --end 10 --results results/classifieds
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def launch_chrome(binary: str, port: int, headless: bool, width: int, height: int) -> tuple[subprocess.Popen, str]:
    profile = tempfile.mkdtemp(prefix="wa_chrome_")
    cmd = [
        binary,
        f"--remote-debugging-port={port}",
        f"--user-data-dir={profile}",
        f"--window-size={width},{height}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-features=Translate",
        "about:blank",
    ]
    if headless:
        cmd.insert(1, "--headless=new")
    if os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            urllib.request.urlopen(f"{url}/json/version", timeout=1).read()
            return proc, profile
        except Exception:
            time.sleep(0.2)
    proc.kill()
    raise RuntimeError("Chrome did not expose CDP in time")


def step(cmd: list[str], cwd: Path, log: Path, timeout: float) -> int:
    with log.open("a") as fh:
        fh.write(f"\n$ {' '.join(cmd)}\n")
        fh.flush()
        try:
            return subprocess.run(cmd, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            fh.write("[orchestrate] step timed out\n")
            return 124


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vwa-root", required=True, help="checkout of web-arena-x/visualwebarena (used for both datasets)")
    ap.add_argument("--vwa-python", required=True, help="python of the VWA virtualenv")
    ap.add_argument("--jiuwen-python", required=True, help="python of the openJiuwen virtualenv")
    ap.add_argument("--configs", required=True, help="folder of generated per-task json files, e.g. config_files/wa/test_webarena")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=None, help="exclusive")
    ap.add_argument("--ids", type=str, default="", help="comma-separated task ids (overrides start/end)")
    ap.add_argument("--results", required=True)
    ap.add_argument("--chrome", default=shutil.which("google-chrome") or shutil.which("chromium") or "google-chrome")
    ap.add_argument("--headed", action="store_true")
    ap.add_argument("--viewport", default="1280,720")
    ap.add_argument("--vision", action="store_true", help="pass --vision to the agent (x/y mouse tools)")
    ap.add_argument("--agent", choices=["browser", "deep"], default="browser",
                    help="browser: openJiuwen browser sub-agent (WebArena); deep: DeepAgent + screenshots (VisualWebArena)")
    ap.add_argument("--agent-timeout", type=float, default=1200)
    args = ap.parse_args()

    vwa_root = Path(args.vwa_root).expanduser().resolve()
    cfg_dir = Path(args.configs).expanduser().resolve()
    results = Path(args.results).expanduser().resolve()
    results.mkdir(parents=True, exist_ok=True)
    width, height = (int(x) for x in args.viewport.split(","))

    if args.ids:
        ids = [int(x) for x in args.ids.split(",") if x.strip()]
    else:
        all_ids = sorted(int(p.stem) for p in cfg_dir.glob("*.json") if p.stem.isdigit())
        ids = [i for i in all_ids if i >= args.start and (args.end is None or i < args.end)]

    summary_path = results / "summary.jsonl"
    done = set()
    if summary_path.exists():
        done = {json.loads(l)["task_id"] for l in summary_path.read_text().splitlines() if l.strip()}

    env = dict(os.environ, VWA_ROOT=str(vwa_root))
    for tid in ids:
        if tid in done:
            continue
        config = cfg_dir / f"{tid}.json"
        tdir = results / str(tid)
        tdir.mkdir(exist_ok=True)
        log = tdir / "run.log"
        port = free_port()
        cdp = f"http://127.0.0.1:{port}"
        chrome, profile = launch_chrome(args.chrome, port, not args.headed, width, height)
        record = {"task_id": tid, "score": 0.0, "stage": "prepare"}
        try:
            rc = step([args.vwa_python, str(HERE / "task_env.py"), "prepare", "--config", str(config), "--cdp", cdp, "--out", str(tdir)], vwa_root, log, 600)
            if rc != 0:
                raise RuntimeError(f"prepare failed ({rc})")
            record["stage"] = "agent"
            agent_cmd = [args.jiuwen_python, str(HERE / "run_agent.py"), "--task", str(tdir / "agent_task.json"), "--cdp", cdp, "--out", str(tdir / "agent_result.json"), "--timeout", str(args.agent_timeout), "--agent", args.agent]
            if args.vision:
                agent_cmd.append("--vision")
            step(agent_cmd, tdir, log, args.agent_timeout + 120)
            if not (tdir / "agent_result.json").exists():
                (tdir / "agent_result.json").write_text(json.dumps({"task_id": tid, "answer": "", "error": "agent produced no result"}))
            record["stage"] = "evaluate"
            rc = step([args.vwa_python, str(HERE / "task_env.py"), "evaluate", "--config", str(config), "--cdp", cdp, "--result", str(tdir / "agent_result.json")], vwa_root, log, 900)
            if rc != 0:
                raise RuntimeError(f"evaluate failed ({rc})")
            record.update(json.loads((tdir / "score.json").read_text()), stage="done")
        except Exception as exc:
            record["error"] = str(exc)
        finally:
            chrome.terminate()
            try:
                chrome.wait(10)
            except subprocess.TimeoutExpired:
                chrome.kill()
            shutil.rmtree(profile, ignore_errors=True)
        with summary_path.open("a") as fh:
            fh.write(json.dumps(record) + "\n")
        print(f"[{tid}] score={record['score']} stage={record['stage']} {record.get('error', '')}", flush=True)

    rows = [json.loads(l) for l in summary_path.read_text().splitlines() if l.strip()]
    if rows:
        sr = sum(r["score"] for r in rows) / len(rows)
        print(f"\n{len(rows)} tasks, success rate {sr:.1%}")


if __name__ == "__main__":
    sys.exit(main())
