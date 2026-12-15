"""The task's screen: a virtual X display with a Chromium window on it.

jiuwen_arena's browser_host.py starts a headless Chromium that the agent drives
over CDP. The agents here are screenshot agents: they look at the screen and
act with pyautogui (mouse and keyboard), as on OSWorld. So each task gets its
own Xvfb display with a normal, headed Chromium window filling it, address bar
and tabs included. The agent process only gets the display; it never talks to
the browser directly.

This process (WebArena's .venv) still reaches the browser over CDP, exactly as
jiuwen_arena does, for two things only:

* setting up the task the way ScriptBrowserEnv.setup does: the task's cookies
  and geolocation, one tab per start URL with the first in front;
* grading: WebArena's evaluators read the tab the agent ended on.

Linux only (Xvfb).
"""
from __future__ import annotations

import glob
import json
import os
import re
import select
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from typing import Any, Optional

_CDP_READY_S = 30
_XVFB_READY_S = 15


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _version_key(path: str) -> int:
    m = re.search(r"chromium-(\d+)", path)
    return int(m.group(1)) if m else -1


def find_chromium(explicit: str = "") -> str:
    """The Chromium to run: --chrome-path / CHROME_PATH, else the newest Playwright download."""
    if explicit:
        if not os.path.isfile(explicit):
            raise SystemExit(f"no Chromium at {explicit}")
        return explicit
    roots = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH", ""), os.path.expanduser("~/.cache/ms-playwright")]
    found = []
    for root in filter(None, roots):
        found += glob.glob(os.path.join(root, "chromium-*/chrome-linux*/chrome"))
    if not found:
        raise SystemExit("no Chromium found; run `npx -y playwright install chromium` or pass --chrome-path")
    return max(found, key=_version_key)


