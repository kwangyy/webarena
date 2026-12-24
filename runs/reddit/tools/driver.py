#!/usr/bin/env python3
"""Resumable chunk driver for the reddit benchmark (same protocol as other_agents/run_site_passes.sh).

Six combinations, two passes each; each pass = reset site, readers 3 at a time, then writers one at a time.
All state is read from disk (result.json files plus marker files in /root/rd_driver/state), so a chunk can stop
at any point between tasks and the next chunk carries on.

One chunk: start tasks for LAUNCH_WINDOW seconds, then wait for those running to finish, then exit.
  - a task that crashed at startup (Chrome exited before the agent ran) is moved aside and rerun
  - a reader cut off by a machine restart is moved aside and rerun
  - a writer cut off by a machine restart leaves the site half-changed: the pass's writers are moved aside,
    the site is reset, and the pass's writers run again from the first (readers are kept: they ran on a fresh site)
  - 5 runs in a row that stop with "no model call succeeded": write state/STOP and exit 3
Exit 0: chunk done (more to do). Exit 10: everything done. Exit 3: stopped, model down. Exit 4: reset failed.
Exit 6: a writer was cut off; waiting for approval (state/redo_ok_<agent>_<setting>_<pass>) before redoing the pass.
"""
from __future__ import annotations

import fcntl
import json
import os
import shutil
import subprocess
import sys
import time

REPO = os.path.expanduser("~/webarena")
R = os.path.join(REPO, "results", "other_agents")
HOME = "/root/rd_driver"
STATE = os.path.join(HOME, "state")
ASIDE = os.path.join(HOME, "set_aside")
LOG = os.path.join(HOME, "driver.log")
PY = os.path.join(REPO, "webarena", ".venv", "bin", "python")
RUN_TASK = os.path.join(REPO, "other_agents", "run_task.py")
LAUNCH_WINDOW = int(os.environ.get("LAUNCH_WINDOW", 35 * 60))
COMBOS = [("agent_s3", "noskills"), ("os_symphony", "noskills"), ("vlaa_gui", "noskills"),
          ("agent_s3", "skills"), ("os_symphony", "skills"), ("vlaa_gui", "skills")]
_CF = os.path.join(HOME, "combos.txt")
if os.path.exists(_CF):
    _keep = {tuple(l.strip().split(":")) for l in open(_CF) if l.strip() and not l.startswith("#")}
    COMBOS = [c for c in COMBOS if c in _keep]
READERS = [int(x) for line in open(os.path.join(R, "reddit_readers.txt")) if not line.startswith("#") for x in line.split()]
WRITERS = [int(x) for line in open(os.path.join(R, "reddit_writers.txt")) if not line.startswith("#") for x in line.split()]
MAX_FAILED_TRIES = 3  # the user's rule: this many steps in a row without a usable action end the run with score 0
FAILED_TRIES = f"ended: {MAX_FAILED_TRIES} failed tries in a row"
MODEL_DOWN = "stopped early: no model call succeeded"
# Run claims: a run in flight is published as a "running" row (machine + start time) so other machines avoid it.
MACHINE = "cloud-4"
RUNNING = os.path.join(HOME, "state", "running.json")


def _claims() -> dict:
    try:
        return json.load(open(RUNNING))
    except (OSError, ValueError):
        return {}


def _save_claims(c: dict) -> None:
    tmp = RUNNING + ".tmp"
    json.dump(c, open(tmp, "w"), indent=0)
    os.replace(tmp, RUNNING)


def publish_async() -> None:
    # publish.py takes a lock, so overlapping calls run one after another.
    subprocess.Popen([sys.executable, os.path.join(HOME, "publish.py")], start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=open(os.path.join(HOME, "publish_async.log"), "a"),
                     stderr=subprocess.STDOUT)


