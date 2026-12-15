#!/usr/bin/env python3
"""A view-only web page of one run: the task's screen, live, and the agent's steps as they come.

Live, while a task runs (the page is served by run_task.py itself)::

    webarena/.venv/bin/python other_agents/run_task.py 27 --agent agent_s3 --tag try1 --watch
    # open http://127.0.0.1:8765  (on a remote server: ssh -L 8765:127.0.0.1:8765 <server>)

Replay of a finished run, from its results directory (any Python 3.9+, no packages)::

    python other_agents/watch.py results/other_agents/agent_s3/27_try1 [--port 8765]

The page only reads: the screen (grabbed from the task's X display, as the
agent's own screenshots are) and the files the run writes in its results
directory (trajectory.jsonl, screenshots/, answer.json, result.json,
agent.log). It never sends input to the display or the browser.
"""
from __future__ import annotations

import argparse
import html
import io
import json
import os
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Optional

DEFAULT_PORT = 8765
_SHOT_NAME = re.compile(r"step_\d+\.png")
_LOG_TAIL_LINES = 60


def _read_json(path: str) -> Optional[dict]:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _read_text(path: str) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def _read_steps(path: str) -> list[dict]:
    steps = []
    for line in _read_text(path).splitlines():
        try:
            steps.append(json.loads(line))
        except ValueError:  # the line being written right now
            continue
    return steps


class Watcher:
    """Serves the page for ``results_dir``; with ``display`` set, also that display's live screen."""

    def __init__(self, results_dir: str, port: int = DEFAULT_PORT, host: str = "127.0.0.1",
                 display: Optional[str] = None, title: str = "") -> None:
        self.results_dir = os.path.abspath(results_dir)
        self.display = display  # set to None when the display goes away; the page then shows the last screenshot
        self.title = title or os.path.basename(self.results_dir)
        self.status = "running" if display else "finished"
        self.server = ThreadingHTTPServer((host, port), self._handler())
        self.server.daemon_threads = True
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        host, port = self.server.server_address[:2]
        return f"http://{host}:{port}"

    def start(self) -> "Watcher":
        self._thread = threading.Thread(target=self.server.serve_forever, name="watch", daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def finish(self, status: str = "finished") -> None:
        """The display is going away: stop grabbing it, keep serving the files."""
        self.display = None
        self.status = status

    # ------------------------------------------------------------------ data

    def state(self) -> dict[str, Any]:
        d = self.results_dir
        config = _read_json(os.path.join(d, "config.json")) or {}
        log = _read_text(os.path.join(d, "agent.log")).splitlines()[-_LOG_TAIL_LINES:]
        return {
            "title": self.title,
            "status": self.status,
            "live": bool(self.display),
            "task": {"task_id": config.get("task_id"), "sites": config.get("sites"),
                     "intent": config.get("intent") or _read_text(os.path.join(d, "instruction.txt")).strip(),
                     "start_url": config.get("start_url")},
            "steps": _read_steps(os.path.join(d, "trajectory.jsonl")),
            "answer": _read_json(os.path.join(d, "answer.json")),
            "result": _read_json(os.path.join(d, "result.json")),
            "final_url": _read_text(os.path.join(d, "final_url.txt")).strip() or None,
            "log_tail": "\n".join(log),
        }

    def screen_jpeg(self) -> Optional[bytes]:
        display = self.display
        if not display:
            return None
        from PIL import ImageGrab  # only the live view needs Pillow (WebArena's venv has it)

        try:
            image = ImageGrab.grab(xdisplay=display)
        except OSError:  # the display just closed
            return None
        out = io.BytesIO()
        image.convert("RGB").save(out, format="JPEG", quality=70)
        return out.getvalue()

    # ------------------------------------------------------------------ HTTP

    def _handler(self):
        watcher = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                path = self.path.split("?", 1)[0]
                if path == "/":
                    page = PAGE.replace("__TITLE__", html.escape(watcher.title))
                    return self._send(200, "text/html; charset=utf-8", page.encode())
                if path == "/state":
                    body = json.dumps(watcher.state(), ensure_ascii=False).encode()
                    return self._send(200, "application/json; charset=utf-8", body)
                if path == "/screen.jpg":
                    jpeg = watcher.screen_jpeg()
                    return self._send(200, "image/jpeg", jpeg) if jpeg else self._send(404, "text/plain", b"no live screen")
                if path.startswith("/shot/") and _SHOT_NAME.fullmatch(path[len("/shot/"):]):
                    shot = os.path.join(watcher.results_dir, "screenshots", path[len("/shot/"):])
                    if os.path.isfile(shot):
                        with open(shot, "rb") as f:
                            return self._send(200, "image/png", f.read(), cache=True)
                return self._send(404, "text/plain", b"not found")

            def _send(self, code: int, ctype: str, body: bytes, cache: bool = False) -> None:
                try:
                    self.send_response(code)
                    self.send_header("Content-Type", ctype)
                    self.send_header("Content-Length", str(len(body)))
                    self.send_header("Cache-Control", "max-age=3600" if cache else "no-store")
                    self.end_headers()
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):  # the tab was closed mid-frame
                    pass

            def log_message(self, *args):  # keep the run's own output readable
                pass

        return Handler


