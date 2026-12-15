"""The task text the agents get: WebArena's intent, plus what is particular to WebArena.

The agents were written for OSWorld, where the screen is a whole Ubuntu
desktop and a task ends with done() or fail(). Here the screen is one
Chromium window on self-hosted sites, and a question's answer is graded
from the text the agent gives. The rules below say so. They are the
site-independent part of jiuwen_arena's WEBARENA_RULES (the answer
conventions every WebArena agent is graded by: bare values, 0 versus N/A,
the final page as the answer), without the parts about openjiuwen's own
tools. The agents' own prompts and methods are left as they are.

The per-site guides of jiuwen_arena/skills are not included by default:
they were written for openjiuwen's tools against WebArena's test tasks.
--skills-dir inlines them, for a comparison under the same guidance.
"""
from __future__ import annotations

import os
import urllib.parse

WEBARENA_RULES = """\
About this task:
- The screen shows one Chromium web browser window and nothing else: there is no desktop, file manager, terminal \
or other application, so do everything inside this browser. It is already open on the task's start page(s) and \
logged in where the task needs it. To go to a URL, click the address bar (or press ctrl+l), type the URL and press \
enter. The tabs are at the top of the window.
- The websites are self-hosted copies (an online store, its admin panel, a GitLab, a Reddit-like forum, a map, a \
wiki). Stay on them: the answer is never on the public internet, and their data, not your own knowledge, decides it.
- Do exactly what the task asks, with the exact values it gives; do not change anything it did not ask for. Dates, \
counts and rankings come from the site's own data (its reports, filters, order history, search).
- Stay on the site the task starts on; do not switch to another site unless the task names it or starts a tab on it.
- When what you look for may be in a long list (orders, reviews, posts, search results, an admin grid), go through \
it page by page with the list's own Next or page-number links before concluding that something is missing.
- When the task is to change something, do it completely and leave the browser on the page that shows the result. \
When the task asks you to draft something (a form, a message, a rule), fill in every field it gives and stop with \
the filled form on screen: do not press Save or Submit.
- When the task is to show, find, list or browse something on the site, the page the browser ends on is the answer: \
open the page that shows exactly what was asked (the item, the category, the sorted or filtered listing) and leave \
the browser on it.
- Finish with agent.done(answer=...). For a question, the answer is only the requested information, exactly as the \
site shows it, with no explanation: names copied exactly; numbers, amounts and sizes as bare values without units \
or currency signs (347.25, not $347.25; 16x24, not 16" x 24"), and not rounded; several items separated by commas. \
A count of zero is the answer 0. For a task that changes or shows something, do it first, then call \
agent.done(answer="Done"). If the task asks for something that does not exist on these sites or cannot be done \
here, call agent.fail(): it is recorded as the answer N/A."""

SITE_BY_PORT = {"7770": "shopping", "7780": "shopping_admin", "9999": "reddit", "8023": "gitlab", "3000": "map"}


def site_guides(start_urls: list[str], skills_dir: str) -> list[tuple[str, str]]:
    """(site, guide text) for the start tabs' sites that have a <site>/SKILL.md in skills_dir."""
    guides: list[tuple[str, str]] = []
    for url in start_urls:
        port = urllib.parse.urlparse(url).port
        name = SITE_BY_PORT.get(str(port)) if port else None
        path = os.path.join(skills_dir, name or "", "SKILL.md")
        if not name or any(name == n for n, _ in guides) or not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if text.startswith("---"):  # front matter
            text = text.split("---", 2)[2]
        guides.append((name, text.strip()))
    return guides


def build_instruction(intent: str, start_urls: list[str], skills_dir: str = "") -> str:
    tabs = "\n".join(f"- {url}" for url in start_urls) or "- about:blank"
    parts = [f"Task: {intent}", f"Open tabs at the start (the first is in front):\n{tabs}", WEBARENA_RULES]
    if skills_dir:
        parts += [f"Guide to the {name} site:\n{text}" for name, text in site_guides(start_urls, skills_dir)]
    return "\n\n".join(parts)
