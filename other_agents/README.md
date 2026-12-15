# Other agents on WebArena

This folder runs three published computer-use agents on WebArena, with the same tasks, logins, resets, graders,
result files and two-pass procedure as `jiuwen_arena/` on the `jiuwen-agent` branch, so their scores can be put
next to openjiuwen's:

| `--agent` | Agent | Repository (pinned in `setup_server.sh`) | Built as |
|---|---|---|---|
| `agent_s3` | Agent S3 | [simular-ai/Agent-S](https://github.com/simular-ai/Agent-S) `e1415a8` | `osworld_setup/s3/run_local.py`: worker + reflection, UI-TARS grounding |
| `vlaa_gui` | VLAA-GUI | [UCSC-VLAA/VLAA-GUI](https://github.com/UCSC-VLAA/VLAA-GUI) `6a086a3` | `vlaa_gui/run_agent.py`: manager with gate (loop detection, feasibility check) and Completeness Verifier |
| `os_symphony` | OS-Symphony | [OS-Copilot/OS-Symphony](https://github.com/OS-Copilot/OS-Symphony) `983d2f9` | `run_os_symphony.py` with the settings of its official AWS script: orchestrator + Reflection-Memory Agent |

Nothing in WebArena or in the agents' repositories is changed.

## How it differs from jiuwen_arena

openjiuwen drives the browser through Playwright MCP over CDP. These three are **screenshot agents**: they were
built for OSWorld, see the screen as an image and act with `pyautogui` (mouse and keyboard), choosing where to
click with a grounding model. So instead of handing over a CDP URL, each task gets a screen:

| | Parent: `run_task.py` | Agent: `gui_agent.py` |
|---|---|---|
| venv | `webarena/.venv` (WebArena's own) | `.venv-agent-s3` / `.venv-vlaa-gui` / `.venv-os-symphony` |
| Owns | the display, the browser, task setup and grading | the models and the mouse and keyboard |
| Talks to the other through | the X display, plus files in the results dir | the same |

For each task:

1. `tasks.py` fills the task's site URLs and logs in afresh with WebArena's `browser_env/auto_login.py` (as
   `jiuwen_arena`).
2. `desktop.py` starts **Xvfb** on a free display (1920x1080 by default, OSWorld's size) and a **headed Chromium**
   filling it, address bar and tabs included. Over CDP it sets the task's cookies and geolocation and opens one tab
   per start URL with the first in front, as `ScriptBrowserEnv.setup` does.
3. `gui_agent.py` runs in the agent's venv with `DISPLAY` set to that screen, in the loop of the agents' own OSWorld
   runners: screenshot, `agent.predict`, run the returned `pyautogui` code, wait, repeat.
   - The agent ends with `agent.done(answer=...)`. That is WebArena's `stop [answer]` (jiuwen_arena's
     `submit_answer`). `agent.fail()` is recorded as the answer `N/A`.
   - Both are written to `answer.json`.
4. The parent grades with `evaluator_router` on the tab that is on screen, with the answer as the final stop action.

What the adapters (`adapters/`) change in each agent, and nothing more:

- **`done()` takes the answer.** OSWorld grades the machine's state, so the agents' `done()` has no answer. WebArena
  grades a question by the text answer.
- **Actions that have no place in one browser window are not offered:** open or switch applications, and
  spreadsheet cells.
- **Two helper agents are switched off:**
  - the code agent, which runs Python and Bash on the machine;
  - the web search agent, which browses the public internet.

  WebArena tasks are done through the sites' own UI, just as jiuwen_arena keeps openjiuwen's `storage` and
  `network` tools off.
- **The generated code is checked before it runs.** `action_guard.py` allows only mouse, keyboard and clipboard
  calls and `time.sleep`. Anything else, such as `subprocess`, `requests` or file access, is refused, and the step
  is logged as `blocked`.
- **The task text** (`prompt.py`) is jiuwen_arena's, word for word (`jiuwen-agent` at `8877b53`): the intent and
  open tabs as its `build_query`, its `WEBARENA_RULES`, and the answer rules from its `submit_answer` tool.
  - Changes, for agents that act on a screen: a short note first that the screen is only a browser; two bullets
    about openjiuwen's own tools left out (`browser_probe_cards`, `browser_evaluate`); "submit" said as
    `agent.done(answer=...)`. `instruction_full.txt` in each run is the exact text.
  - When jiuwen's rules change, copy them again; `test_harness.py` checks the main markers.
- **Site skills, with and without.** jiuwen_arena always gives openjiuwen its site skills (`skills/<site>/SKILL.md`).
  Here they are off by default, and `--skills-dir` inlines them, as jiuwen_arena's `--site-guidance inline` does.
  Run a site both ways, with different tags; `result.json` records which was used (`site_guidance`).
  - The skills mention a few openjiuwen tools by name (`browser_evaluate`, `read_text`, `browser_click`); they are
    inlined as they are.
  - To get them, from the repository root (a gitignored folder; use the commit of the jiuwen runs you compare with):

    ```bash
    git fetch origin jiuwen-agent
    mkdir -p jiuwen_skills && git archive 8877b53 jiuwen_arena/skills | tar -x -C jiuwen_skills --strip-components=2
    # then: run_task.py ... --skills-dir jiuwen_skills
    ```

## One-time setup (Linux server)

All commands run from the repository root. To run on one Windows PC, with the sites in Docker at `localhost` and
the harness in WSL2, see `LOCAL_RUN.md`.

1. **The clones**: `./setup_server.sh` pins WebArena, VisualWebArena, agent-core and the three agents.

2. **System packages**: a virtual display, clipboard and OCR (the agents' text-span actions use tesseract), plus
   Chromium's libraries.

   ```bash
   sudo apt-get install -y xvfb xclip tesseract-ocr fonts-liberation fonts-noto-color-emoji
   npx -y playwright install --with-deps chromium     # a recent Chromium; desktop.py picks the newest
   ```

3. **WebArena's venv** (the parent and the graders), as in `jiuwen_arena`'s setup, but inside `./webarena`:

   ```bash
   cd webarena
   uv venv -p 3.10 .venv
   uv pip install --python .venv/bin/python -r requirements.txt python-dotenv pytest
   uv pip install --python .venv/bin/python -e .
   .venv/bin/python -c "import nltk, sys; [nltk.download(r, download_dir=sys.prefix + '/nltk_data') for r in ('punkt', 'punkt_tab')]"
   .venv/bin/python -m playwright install chromium   # the build its Playwright 1.32 needs (1055), for auto_login
   cd ..
   ```

   To grade from the exact tree of the jiuwen runs, point `WEBARENA_ROOT` at a checkout of the `jiuwen-agent`
   branch instead. Its only change to WebArena is the `GRADER_MODEL` switch, which `run_task.py` applies to
   upstream WebArena too.

4. **The agents' venvs**: `other_agents/setup_agents.sh` (needs `uv`). It builds `.venv-agent-s3`,
   `.venv-vlaa-gui` and `.venv-os-symphony`, then runs each adapter's test.

5. **Models**: copy the lines of `other_agents/.env.example` you need into `.env`. The main model is jiuwen_arena's
   `MODEL_NAME` on OpenRouter, unless you set `OTHER_AGENT_MODEL`. It must take images.
   - **Grounding.** The agents also need a grounding model. All three report their results with UI-TARS-1.5-7B,
     which is the default here: `bytedance/ui-tars-1.5-7b` on OpenRouter.
   - **Your own server.** To serve it on a GPU instead, set `GROUND_API_BASE` and `GROUND_API_KEY` (any
     OpenAI-compatible vLLM or TGI endpoint).
   - **Other grounding models.** Set `GROUNDING_WIDTH`/`GROUNDING_HEIGHT` to the model's coordinate space
     (1000x1000 for UI-TARS-72B).

6. **The sites**: as for jiuwen_arena (`jiuwen_arena/SETUP_GUIDE.md`), including trusting the forum account.

7. **Check**:

   ```bash
   webarena/.venv/bin/python -m pytest other_agents/tests/test_harness.py other_agents/tests/test_desktop.py
   # one real task, no model: the agent does nothing and answers 0; the score doesn't matter, the run checks
   # login, display, answer and grading against the real site
   echo '{"actions": [], "answer": "0"}' > /tmp/noop.json
   SCRIPTED_ACTIONS=/tmp/noop.json webarena/.venv/bin/python other_agents/run_task.py 27 --agent scripted --tag smoke
   # then one with a model
   webarena/.venv/bin/python other_agents/run_task.py 27 --agent agent_s3 --tag smoke
   ```

## Running

The commands, options and outputs are the same as jiuwen_arena's, with `--agent`:

```bash
webarena/.venv/bin/python other_agents/run_task.py 48 --agent vlaa_gui --tag try1
webarena/.venv/bin/python other_agents/run_parallel.py --agent os_symphony --tag try1 48 49 50
webarena/.venv/bin/python other_agents/run_parallel.py --agent agent_s3 --tag shop --site shopping --max-parallel 3

# A full site in two passes, as the jiuwen numbers were produced: reset, read-only tasks 3 at a time,
# site-changing tasks one at a time, twice. The task files are the ones of the jiuwen runs (one id per line).
other_agents/run_site_passes.sh agent_s3 shopping shopping187 \
  results/jiuwen_arena/shopping_readers.txt results/jiuwen_arena/shopping_writers.txt
other_agents/run_site_passes.sh vlaa_gui none map109 map_readers.txt map_writers.txt   # map: nothing to reset
```

**`run_task.py` options:**

- `--max-steps`: one screenshot and one action per step. Default 100, as jiuwen_arena's `--max-iterations`.
- `--max-failed-calls`: stop the agent early when this many model calls in a row have failed and none has succeeded
  for 60 s, for example with a key out of credit or a model that is down. Default 10; 0 never stops.
  `result.json` then says `agent_status: "stopped early: no model call succeeded"`, and `agent_summary.json` has
  the last error. Without it, such a run retries until `--time-budget`.
- `--time-budget`: seconds for the agent. Default 1800, as jiuwen_arena; 0 means no limit.
- `--screen-size`: default `1920x1080`.
- `--sleep-after`: seconds to wait after each action. Default 1.
- `--skills-dir`: the site skills folder; see above. Default none.
- `--no-renew-login`: use the existing `.auth/` cookie files instead of logging in afresh.
- `--chrome-path`: the Chromium to run.
- `--watch [PORT]`: serve a live, view-only page at `http://127.0.0.1:8765` (or PORT; another run's port in use
  falls back to a free one, printed as `Watch: <url>`). It shows the task's screen as it changes and each step as
  it lands: the code, blocked actions, the agent's reasoning, the answer and the score. Click a step to see what
  the agent saw. On a server, open it through `ssh -L 8765:127.0.0.1:8765 <server>`; `--watch-host` changes the
  address it listens on.

A finished run replays the same way, from its files, with any Python and no packages:
`python other_agents/watch.py results/other_agents/agent_s3/27_try1`.

`run_parallel.py` passes the options it doesn't know on to `run_task.py`. Each run has its own display, so
parallel runs never share a screen. They do share the sites: run site-changing tasks one at a time and reset
between passes (`other_agents/reset_sites.sh`, the same script as jiuwen_arena's).

`reset_sites.sh` replaces the containers over ssh on `WEBARENA_SSH` (default: the jiuwen runs' server). When the
sites run in Docker on the same machine as the harness, set `WEBARENA_SSH=local`: it runs the same commands here
and sets the stores' base URLs and GitLab's `external_url` to `localhost` (or `WEBARENA_HOST`, which must match the
host in `.env`):

```bash
WEBARENA_SSH=local other_agents/reset_sites.sh forum shopping
```

`run_site_passes.sh` calls `reset_sites.sh`, so export `WEBARENA_SSH=local` before it as well.

**Results** go to `results/other_agents/<agent>/<task_id>_<tag>/`:

| File | Contents |
|---|---|
| `result.json` | Score, agent status, answer, how the agent ended (`done`, `fail`, `step_limit`, `error`), steps, blocked actions, models |
| `answer.json` | The answer, if the agent gave one |
| `trajectory.jsonl` | Per step: the front tab's URL, the agent's plan and reflection, the code, and whether it was blocked |
| `screenshots/step_<n>.png` | What the agent saw at each step |
| `config.json`, `instruction.txt`, `instruction_full.txt`, `final_url.txt`, `agent.log` | As in jiuwen_arena; `instruction_full.txt` is the text the agent got |

Each batch writes `results/other_agents/<agent>/_parallel_logs_<tag>/scoreboard.json`.

## Tests

```bash
webarena/.venv/bin/python -m pytest other_agents/tests/test_harness.py     # guard, task text, helpers
webarena/.venv/bin/python -m pytest other_agents/tests/test_desktop.py     # display + browser + pyautogui + graders
xvfb-run -a .venv-agent-s3/bin/python -m pytest other_agents/tests/test_adapters.py   # each agent's adapter
```

- None of these needs a model or the sites.
- `test_desktop.py` runs the real hand-over with a local HTTP server, the way jiuwen_arena's tests do. It covers
  Xvfb, headed Chromium, `gui_agent.py` with the scripted adapter acting through the screen, and WebArena's
  `string_match`, `url_match` and `program_html` graders.
- `test_adapters.py` checks each agent's adapter against the agent's own prompt builder and code path. Rerun it
  after moving an agent's pin.

## Known gaps and caveats

- **Not yet run on a WebArena task or with a real model.** `test_harness.py` and `test_adapters.py` pass
  (Windows, Python 3.11, against the pinned commits; and in WSL2 Ubuntu, Python 3.10 and 3.12, on 2026-12-15).
  `test_desktop.py` ran in WSL2 the same day: all pass but `test_setup_opens_start_tabs_with_cookies`, which
  expects the first tab to be graded (see "Graded tab").
- **Two agent quirks are handled in `action_guard.normalize`.**
  - Before every `type()`, OS-Symphony runs `sudo apt-get install -y xclip xsel`, and Agent S3 and VLAA-GUI run a
    `pip install pyperclip` fallback. Both set up their OSWorld VM.
  - These exact steps are cut and the rest of the action runs. Anything else that imports `os` or `subprocess` is
    still refused.
- **Comparability with jiuwen.**
  - The agents see the screen and act with mouse and keyboard; openjiuwen reads the page's DOM. That difference
    is the point of the comparison, but report it with the scores.
  - Both cap a task at 100 turns: jiuwen_arena at 100 model calls, each an openjiuwen turn; here at 100 steps,
    each one action. A step can take 2–4 model calls (worker, reflection, grounding, and the verifier in VLAA-GUI),
    so these agents make more calls for the same cap.
  - The task text is the same apart from the changes above. Not the same: jiuwen's `submit_answer` refuses a first
    "Done" on a store page filtered with `?cat=`, and jiuwen grades the agent's last message when it never submits.
    These agents get neither.
- **Grounding endpoint.** UI-TARS-1.5-7B on OpenRouter is the cheapest way to start. The agents' papers used
  their own vLLM servers; check its clicks land on target in the first runs' `trajectory.jsonl`.
- **Graded tab.** It is the last tab opened, not the one the agent ended on. Through Playwright every tab reports
  `document.visibilityState` "visible" (checked headed and headless), so `grading_page()` always picks the last
  page. jiuwen_arena's check (visible and focused) picks the last tab the same way, so this is kept to match it.
  A task where the agent opens a second tab and answers from the first is graded on the second.
- **WebArena's Chromium versus this one.** WebArena's own environment uses a 1280x720 headless viewport. Here the
  page is as large as the window (1920x1080 minus the browser's toolbar). Layout-dependent tasks are rare, but
  note it.