def parse_screen_size(text: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*(\d+)\s*[xX]\s*(\d+)\s*", text)
    if not m:
        raise ValueError(f"screen size must look like 1920x1080, not {text!r}")
    return int(m.group(1)), int(m.group(2))


# Chromium profile settings: no password-save bubble or translate bar covering the page, which a
# screenshot agent would otherwise have to dismiss and which WebArena's own (headless) browser never shows.
_PREFERENCES = {
    "credentials_enable_service": False,
    "profile": {"password_manager_enabled": False, "exit_type": "Normal"},
    "translate": {"enabled": False},
    "browser": {"has_seen_welcome_page": True},
}


class TaskDesktop:
    """An Xvfb display and a headed Chromium on it, with this process attached to the browser over CDP."""

    def __init__(self, chrome_path: str = "", screen: tuple[int, int] = (1920, 1080), port: int = 0) -> None:
        self.chrome_path = find_chromium(chrome_path or os.environ.get("CHROME_PATH", ""))
        self.width, self.height = screen
        self.port = port or free_port()
        self.user_data_dir = tempfile.mkdtemp(prefix="other_agents_profile_")
        self.display: Optional[str] = None
        self.xvfb: Optional[subprocess.Popen] = None
        self.proc: Optional[subprocess.Popen] = None
        self._pw_cm = None
        self.playwright = None
        self.browser = None
        self.context = None

    @property
    def cdp_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    # ------------------------------------------------------------------ lifecycle

    def start(self) -> None:
        self._start_xvfb()
        self._start_chromium()
        from playwright.sync_api import sync_playwright

        self._pw_cm = sync_playwright()
        self.playwright = self._pw_cm.__enter__()
        self.browser = self.playwright.chromium.connect_over_cdp(self.cdp_url)
        self.context = self.browser.contexts[0]

    def _start_xvfb(self) -> None:
        """Xvfb on a free display number, which it picks and reports itself (-displayfd)."""
        if not shutil.which("Xvfb"):
            raise SystemExit("Xvfb not found: apt-get install xvfb (other_agents/README.md)")
        read_fd, write_fd = os.pipe()
        try:
            self.xvfb = subprocess.Popen(
                ["Xvfb", "-displayfd", str(write_fd), "-screen", "0", f"{self.width}x{self.height}x24",
                 "-nolisten", "tcp"],
                pass_fds=(write_fd,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.close(write_fd)
            write_fd = -1
            ready, _, _ = select.select([read_fd], [], [], _XVFB_READY_S)
            number = os.read(read_fd, 64).decode().strip() if ready else ""
        finally:
            os.close(read_fd)
            if write_fd >= 0:
                os.close(write_fd)
        if not number.isdigit():
            raise RuntimeError(f"Xvfb did not report a display within {_XVFB_READY_S}s")
        self.display = f":{number}"

    def _start_chromium(self) -> None:
        default_dir = os.path.join(self.user_data_dir, "Default")
        os.makedirs(default_dir, exist_ok=True)
        with open(os.path.join(default_dir, "Preferences"), "w", encoding="utf-8") as f:
            json.dump(_PREFERENCES, f)
        args = [self.chrome_path, f"--remote-debugging-port={self.port}", "--remote-debugging-address=127.0.0.1",
                f"--user-data-dir={self.user_data_dir}", "--window-position=0,0",
                f"--window-size={self.width},{self.height}", "--force-device-scale-factor=1",
                "--no-first-run", "--no-default-browser-check", "--password-store=basic",
                "--disable-features=Translate", "--disable-session-crashed-bubble", "about:blank"]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            # --test-type keeps the "unsupported command-line flag" info bar away from the screen.
            args[1:1] = ["--no-sandbox", "--test-type"]
        # As Playwright does: without these a Chromium build shows a "Google API keys are missing" info bar.
        env = {**os.environ, "DISPLAY": self.display, "GOOGLE_API_KEY": "no",
               "GOOGLE_DEFAULT_CLIENT_ID": "no", "GOOGLE_DEFAULT_CLIENT_SECRET": "no"}
        self.proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        self._wait_for_cdp()

    def _wait_for_cdp(self) -> None:
        deadline = time.monotonic() + _CDP_READY_S
        while time.monotonic() < deadline:
            if self.proc is not None and self.proc.poll() is not None:
                raise RuntimeError(f"Chromium exited at startup (code {self.proc.returncode}): {self.chrome_path}")
            try:
                with urllib.request.urlopen(f"{self.cdp_url}/json/version", timeout=2) as r:
                    json.load(r)
                return
            except OSError:
                time.sleep(0.25)
        raise RuntimeError(f"Chromium's debugging port {self.port} did not open in {_CDP_READY_S}s")

    def close(self) -> None:
        for step in (lambda: self.browser and self.browser.close(),  # over CDP this only disconnects
                     lambda: self._pw_cm and self._pw_cm.__exit__(None, None, None)):
            try:
                step()
            except Exception:  # noqa: BLE001 - closing must not hide the run's own result
                pass
        for proc in (self.proc, self.xvfb):
            if proc is not None and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
        shutil.rmtree(self.user_data_dir, ignore_errors=True)

    # ------------------------------------------------------------------ task setup

    def setup_task(self, task: dict[str, Any], urls: list[str]) -> None:
        """Cookies, geolocation and start tabs, as ScriptBrowserEnv.setup gives them.

        No viewport is set: the page is as large as the window, which fills the screen.
        """
        assert self.context is not None
        state = task.get("storage_state")
        if state:
            self._apply_storage_state(state)
        geolocation = task.get("geolocation")
        if geolocation:
            self.context.grant_permissions(["geolocation"])
            self.context.set_geolocation(geolocation)
        blank = list(self.context.pages)
        for url in urls or ["about:blank"]:
            self.context.new_page().goto(url)
        for page in blank:  # the about:blank tab Chromium opened at launch; the new tabs keep the window open
            page.close()
        self.context.pages[0].bring_to_front()

    def _apply_storage_state(self, path: str) -> None:
        # Playwright's storage_state= only exists for new contexts; the default
        # context a CDP client gets takes the cookies and localStorage by hand.
        assert self.context is not None
        with open(path, encoding="utf-8") as f:
            state = json.load(f)
        if state.get("cookies"):
            self.context.add_cookies(state["cookies"])
        for origin in state.get("origins") or []:
            items = {item["name"]: item["value"] for item in origin.get("localStorage") or []}
            if items:
                self.context.add_init_script(
                    "if (location.origin === %s) { const items = %s; "
                    "for (const k in items) { localStorage.setItem(k, items[k]); } }"
                    % (json.dumps(origin["origin"]), json.dumps(items)))

    # ------------------------------------------------------------------ grading

    def grading_page(self):
        """The tab the agent ended on: WebArena grades env.page, its current tab.

        In a headed window only the selected tab is visible, so that is the one
        on screen when the agent stopped. Failing that, the last one opened.
        """
        assert self.context is not None
        pages = [p for p in self.context.pages if not p.is_closed()]
        if not pages:
            return self.context.new_page()
        for page in reversed(pages):
            try:
                if page.evaluate("document.visibilityState === 'visible'"):
                    return page
            except Exception:  # noqa: BLE001 - a page mid-navigation just is not a candidate
                continue
        return pages[-1]

    def cdp_session(self, page):
        assert self.context is not None
        client = self.context.new_cdp_session(page)
        client.send("Accessibility.enable")
        return client
