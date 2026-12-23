#!/usr/bin/env python3
"""Publish benchmark progress to the other-agents-runs branch (worktree /home/femi/runs_branch3, branch other-agents-runs-3).

Writes under runs/shopping_admin/:
  RESULTS.md        score tables (report.py)
  results.jsonl     one compact line per finished run
  driver.log        the chunk driver's log
  notes/            per-chunk notes (written by the chunk subagent into /home/femi/sa_driver/notes/)
  logs/<ts>.tgz     text logs of the runs finished since the last publish (no screenshots, no auth cookies)
  tools/            driver.py, report.py, publish.py, chunk.sh
Refuses to commit if anything looks like an API key. Exit 0 = pushed (or nothing new), 1 = refused/failed.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time

R = os.path.expanduser("~/webarena/results/other_agents")
HOME = "/home/femi/sa_driver"
GCM = "/mnt/d/Git/mingw64/bin/git-credential-manager.exe"  # Windows Git Credential Manager (WSL has no helper)
WT = "/home/femi/runs_branch3"  # this PC publishes agent_s3 skills to its own orphan branch (2026-12-23)
OUT = os.path.join(WT, "runs", "shopping_admin")
PUBLISHED = os.path.join(HOME, "state", "published.txt")
KEY = re.compile(rb"sk-or-v1-[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{32,}|Bearer\s+[A-Za-z0-9._-]{20,}")
RUN_FILES = ("result.json", "trajectory.jsonl", "agent.log", "instruction_full.txt")
MACHINE = "wsl-pc"
ATTRIBUTION = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n")


def run(cmd, cwd=WT):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def has_key(data: bytes) -> bool:
    return bool(KEY.search(data))


def main() -> int:
    import fcntl
    lock = open(os.path.join(HOME, "state", "publish.lock"), "w")
    fcntl.flock(lock, fcntl.LOCK_EX)  # claims_watch.py publishes at each run start and end
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    os.makedirs(os.path.join(OUT, "logs"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "notes"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "tools"), exist_ok=True)

    # Compact results.
    rows = []
    for f in sorted(glob.glob(f"{R}/*/*_sa_*/result.json")):
        agent, name = f.split("/")[-3], f.split("/")[-2]
        task, tag = name.split("_", 1)
        _, setting, p, kind = tag.split("_")
        d = json.load(open(f))
        rows.append({"agent": agent, "setting": setting, "pass": p, "kind": {"r": "reader", "w": "writer"}[kind],
                     "task_id": int(task), "score": d.get("score"), "status": d.get("agent_status"),
                     "ended_by": d.get("ended_by"), "answer": d.get("answer"), "steps": d.get("steps"),
                     "agent_seconds": d.get("agent_seconds"), "eval_types": d.get("eval_types"),
                     "grade_error": d.get("grade_error"), "machine": MACHINE})
    # Runs in flight on this machine (claims, same format as cloud-2), so other machines can avoid them.
    try:
        claims = json.load(open(os.path.join(HOME, "state", "running.json")))
    except (OSError, ValueError):
        claims = {}
    for key, c in sorted(claims.items()):
        agent, name = key.split("/")
        task, tag = name.split("_", 1)
        _, setting, p, kind = tag.split("_")
        rows.append({"agent": agent, "setting": setting, "pass": p, "kind": {"r": "reader", "w": "writer"}[kind],
                     "task_id": int(task), "score": None, "status": "running",
                     "machine": c.get("machine", MACHINE), "started_at": c.get("started_at")})
    with open(os.path.join(OUT, "results.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, os.path.join(HOME, "report.py"), os.path.join(OUT, "RESULTS.md")],
                   capture_output=True, check=True)
    shutil.copy(os.path.join(HOME, "driver.log"), os.path.join(OUT, "driver.log"))
    for n in glob.glob(os.path.join(HOME, "notes", "*.md")):
        shutil.copy(n, os.path.join(OUT, "notes", os.path.basename(n)))
    for t in ("driver.py", "report.py", "publish.py", "chunk.sh", "SUBAGENT_PROMPT.md"):
        if os.path.exists(os.path.join(HOME, t)):
            shutil.copy(os.path.join(HOME, t), os.path.join(OUT, "tools", t))

    # Logs of the runs finished since the last publish.
    done = set(open(PUBLISHED).read().split()) if os.path.exists(PUBLISHED) else set()
    new = [os.path.dirname(f) for f in sorted(glob.glob(f"{R}/*/*_sa_*/result.json"))
           if os.path.relpath(os.path.dirname(f), R) not in done]
    members = []
    for d in new:
        rel = os.path.relpath(d, R)
        agent, name = rel.split("/")
        task, tag = name.split("_", 1)
        for fn in RUN_FILES:
            p = os.path.join(d, fn)
            if os.path.isfile(p):
                members.append((p, f"{rel}/{fn}"))
        plog = os.path.join(R, agent, f"_parallel_logs_{tag}", f"{task}.log")
        if os.path.isfile(plog):
            members.append((plog, f"{rel}/run_task.log"))
    for p, _ in members:
        if has_key(open(p, "rb").read()):
            print(f"REFUSED: key-like text in {p}")
            return 1
    if members:
        with tarfile.open(os.path.join(OUT, "logs", f"{stamp}.tgz"), "w:gz") as tar:
            for p, arc in members:
                tar.add(p, arcname=arc)

    # Check every file that would be committed.
    run(["git", "add", "-A", "runs"])
    staged = run(["git", "diff", "--cached", "--name-only"]).stdout.split()
    for name in staged:
        path = os.path.join(WT, name)
        if name.endswith(".tgz"):
            with tarfile.open(path) as tar:
                bad = any(has_key(tar.extractfile(m).read()) for m in tar.getmembers() if m.isfile())
        else:
            bad = os.path.isfile(path) and has_key(open(path, "rb").read())
        if bad or os.path.basename(name) == ".env":
            run(["git", "reset", "-q"])
            print(f"REFUSED: {name}")
            return 1
    if not staged:
        print("nothing new to publish")
        return 0
    n_running = sum(1 for r in rows if r["status"] == "running")
    n_runs = len(rows) - n_running
    msg = f"shopping_admin runs: {n_runs} finished runs ({len(new)} new), {n_running} running" + ATTRIBUTION
    c = run(["git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m", msg])  # same author as the earlier commits on this branch
    if c.returncode != 0:
        print("commit failed:", c.stderr.strip())
        return 1
    for attempt in range(4):
        p = subprocess.run(["git", "-c", "credential.helper=", "-c", "credential.helper=" + GCM, "push", "-q", "-u", "origin", "other-agents-runs-3"],
                           cwd=WT, capture_output=True, text=True, timeout=120, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        if p.returncode == 0:
            break
        time.sleep(2 ** (attempt + 1))
    else:
        print("push failed:", p.stderr.strip()[-300:])
        return 1
    with open(PUBLISHED, "a") as f:
        for d in new:
            f.write(os.path.relpath(d, R) + "\n")
    print(f"pushed: {n_runs} runs, {len(new)} new, {n_running} running, {len(staged)} files changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
