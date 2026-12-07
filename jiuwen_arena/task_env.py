#!/usr/bin/env python
"""Task setup and scoring for WebArena / VisualWebArena, driven over CDP.

Runs inside the *VisualWebArena* virtualenv (it imports the official
``browser_env`` and ``evaluation_harness`` packages). The VWA repo hosts the
evaluators for both datasets: set ``DATASET=webarena`` or
``DATASET=visualwebarena`` plus the site URL variables before running.

    python task_env.py prepare  --config <task.json> --cdp http://127.0.0.1:9222 --out <dir>
    python task_env.py evaluate --config <task.json> --cdp http://127.0.0.1:9222 --result <dir>/agent_result.json

``prepare`` mirrors what ``browser_env.envs.ScriptBrowserEnv.setup`` and
``run.py`` do for one task (fresh login cookies, optional Classifieds reset,
geolocation, start tabs, input images) but against an already-running Chrome
that the openJiuwen browser agent will attach to.

``evaluate`` rebuilds the minimal trajectory the evaluators read (one STOP
action carrying the agent's answer), picks the page the agent finished on and
calls the official ``evaluator_router``.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

VWA_ROOT = Path(os.environ.get("VWA_ROOT", Path.cwd())).resolve()
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
)


# --------------------------------------------------------------------------- #
# prepare
# --------------------------------------------------------------------------- #
def _renew_cookies(cfg: dict) -> str | None:
    """Re-run the official auto-login for this task's site combo (as run.py does)."""
    storage_state = cfg.get("storage_state")
    if not storage_state:
        return None
    from browser_env.auto_login import get_site_comb_from_filepath

    cookie_name = os.path.basename(storage_state)
    comb = get_site_comb_from_filepath(cookie_name)
    auth_dir = tempfile.mkdtemp(prefix="wa_auth_")
    subprocess.run(
        [sys.executable, "browser_env/auto_login.py", "--auth_folder", auth_dir, "--site_list", *comb],
        cwd=VWA_ROOT,
        check=True,
    )
    path = os.path.join(auth_dir, cookie_name)
    assert os.path.exists(path), f"auto_login did not produce {path}"
    return path


def _maybe_reset(cfg: dict) -> None:
    if not cfg.get("require_reset"):
        return
    if "classifieds" in cfg.get("sites", []):
        from browser_env.env_config import CLASSIFIEDS, CLASSIFIEDS_RESET_TOKEN

        r = requests.post(f"{CLASSIFIEDS}/index.php?page=reset", data={"token": CLASSIFIEDS_RESET_TOKEN}, timeout=120)
        print(f"[prepare] classifieds reset -> HTTP {r.status_code}")
    else:
        print("[prepare] WARNING: task requires a reset that only a manual/docker reset can provide", file=sys.stderr)


def _collect_images(cfg: dict, out_dir: Path) -> list[str]:
    raw = cfg.get("image")
    if not raw:
        return []
    paths = [raw] if isinstance(raw, str) else list(raw)
    img_dir = out_dir / "input_images"
    img_dir.mkdir(parents=True, exist_ok=True)
    saved = []
    for i, p in enumerate(paths):
        suffix = Path(p.split("?")[0]).suffix or ".png"
        dst = img_dir / f"input_{i}{suffix}"
        if p.startswith("http"):
            resp = requests.get(p, headers={"User-Agent": UA}, timeout=60)
            resp.raise_for_status()
            dst.write_bytes(resp.content)
        else:
            shutil.copy(VWA_ROOT / p, dst)
        saved.append(str(dst.resolve()))
    return saved


def prepare(args: argparse.Namespace) -> None:
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(Path(args.config).read_text())

    _maybe_reset(cfg)
    storage_state = _renew_cookies(cfg) if not args.skip_login else cfg.get("storage_state")
    images = _collect_images(cfg, out_dir)
    start_urls = [u for u in (cfg.get("start_url") or "").split(" |AND| ") if u]

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(args.cdp)
        ctx = browser.contexts[0]  # Chrome's default context: the one Playwright MCP will use
        ctx.clear_cookies()
        if storage_state:
            state = json.loads(Path(storage_state).read_text())
            if state.get("cookies"):
                ctx.add_cookies(state["cookies"])
        if cfg.get("geolocation"):
            ctx.grant_permissions(["geolocation"])
            ctx.set_geolocation(cfg["geolocation"])

        # Leave exactly the task's start tabs open, first tab in front.
        old_pages = list(ctx.pages)
        pages = []
        for url in start_urls or ["about:blank"]:
            page = ctx.new_page()
            page.goto(url, wait_until="load", timeout=120_000)
            pages.append(page)
        for p in old_pages:
            p.close()
        pages[0].bring_to_front()
        # Do not close `browser`: for a CDP connection that would only detach.

    task = {
        "task_id": cfg["task_id"],
        "sites": cfg.get("sites", []),
        "intent": cfg["intent"],
        "start_urls": start_urls,
        "images": images,
        "eval_types": cfg["eval"]["eval_types"],
    }
    (out_dir / "agent_task.json").write_text(json.dumps(task, indent=2))
    print(f"[prepare] task {cfg['task_id']} ready: {len(start_urls)} tab(s), {len(images)} image(s)")


# --------------------------------------------------------------------------- #
# evaluate
# --------------------------------------------------------------------------- #
def _pick_final_page(ctx, last_url: str | None):
    pages = [p for p in ctx.pages if not p.url.startswith("devtools://")]
    if last_url:
        for p in reversed(pages):
            if p.url == last_url:
                return p
    return pages[-1]


def _captioning_fn_if_needed(config_file: str):
    cfg = json.loads(Path(config_file).read_text())
    if "page_image_query" not in cfg["eval"]["eval_types"]:
        return None
    import torch
    from evaluation_harness import image_utils

    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32
    return image_utils.get_captioning_fn(device, dtype, "Salesforce/blip2-flan-t5-xl")


def evaluate(args: argparse.Namespace) -> None:
    from browser_env import create_stop_action
    from evaluation_harness import evaluator_router

    result = json.loads(Path(args.result).read_text())
    answer = result.get("answer") or ""
    trajectory = [create_stop_action(answer)]

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(args.cdp)
        ctx = browser.contexts[0]
        page = _pick_final_page(ctx, result.get("last_page_url"))
        page.bring_to_front()
        final_url = page.url
        evaluator = evaluator_router(args.config, captioning_fn=_captioning_fn_if_needed(args.config))
        score = float(evaluator(trajectory=trajectory, config_file=args.config, page=page))

    out = {"task_id": result.get("task_id"), "score": score, "answer": answer, "final_url": final_url}
    Path(args.result).with_name("score.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--config", required=True)
    p.add_argument("--cdp", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--skip-login", action="store_true", help="reuse the storage_state file in the config as-is")
    e = sub.add_parser("evaluate")
    e.add_argument("--config", required=True)
    e.add_argument("--cdp", required=True)
    e.add_argument("--result", required=True)
    args = ap.parse_args()
    {"prepare": prepare, "evaluate": evaluate}[args.cmd](args)


if __name__ == "__main__":
    main()
