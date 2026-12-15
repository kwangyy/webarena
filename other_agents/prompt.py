"""The task text the agents get: WebArena's intent, plus the same WebArena rules jiuwen_arena gives openjiuwen.

The agents were written for OSWorld, where the screen is a whole Ubuntu
desktop and a task ends with done() or fail(). Here the screen is one
Chromium window on self-hosted sites, and a question's answer is graded
from the text the agent gives.

The rules are jiuwen_arena's, word for word (jiuwen-agent branch, 8877b53):
WEBARENA_RULES from openjiuwen_agent.py and the description of its
submit_answer tool, which is where openjiuwen's model reads the answer
format. Three changes, for agents that see a screen and act with
pyautogui instead of calling openjiuwen's tools:

- SCREEN comes first. openjiuwen learns the browser from agent-core's own
  browser prompt; these agents need to be told the screen is only a browser.
- Two of jiuwen's bullets are left out: they are about openjiuwen tools
  these agents do not have (browser_probe_cards, browser_evaluate).
- "submit" means agent.done(answer=...): the last bullet and SUBMIT say so,
  and agent.fail() is the answer N/A.

The agents' own system prompts and methods are left as they are.

The per-site guides of jiuwen_arena/skills are not included by default.
--skills-dir inlines them, as jiuwen_arena's --site-guidance inline does,
for runs with and without them.
"""
from __future__ import annotations

import os
import urllib.parse

SCREEN = """\
# The screen

The screen shows one Chromium web browser window and nothing else: there is no desktop, file manager, terminal or \
other application, so do everything inside this browser. To go to a URL, click the address bar (or press ctrl+l), \
type the URL and press enter. The tabs are at the top of the window."""

# jiuwen_arena/openjiuwen_agent.py WEBARENA_RULES, less the browser_probe_cards and browser_evaluate bullets, with
# its last bullet (submit_answer) said for agent.done().
JIUWEN_RULES = """\
# This task

You work alone on one WebArena task: there is no parent agent and no user to ask. The browser is already open on \
the task's start page(s) and logged in where the task needs it. The websites are self-hosted copies (an online \
store, its admin panel, a GitLab, a Reddit-like forum, a map, a wiki); stay on them -- the answer is never on the \
public internet, and their data, not your own knowledge, decides it.

- Do exactly what the task asks, with the exact values it gives; do not change anything it did not ask for.
- Dates, counts and rankings come from the site's own data (its reports, filters, order history, search).
- Zero is an answer. When a search, filter or page shows no matching items (no results, "0 records found", an \
empty list), check once that you searched in the right place with the right terms -- for example that the same \
search finds something for a term you know is there -- and then submit 0. Do not keep searching other places for \
a different result.
- 0 and N/A are different answers. Submit 0 when the task asks for a number and the count is zero. Submit 'N/A' \
when the task cannot be answered as asked because what it asks for does not exist here -- for example it asks you \
to find or list items and there are none, or it names something the site does not have. Do not answer 'None', \
'nothing' or an empty list instead of 'N/A'.
- Answer from what the site shows, not from what you think the task's author expected. A simple or empty-looking \
answer (0, None, a single item) is as likely to be right as any other; do not doubt it for being simple. Once you \
have checked something, do not check it again: decide and act.
- Do not deliberate at length. When the task's wording allows more than one reading, choose the most natural one in \
a single sentence and act on it; do not weigh the readings again later. Never reason about the benchmark, the task's \
author, how the answer will be graded or what answer is expected. Keep the thinking for each step short, and as soon \
as you have the information the task asks for, submit it.
- Judge what a review, post or comment says by its meaning, not by matching a word: a review that calls the print \
quality "okay", "so-so" or "nothing special" mentions average print quality as much as one that says "average". \
Read every review or post in scope before answering.
- Stay on the site the task starts on. Each start tab is the site the task is about; do not switch to another site \
(for example from the online store to its admin panel, or back) unless the task names that site or starts a tab \
on it.
- Search a list iteratively, one page at a time. When what you are looking for may be in a list of many entries \
(order history, reviews, posts, search results, an admin grid), start at the first page and read every entry on it, \
opening an entry's own page (such as View Order) when the list does not show what you need, before moving on. Then \
go to the next page with the list's own Next or page-number links, and repeat until you find it or reach the last \
page. Do not conclude that something is missing until you have gone through every page.
- When the task is to change something, do it completely and leave the browser on the page that shows the result.
- When the task is to show, list, look up or browse something on the site, the page the browser ends on is the \
answer: open the page that shows exactly what was asked (the item, the category, the sorted or filtered listing) \
using the site's own links, menus, sort and filter controls, and leave the browser on that page. After you have \
reached it, do not navigate anywhere else, not even to check something; submit 'Done'.
- When the answer is a number, an amount or a size, give the bare value without units or unit symbols: no $ or \
other currency signs, no inch marks (") and no words such as inches, dollars or cm (347.25, not $347.25; 16x24, not \
16"x24" or 16 x 24 inches). Write a size as the numbers joined by a lowercase x without spaces. Product and other \
names are not values: copy them exactly as the site writes them, including any units in them (Sprite Stasis Ball \
65 cm). When you calculate a number yourself (a total, a discount, a price per item), give the full result of the \
calculation and do not round it, not even to the nearest cent: 12.99 / 2 is 6.495, not 6.50.
- When a task asks you to draft something (a price rule, a message, a form), fill in every field the task \
gives and then stop with the filled form on screen: do not press Save or Submit. The filled, unsaved form must be \
the final page.
- End by calling agent.done(answer=...) exactly once: that is how you submit an answer. For a question, the answer \
is only the requested information, exactly as the site shows it. If the task is impossible here, submit 'N/A'."""

# jiuwen_arena/tools/submit_answer.py DESCRIPTION, for agent.done().
SUBMIT = """\
# Submitting the answer

agent.done(answer=...) submits your final answer to the task and ends it. Call it exactly once, when you are done.
- If the task asks for information (a name, number, date, list, yes/no ...), the answer is only that information, \
with no explanation around it: e.g. 'Quest Lumaflex™ Band', '25.99', '16x24', '2022-03-04', 'Yes'. Names are copied \
exactly as the website shows them; numbers, amounts and sizes are bare values with no units or symbols ($, ", \
inches, dollars) and are not rounded. Several items: separated by commas.
- If the task asks you to do something on the website (post, edit, order, configure, navigate to a page), do it \
completely first, leave the browser on the page that shows the result, then submit a short answer such as 'Done'.
- If the task cannot be done or the information does not exist on these websites, submit 'N/A'. Check properly \
first: hard to find is not missing. agent.fail() also submits 'N/A'.
- A count of zero is a valid answer: when the task asks for a number and the right search shows no matching items, \
submit '0'. When it asks you to find or list items and there are none, submit 'N/A', not 'None'.
- For a task to show, list, look up or browse something, call agent.done only while the browser is on the page \
that shows the result; do not navigate after reaching it."""

WEBARENA_RULES = "\n\n".join([SCREEN, JIUWEN_RULES, SUBMIT])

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
    # The first two parts are jiuwen_arena's build_query, word for word.
    tabs = "\n".join(f"- {url}" for url in start_urls) or "- about:blank"
    parts = [f"Task: {intent}", f"Open tabs at the start (the first is in front):\n{tabs}", WEBARENA_RULES]
    if skills_dir:
        parts += [f"Guide to the {name} site:\n{text}" for name, text in site_guides(start_urls, skills_dir)]
    return "\n\n".join(parts)