def add_watch_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--watch", nargs="?", type=int, const=DEFAULT_PORT, default=None, metavar="PORT",
                   help=f"serve a live, view-only page of the screen and steps (default port {DEFAULT_PORT}; "
                        "0 = any free port)")
    p.add_argument("--watch-host", default="127.0.0.1",
                   help="address the page listens on (default 127.0.0.1; reach a server's with ssh -L)")


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root { --bg:#f6f6f4; --panel:#fff; --ink:#1d1d1b; --muted:#6b6b66; --line:#e2e2dd; --accent:#2f5fd0;
        --ok:#1f7a45; --bad:#b3261e; --warn:#9a6200; --code:#f1f1ee; }
@media (prefers-color-scheme: dark) {
  :root { --bg:#151514; --panel:#1e1e1c; --ink:#ececea; --muted:#9b9b95; --line:#33332f; --accent:#7aa2ff;
          --ok:#5cc98a; --bad:#ff8a80; --warn:#e0b050; --code:#262624; }
}
* { box-sizing:border-box; }
body { margin:0; font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif; background:var(--bg); color:var(--ink);
       height:100vh; display:grid; grid-template-rows:auto 1fr; }
header { display:flex; gap:12px; align-items:center; padding:10px 16px; border-bottom:1px solid var(--line);
         background:var(--panel); }
header h1 { font-size:15px; margin:0; font-weight:600; }
.badge { font-size:12px; padding:2px 8px; border-radius:999px; border:1px solid var(--line); color:var(--muted); }
.badge.live { color:var(--ok); border-color:var(--ok); }
.badge.live::before { content:"● "; }
.badge.good { color:var(--ok); border-color:var(--ok); }
.badge.bad { color:var(--bad); border-color:var(--bad); }
main { display:grid; grid-template-columns:minmax(0,1fr) 420px; min-height:0; }
#view { padding:14px; overflow:auto; display:flex; flex-direction:column; gap:8px; }
#view .caption { color:var(--muted); font-size:12px; display:flex; gap:10px; align-items:center; }
#view button { font:inherit; font-size:12px; padding:2px 10px; border:1px solid var(--line); border-radius:6px;
               background:var(--panel); color:var(--ink); cursor:pointer; }
#screen { width:100%; height:auto; border:1px solid var(--line); border-radius:6px; background:#000; display:block; }
#empty { color:var(--muted); padding:40px; text-align:center; border:1px dashed var(--line); border-radius:6px; }
aside { border-left:1px solid var(--line); background:var(--panel); overflow:auto; min-height:0; }
section { padding:12px 16px; border-bottom:1px solid var(--line); }
section h2 { font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted); margin:0 0 6px; font-weight:600; }
.intent { font-size:15px; }
.kv { color:var(--muted); font-size:12px; word-break:break-all; }
.step { padding:8px 16px; border-bottom:1px solid var(--line); cursor:pointer; }
.step:hover { background:var(--code); }
.step.sel { box-shadow:inset 3px 0 0 var(--accent); background:var(--code); }
.step .head { display:flex; gap:8px; align-items:baseline; font-size:13px; }
.step .n { font-weight:600; min-width:46px; }
.step .kind { font-size:11px; padding:0 6px; border-radius:4px; border:1px solid var(--line); color:var(--muted); }
.step .kind.done { color:var(--ok); border-color:var(--ok); }
.step .kind.fail { color:var(--bad); border-color:var(--bad); }
.step .t { margin-left:auto; color:var(--muted); font-size:12px; }
.step .url { color:var(--muted); font-size:12px; word-break:break-all; }
.flag { font-size:12px; margin-top:4px; }
.flag.blocked { color:var(--warn); }
.flag.error { color:var(--bad); }
pre { background:var(--code); padding:6px 8px; border-radius:4px; margin:4px 0 0; white-space:pre-wrap;
      word-break:break-word; font:12px/1.4 ui-monospace,"Cascadia Mono",Consolas,monospace; max-height:220px; overflow:auto; }