def claim(agent: str, task: int, t: str) -> None:
    c = _claims()
    c[f"{agent}/{task}_{t}"] = {"machine": MACHINE, "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    _save_claims(c)
    publish_async()


def unclaim(agent: str, task: int, t: str) -> None:
    c = _claims()
    c.pop(f"{agent}/{task}_{t}", None)
    _save_claims(c)
    publish_async()


def log(msg: str) -> None:
    line = f"{time.strftime('%F %T', time.gmtime())} {msg}"
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def tag(setting: str, p: str, kind: str) -> str:
    return f"rd_{setting}_{p}_{kind}"


def tdir(agent: str, task: int, t: str) -> str:
    return os.path.join(R, agent, f"{task}_{t}")


def has_result(agent: str, task: int, t: str) -> bool:
    return os.path.isfile(os.path.join(tdir(agent, task, t), "result.json"))


def gave_up(agent: str, task: int, t: str) -> bool:
    return os.path.exists(os.path.join(STATE, f"gaveup_{agent}_{task}_{t}"))


def done(agent: str, task: int, t: str) -> bool:
    return has_result(agent, task, t) or gave_up(agent, task, t)


def chrome_crash(agent: str, task: int, t: str) -> bool:
    p = os.path.join(R, agent, f"_parallel_logs_{t}", f"{task}.log")
    return os.path.isfile(p) and "Chromium exited at startup" in open(p, errors="replace").read()


def set_aside(agent: str, task: int, t: str, why: str) -> None:
    src = tdir(agent, task, t)
    if os.path.isdir(src):
        dst = os.path.join(ASIDE, f"{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}_{why}_{agent}_{task}_{t}")
        shutil.move(src, dst)


def sh(cmd: str, timeout: int = 1800) -> tuple[int, str]:
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


def ensure_docker() -> None:
    # Cloud container: no service manager. Start dockerd with sudo if it is not answering; a container restart
    # leaves a stale pid file behind, which makes dockerd refuse to start.
    if sh("sudo docker info >/dev/null 2>&1")[0] == 0:
        return
    sh("sudo rm -f /var/run/docker.pid /var/run/docker/containerd/containerd.pid")
    subprocess.Popen("sudo dockerd > /root/rd_driver/dockerd.log 2>&1", shell=True, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        if sh("sudo docker info >/dev/null 2>&1")[0] == 0:
            log("started dockerd")
            return
        time.sleep(5)
    log("docker not available (dockerd did not start)")
    sys.exit(4)


def site_up(wait: int = 600) -> bool:
    for _ in range(wait // 5):
        code, out = sh("curl -s -o /dev/null -w '%{http_code}' http://localhost:9999/", 30)
        if out.strip() == "200":
            return True
        time.sleep(5)
    return False


def reset_site(marker: str) -> None:
    log("resetting reddit")
    code, out = sh(f"bash {HOME}/reset_site.sh")
    last = out.strip().splitlines()[-1] if out.strip() else ""
    if code != 0 or last != "reddit from here: http 200":
        log(f"RESET FAILED: {last}")
        sys.exit(4)
    open(marker, "w").write(time.strftime("%F %T", time.gmtime()) + "\n")
    log("reset ok")


def start_existing_site() -> None:
    sh("docker start forum >/dev/null 2>&1")
    if not site_up():
        log("site did not come back after docker start")
        sys.exit(4)


def model_down_count(delta_status: str | None = None) -> int:
    p = os.path.join(STATE, "model_down_streak")
    n = int(open(p).read()) if os.path.exists(p) else 0
    if delta_status is not None:
        n = n + 1 if delta_status == MODEL_DOWN else 0
        open(p, "w").write(str(n))
    return n


USAGE = os.path.join(HOME, "usage")
USAGE_HOOK = os.path.join(HOME, "usage_hook")


def usage_log(agent: str, task: int, t: str) -> str:
    return os.path.join(USAGE, agent, f"{task}_{t}.jsonl")


def usage_env(agent: str, task: int, t: str) -> dict:
    """The run's environment: usage_hook/sitecustomize.py logs each model call to the run's own file."""
    p = usage_log(agent, task, t)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p):  # an earlier try of this run
        os.replace(p, f"{p}.{time.strftime('%Y%m%dT%H%M%S', time.gmtime())}")
    old = os.environ.get("PYTHONPATH")
    return {**os.environ, "SA_USAGE_LOG": p, "SA_MAX_FAILED_TRIES": str(MAX_FAILED_TRIES), "PYTHONPATH": USAGE_HOOK + (os.pathsep + old if old else "")}


def add_usage(agent: str, task: int, t: str) -> None:
    """Add a "usage" block (calls, failed calls, tokens, cost; per agent:<model> / grader:<model>) to result.json."""
    try:
        rp = os.path.join(tdir(agent, task, t), "result.json")
        d = json.load(open(rp))
        lp = usage_log(agent, task, t)
        rows = [json.loads(x) for x in open(lp)] if os.path.exists(lp) else []
        grader = "openai/gpt-4.1"
        tokens = ("prompt_tokens", "completion_tokens", "cached_tokens", "reasoning_tokens")

        def total(rs: list) -> dict:
            out = {"calls": len(rs), "failed_calls": sum(not x["ok"] for x in rs),
                   "calls_without_cost": sum(x["ok"] and x.get("cost") is None for x in rs)}
            out.update({k: sum(x.get(k) or 0 for x in rs) for k in tokens})
            out["cost"] = round(sum(x.get("cost") or 0 for x in rs), 6)
            return out

        by: dict[str, list] = {}
        for x in rows:
            by.setdefault(("grader:" if x["model"] == grader else "agent:") + x["model"], []).append(x)
        d["usage"] = {**total(rows), "by_model": {k: total(v) for k, v in sorted(by.items())}}
        json.dump(d, open(rp + ".tmp", "w"), indent=2, ensure_ascii=False)
        os.replace(rp + ".tmp", rp)
    except Exception as e:  # noqa: BLE001 - usage logging must never stop the driver
        log(f"usage block not written for {agent} {t} task {task}: {e!r}")


def apply_failed_tries(agent: str, task: int, t: str) -> None:
    """A run the hook ended on MAX_FAILED_TRIES failed tries in a row: score 0, with a status that says so."""
    rp = os.path.join(tdir(agent, task, t), "result.json")
    if not os.path.exists(os.path.join(tdir(agent, task, t), "failed_tries.json")):
        return
    d = json.load(open(rp))
    if d.get("agent_status") == FAILED_TRIES:
        return
    d.update({"score_before_rule": d.get("score"), "score": 0.0, "agent_status": FAILED_TRIES,
              "ended_by": "failed_tries"})
    json.dump(d, open(rp + ".tmp", "w"), indent=2, ensure_ascii=False)
    os.replace(rp + ".tmp", rp)


def launch(agent: str, task: int, t: str, opts: list[str]) -> subprocess.Popen:
    log_dir = os.path.join(R, agent, f"_parallel_logs_{t}")
    os.makedirs(log_dir, exist_ok=True)
    f = open(os.path.join(log_dir, f"{task}.log"), "w")
    log(f"start {agent} {t} task {task}")
    claim(agent, task, t)
    return subprocess.Popen([PY, RUN_TASK, str(task), "--agent", agent, "--tag", t, *opts],
                            cwd=REPO, stdout=f, stderr=subprocess.STDOUT, env=usage_env(agent, task, t))


def finished(agent: str, task: int, t: str, tries: dict, writer: bool = False) -> str:
    """After a run ends: 'ok', 'retry' or 'gaveup'."""
    if has_result(agent, task, t):
        apply_failed_tries(agent, task, t)
        add_usage(agent, task, t)  # before the publish that unclaim starts
    unclaim(agent, task, t)
    if has_result(agent, task, t):
        st = json.load(open(os.path.join(tdir(agent, task, t), "result.json"))).get("agent_status")
        sc = json.load(open(os.path.join(tdir(agent, task, t), "result.json"))).get("score")
        log(f"done  {agent} {t} task {task}: score={sc} status={st}")
        model_down_count(st)
        return "ok"
    why = "chrome_crash" if chrome_crash(agent, task, t) else "no_result"
    tries[task] = tries.get(task, 0) + 1
    set_aside(agent, task, t, why)
    if tries[task] <= 2 and not (writer and why == "no_result"):  # a writer that ran may have changed the site
        log(f"retry {agent} {t} task {task} ({why}, try {tries[task]})")
        return "retry"
    open(os.path.join(STATE, f"gaveup_{agent}_{task}_{t}"), "w").write(why + "\n")
    log(f"GAVE UP {agent} {t} task {task} ({why})")
    return "gaveup"


def main() -> None:
    os.makedirs(STATE, exist_ok=True)
    os.makedirs(ASIDE, exist_ok=True)
    lock = open(os.path.join(HOME, "driver.lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another driver is running", flush=True)
        sys.exit(5)
    if os.path.exists(os.path.join(STATE, "STOP")):
        print("STOP file present: model was down; remove state/STOP to continue", flush=True)
        sys.exit(3)
    deadline = time.time() + LAUNCH_WINDOW
    stale = _claims()
    if stale:  # only one driver runs here, so a claim left at chunk start is from a crash or container restart
        log(f"cleared stale run claims: {', '.join(sorted(stale))}")
        _save_claims({})
        publish_async()
    ensure_docker()
    log(f"chunk start (launch window {LAUNCH_WINDOW}s)")
    site_ready = False

    for agent, setting in COMBOS:
        opts = ["--skills-dir", "jiuwen_skills"] if setting == "skills" else []
        for p in ("a", "b"):
            rt, wt = tag(setting, p, "r"), tag(setting, p, "w")
            if all(done(agent, t, rt) for t in READERS) and all(done(agent, t, wt) for t in WRITERS):
                continue
            if time.time() >= deadline:
                log("chunk end (window over)")
                return
            marker = os.path.join(STATE, f"reset_{agent}_{setting}_{p}")
            # A writer cut off without a result (not a startup crash) means the site is half-changed.
            dirty = [t for t in WRITERS if os.path.isdir(tdir(agent, t, wt)) and not has_result(agent, t, wt)
                     and not chrome_crash(agent, t, wt)]
            if dirty:
                ok = os.path.join(STATE, f"redo_ok_{agent}_{setting}_{p}")
                if not os.path.exists(ok):  # the user wants to be asked before a pass is redone
                    log(f"writer(s) {dirty} cut off in {agent} {setting} pass {p}: waiting for approval "
                        f"(touch {ok} to redo this pass's writers from a reset)")
                    sys.exit(6)
                os.remove(ok)
                log(f"writer(s) {dirty} cut off in {agent} {setting} pass {p}: redo this pass's writers from a reset")
                for t in WRITERS:
                    set_aside(agent, t, wt, "pass_redo")
                    g = os.path.join(STATE, f"gaveup_{agent}_{t}_{wt}")
                    if os.path.exists(g):
                        os.remove(g)
                if os.path.exists(marker):
                    os.remove(marker)
            for t in WRITERS:  # startup crashes only: safe to rerun
                if os.path.isdir(tdir(agent, t, wt)) and not has_result(agent, t, wt):
                    set_aside(agent, t, wt, "chrome_crash")
            for t in READERS:
                if os.path.isdir(tdir(agent, t, rt)) and not has_result(agent, t, rt):
                    set_aside(agent, t, rt, "cut_off")
            if not os.path.exists(marker):
                log(f"=== {agent} {setting} pass {p}: start")
                reset_site(marker)
            elif not site_ready:
                start_existing_site()
            site_ready = True

            # Readers, 3 at a time.
            todo = [t for t in READERS if not done(agent, t, rt)]
            running: dict[int, subprocess.Popen] = {}
            tries: dict[int, int] = {}
            while todo or running:
                while todo and len(running) < 3 and time.time() < deadline:
                    t = todo.pop(0)
                    running[t] = launch(agent, t, rt, opts)
                    time.sleep(5)  # stagger browser start-ups
                for t, proc in list(running.items()):
                    if proc.poll() is not None:
                        del running[t]
                        if finished(agent, t, rt, tries) == "retry":
                            todo.insert(0, t)
                if model_down_count() >= 5:
                    for proc in running.values():
                        proc.wait()
                    open(os.path.join(STATE, "STOP"), "w").write("model down\n")
                    log("STOP: 5 runs in a row could not reach the model")
                    sys.exit(3)
                if not running and (not todo or time.time() >= deadline):
                    break
                time.sleep(5)
            if not all(done(agent, t, rt) for t in READERS):
                log("chunk end (window over, readers left)")
                return

            # Writers, one at a time.
            tries = {}
            todo = [t for t in WRITERS if not done(agent, t, wt)]
            while todo and time.time() < deadline:
                t = todo.pop(0)
                proc = launch(agent, t, wt, opts)
                proc.wait()
                if finished(agent, t, wt, tries, writer=True) == "retry":
                    todo.insert(0, t)
                if model_down_count() >= 5:
                    open(os.path.join(STATE, "STOP"), "w").write("model down\n")
                    log("STOP: 5 runs in a row could not reach the model")
                    sys.exit(3)
            if not all(done(agent, t, wt) for t in WRITERS):
                log("chunk end (window over, writers left)")
                return
            log(f"=== {agent} {setting} pass {p}: done")
    open(os.path.join(STATE, "ALL_DONE"), "w").write(time.strftime("%F %T", time.gmtime()) + "\n")
    log("ALL DONE")
    sys.exit(10)


if __name__ == "__main__":
    main()