details summary { cursor:pointer; color:var(--muted); font-size:12px; margin-top:4px; }
#answer { font-size:15px; font-weight:600; }
</style>
</head>
<body>
<header>
  <h1 id="title">__TITLE__</h1>
  <span id="status" class="badge">loading</span>
  <span id="score" class="badge" hidden></span>
</header>
<main>
  <div id="view">
    <div class="caption"><span id="caption"></span><button id="follow" hidden>Back to live</button></div>
    <img id="screen" alt="screen" hidden>
    <div id="empty">Waiting for the first screen…</div>
  </div>
  <aside>
    <section><h2>Task</h2><div id="intent" class="intent"></div><div id="taskmeta" class="kv"></div></section>
    <section id="answerbox" hidden><h2>Answer</h2><div id="answer"></div><div id="answermeta" class="kv"></div></section>
    <section><h2>Steps</h2><div id="stepcount" class="kv"></div></section>
    <div id="steps"></div>
    <section><details><summary>Agent log (last lines)</summary><pre id="log"></pre></details></section>
  </aside>
</main>
<script>
const $ = (id) => document.getElementById(id);
let state = null, selected = null, live = false, frameBusy = false, lost = false;

function esc(s) { return String(s ?? "").replace(/[&<>"]/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c])); }

function showImage(src, caption) {
  const img = $("screen");
  img.onload = () => { img.hidden = false; $("empty").hidden = true; };
  img.src = src;
  $("caption").textContent = caption;
}

function nextFrame() {
  if (!live || selected !== null || frameBusy) return;
  frameBusy = true;
  const img = new Image();
  img.onload = () => { frameBusy = false; showImage(img.src, "Live screen"); setTimeout(nextFrame, 400); };
  img.onerror = () => { frameBusy = false; setTimeout(nextFrame, 1500); };
  img.src = "/screen.jpg?t=" + Date.now();
}

function showLatest() {
  const steps = state ? state.steps : [];
  if (steps.length) {
    const s = steps[steps.length - 1];
    showImage("/shot/" + s.screenshot, "Last screenshot the agent saw (step " + s.step + ")");
  }
}

function select(n) {
  selected = n;
  $("follow").hidden = false;
  $("follow").textContent = live ? "Back to live" : "Back to last step";
  const s = state.steps.find((x) => x.step === n);
  if (s) showImage("/shot/" + s.screenshot, "Step " + n + ": what the agent saw before acting");
  render();
}

$("follow").onclick = () => { selected = null; $("follow").hidden = true; live ? nextFrame() : showLatest(); render(); };

function infoText(info) {
  if (!info || typeof info !== "object") return "";
  const parts = [];
  for (const [k, v] of Object.entries(info)) {
    if (v === null || v === "" || (typeof v === "object" && !Object.keys(v).length)) continue;
    parts.push(k + ":\n" + (typeof v === "string" ? v : JSON.stringify(v, null, 2)));
  }
  return parts.join("\n\n");
}

function render() {
  if (!state) return;
  const st = state.status + (lost ? " (run process ended)" : "");
  $("status").textContent = state.live && !lost ? "live" : st;
  $("status").className = "badge" + (state.live && !lost ? " live" : "");
  const r = state.result;
  if (r && r.score !== undefined) {
    $("score").hidden = false;
    $("score").textContent = "score " + r.score;
    $("score").className = "badge " + (r.score > 0 ? "good" : "bad");
  }
  const t = state.task;
  $("intent").textContent = t.intent || "";
  $("taskmeta").innerHTML = [t.task_id !== null && t.task_id !== undefined ? "task " + esc(t.task_id) : "",
    t.sites ? esc(t.sites.join(", ")) : "", t.start_url ? esc(t.start_url) : ""].filter(Boolean).join(" · ");
  const a = state.answer;
  if (a || r) {
    $("answerbox").hidden = false;
    $("answer").textContent = a ? JSON.stringify(a.answer) : "(no answer)";
    const meta = [];
    if (a) meta.push("by " + a.by);
    if (r && r.agent_status) meta.push("agent " + r.agent_status);
    if (state.final_url) meta.push("final page " + state.final_url);
    if (r && r.grade_error) meta.push("grader error");
    $("answermeta").textContent = meta.join(" · ");
  }
  $("stepcount").textContent = state.steps.length + " step(s)";
  $("steps").innerHTML = state.steps.slice().reverse().map((s) => {
    const info = infoText(s.info);
    return '<div class="step' + (selected === s.step ? " sel" : "") + '" data-n="' + s.step + '">' +
      '<div class="head"><span class="n">Step ' + s.step + '</span><span class="kind ' + esc(s.kind) + '">' + esc(s.kind) +
      '</span><span class="t">' + (s.predict_seconds ?? "") + 's</span></div>' +
      (s.url ? '<div class="url">' + esc(s.url) + '</div>' : "") +
      (s.kind === "action" ? "<pre>" + esc(s.code) + "</pre>" : "") +
      (s.blocked ? '<div class="flag blocked">blocked: ' + esc(s.blocked) + "</div>" : "") +
      (s.exec_error ? '<div class="flag error">raised: ' + esc(s.exec_error) + "</div>" : "") +
      (info ? "<details><summary>agent's reasoning</summary><pre>" + esc(info) + "</pre></details>" : "") +
      "</div>";
  }).join("");
  for (const el of document.querySelectorAll(".step")) {
    el.onclick = (e) => { if (e.target.closest("details")) return; select(Number(el.dataset.n)); };
  }
  const logEl = $("log");
  logEl.textContent = state.log_tail || "";
}

async function poll() {
  try {
    const resp = await fetch("/state", {cache: "no-store"});
    const wasLive = live;
    state = await resp.json();
    lost = false;
    live = state.live;
    if (live && !wasLive) nextFrame();
    if (!live && selected === null) showLatest();
    render();
  } catch (e) {
    lost = true; live = false; render();
  }
  setTimeout(poll, lost ? 3000 : 1000);
}
poll();
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description="Replay a finished run in the browser.")
    p.add_argument("results_dir", help="a run's results directory, e.g. results/other_agents/agent_s3/27_try1")
    p.add_argument("--port", type=int, default=DEFAULT_PORT)
    p.add_argument("--host", default="127.0.0.1")
    args = p.parse_args(argv)
    if not os.path.isdir(args.results_dir):
        raise SystemExit(f"no such directory: {args.results_dir}")
    watcher = Watcher(args.results_dir, port=args.port, host=args.host)
    print(f"Replaying {watcher.results_dir} at {watcher.url} (Ctrl+C to stop)", flush=True)
    try:
        watcher.server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        watcher.server.server_close()


if __name__ == "__main__":
    main()
