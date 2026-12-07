# Running WebArena & VisualWebArena with openJiuwen agent-core

Nov 17, 2026 · @kwang yang

## Brief for Claude Code

**Goal:** stand up every WebArena and VisualWebArena site on our own host, then prove the openJiuwen harness scores real tasks on them. The rest of this doc is background; treat anything marked "not run" as unverified.

**Inputs you get:** this doc, and `jiuwen_arena.zip` (put it in your working folder: `task_env.py`, `run_agent.py`, `orchestrate.py`, `README.md`, `.env.example`). Clone [web-arena-x/webarena](https://github.com/web-arena-x/webarena), [web-arena-x/visualwebarena](https://github.com/web-arena-x/visualwebarena) and [openjiuwen-ai/agent-core](https://github.com/openjiuwen-ai/agent-core) yourself.

**Decide first: AMI or self-host.** The VWA repo's `environment_docker/README.md` lists a pre-built AWS image with both benchmarks' sites (`ami-080f6d73cfce497a1`, t3a.xlarge, 1000 GB root volume). Otherwise build each site from the image tars: mirrors on Google Drive, archive.org and `metis.lti.cs.cmu.edu`. Ask me which host to use before downloading anything large.

**Sites to bring up (8):**

| Site | Port | Source (per the repos' `environment_docker/README.md`) | Post-start step |
| --- | --- | --- | --- |
| Shopping | 7770 | `shopping_final_0712.tar` | Set Magento base URL (2 commands); VWA also disables product re-indexing |
| Shopping admin | 7780 | `shopping_admin_final_0719.tar` | Set Magento base URL |
| Reddit (Postmill) | 9999 | `postmill-populated-exposed-withimg.tar` | None |
| GitLab | 8023 | `gitlab-populated-final-port8023.tar` | Set `external_url`, `gitlab-ctl reconfigure`, about 5 min to start |
| Wikipedia | 8888 | `wikipedia_en_all_maxi_2022-05.zim` + `kiwix-serve:3.3.0` | None |
| Map (OSM) | 3000 | WebArena README's map section (EC2 user-data script, about 180 GB, 60–90 min) | Check `/tile/0/0/0.png` returns 200 |
| Homepage | 4399 | `environment_docker/webarena-homepage` | Replace host name in templates |
| Classifieds | 9980 | `classifieds_docker_compose` (Drive / archive.org) | Set `CLASSIFIEDS` URL and reset token in compose file |

**Definition of done:**

- [ ] All 8 sites return HTTP 200 from the agent machine (WebArena README has the `curl` checks).
- [ ] `bash prepare.sh` writes every `.auth/*_state.json` without errors, for `DATASET=webarena` and `DATASET=visualwebarena`.
- [ ] `scripts/generate_test_data.py` produces 812 WebArena and 910 VWA task configs.
- [ ] Harness run with a real model: 5 tasks per site, `--agent browser` for WebArena and `--agent deep` for VWA, each with a non-error `score.json`.
- [ ] Reset procedure written down and tested once per site (VWA: `scripts/reset_reddit.sh`, `reset_shopping.sh`, Classifieds token reset; WebArena: remove and re-run containers).
- [ ] A short report: host specs, disk used, anything in this doc that turned out wrong.

**Open questions to answer:**

- Do the Drive / archive.org / CMU mirrors still serve every file, and how large is each?
- Do the AMIs still exist in their regions (WebArena: us-east-2)?
- Does Playwright 1.37 (evaluator venv) work over CDP against our Chrome on real sites, or must it be upgraded?
- Do real vision models pass agent-core's image probe and see screenshots in `--agent deep`?

**Don't:** expose the sites to the public internet (open only the 8 ports, to our IPs), or tune prompts on the test tasks.

## Summary

agent-core has **no built-in WebArena or VisualWebArena runner** — no adapter, config or script mentions either benchmark (checked at commit `5c7c266`, 16 Nov 2026). What it does have is a production-grade Playwright browser agent that can attach to any Chrome over CDP, and that is enough to plug it into the *official* evaluators without modifying either codebase.

The recipe: the benchmark harness prepares each task in a Chrome it can reach over CDP (login cookies, start tab, resets); the openJiuwen agent attaches to the same Chrome and works the task; the official `evaluator_router` then scores the page and answer the agent left behind. I built a small harness for this (`jiuwen_arena.zip`, sent alongside this doc) and ran it end to end against a mock site with a scripted LLM: setup, both agent modes, image delivery and all three evaluator types (`url_match`, `string_match`, `program_html`) work. It has **not** been run against the real WebArena docker sites or a real model.

Two decisions matter most:

- **WebArena → `--agent browser`** (openJiuwen's `create_browser_agent`, DOM/text-centric).
- **VisualWebArena → `--agent deep`** (a `DeepAgent` + Playwright MCP with image content turned on). Both are DeepAgents: create\_browser\_agent is create\_deep\_agent plus browser rails and tools. The difference is wiring: the browser sub-agent hides browser\_take\_screenshot unless the vision capability is on, and even then its tool results reach the model as text (the screenshot arrives as a file link, not an image). VWA needs the image itself.

## What agent-core gives you for web tasks

The relevant pieces live under `openjiuwen/harness` (package `openjiuwen` 0.1.20, Python ≥3.11 and <3.14).

| Piece | Where | What it does | Relevance |
| --- | --- | --- | --- |
| `create_browser_agent` | `harness/subagents/browser_agent.py` | A pre-configured `DeepAgent` driving the official Playwright MCP server (`npx @playwright/mcp@0.0.78`), plus helper tools: `browser_probe_interactives`, `browser_probe_cards`, `browser_batch_interact`, `browser_phase`, `browser_page_action`, `browser_recall_offload` | Main WebArena agent |
| `BrowserInstanceConfig` | `harness/tools/browser_move/playwright_runtime/config.py` | Per-agent browser identity; `driver_mode` = `managed` / `remote` / `extension`; `cdp_url` attaches to an existing Chrome | How the agent joins the harness's Chrome |
| `BrowserRuntimeRail` | same package, `runtime.py` | Asks the model for a `<browser_progress>` JSON block, tracks steps and last URL, returns `result_type` `answer` or `error` | Gives the final URL used to pick the evaluated tab |
| Capability allowlist | `browser_capabilities.py` | `core` (always) plus optional `vision` (x/y mouse), `pdf`, `devtools`, `network`, `storage`, `testing` | Keep `storage` and `network` off for benchmark runs |
| `create_deep_agent` + `McpServerConfig(include_image_content=True)` | `harness/factory.py`, `core/foundation/tool/mcp/base.py` | Generic ReAct agent; MCP image blocks become real image input for the model | VisualWebArena agent |
| `cua_agent`, `examples/mobile_gui` | `harness/subagents/cua_agent.py` | Desktop / Android GUI agents | Not needed here |
| `agent_evolving` (dataset, evaluator, trainer) | `openjiuwen/agent_evolving` | Prompt/skill evolution and RL on your own cases | Optional later: tune on WebArena train splits, never on the test set |

One thing it lacks for VWA: by default `McpServerConfig.include_image_content` is `False`, and the browser sub-agent's default tool set does not expose `browser_take_screenshot`. In my trace the browser sub-agent showed the model 20 tools and no images. That is why VWA uses the `deep` mode.

## How the integration fits together

One Chrome per task is the shared surface: the benchmark code and the openJiuwen agent never import each other, they only meet over CDP. This matters because their dependencies cannot share a virtualenv — VWA pins `openai==1.3.5`, `playwright==1.37.0`, `transformers==4.34.0` and `torch==2.0.1`, while openJiuwen needs `openai>=1.108`, `transformers>=4.52`, `mcp>=1.30` and Python ≥3.11.

Per task, `orchestrate.py` runs:

1. **Launch Chrome** with `--remote-debugging-port=<free port>` and a throwaway `--user-data-dir` (headless by default).
2. **`task_env.py prepare`** (VWA venv): renew login cookies with the official `auto_login.py`, reset Classifieds if `require_reset`, load cookies and geolocation into Chrome's default context, open the start URL(s), copy input images.
3. **`run_agent.py`** (openJiuwen venv): build the agent, attach it to `http://127.0.0.1:<port>`, send the intent, parse `<answer>…</answer>`, write `agent_result.json` (answer, last URL, result type).
4. **`task_env.py evaluate`** (VWA venv): reconnect over CDP, select the tab the agent ended on, wrap the answer in `create_stop_action`, call `evaluator_router(config)(trajectory, config, page)`, write `score.json`.
5. **Kill Chrome**, append a line to `summary.jsonl` (resumable: finished task ids are skipped on re-run).

I use the **VisualWebArena repo's evaluator for both benchmarks**: with `DATASET=webarena` it loads the original 812 WebArena tasks from `config_files/wa/test_webarena.raw.json`, and its evaluators share one signature (`trajectory, config_file, page`), so one harness covers both.

## Setup, step by step

**1. Host the sites.** Follow `environment_docker/README.md` in each repo (or the pre-built AMI in WebArena's README). Default ports:

| Site | Port | Benchmark |
| --- | --- | --- |
| Shopping (OneStopShop) | 7770 | WA + VWA |
| Shopping admin (CMS) | 7780 `/admin` | WA |
| Reddit (Postmill) | 9999 | WA + VWA |
| GitLab | 8023 | WA |
| Map (OSM) | 3000 | WA |
| Wikipedia (Kiwix) | 8888 | WA + VWA |
| Homepage | 4399 | WA + VWA |
| Classifieds | 9980 | VWA |

**2. Evaluator venv (Python 3.11; VWA rejects 3.12).**

```bash
git clone https://github.com/web-arena-x/visualwebarena ~/visualwebarena && cd ~/visualwebarena
uv venv -p 3.11 ~/venvs/vwa
VIRTUAL_ENV=~/venvs/vwa uv pip install -r requirements.txt && VIRTUAL_ENV=~/venvs/vwa uv pip install -e .
~/venvs/vwa/bin/playwright install chromium
```

**3. Agent venv.**

```bash
uv venv -p 3.11 ~/venvs/jiuwen
VIRTUAL_ENV=~/venvs/jiuwen uv pip install -U openjiuwen     # or: uv pip install -e ~/agent-core
npm i -g @playwright/mcp@0.0.78                              # Node 18+; see Gotchas on npx
```

**4. Environment.** Copy `jiuwen_arena/.env.example`, fill it in, `source` it. Besides site URLs it needs `DATASET`, `OPENAI_API_KEY` (the evaluator imports an OpenAI client at import time and uses `gpt-4-1106-preview` for `fuzzy_match`; `OPENAI_BASE_URL` is honoured), and the agent model: `MODEL_PROVIDER`, `MODEL_NAME`, `API_KEY`, `API_BASE`.

**5. Generate task configs and cookies once.**

```bash
cd ~/visualwebarena
~/venvs/vwa/bin/python scripts/generate_test_data.py   # writes config_files/wa/test_webarena/<id>.json or config_files/vwa/test_*/<id>.json
PATH=~/venvs/vwa/bin:$PATH bash prepare.sh            # .auth/*_state.json (re-done per task anyway)
```

**6. Run.**

```bash
# WebArena, first 20 tasks, text agent
python3 jiuwen_arena/orchestrate.py \
  --vwa-root ~/visualwebarena --vwa-python ~/venvs/vwa/bin/python --jiuwen-python ~/venvs/jiuwen/bin/python \
  --configs ~/visualwebarena/config_files/wa/test_webarena --start 0 --end 20 \
  --agent browser --results results/wa

# VisualWebArena Classifieds, vision agent (needs a vision-capable model)
DATASET=visualwebarena python3 jiuwen_arena/orchestrate.py ... \
  --configs ~/visualwebarena/config_files/vwa/test_classifieds --agent deep --results results/vwa_classifieds
```

Each task leaves `run.log`, `agent_task.json`, `agent_result.json` (with the raw agent output) and `score.json` in `results/<id>/`; the run prints the success rate at the end. Use `--ids 27,44` to rerun specific tasks and `--headed` to watch.

**7. Reset the sites** after a full pass: tasks post, edit, order and change settings.

## How each stage works

**Attaching the openJiuwen agent to the harness's Chrome** is one argument. `driver_mode="remote"` plus `cdp_url` makes the runtime pass `--cdp-endpoint` to Playwright MCP instead of launching its own browser; a distinct `key` per task gives the agent its own MCP server id.

```python
from openjiuwen.core.foundation.llm import init_model
from openjiuwen.harness.subagents import create_browser_agent
from openjiuwen.harness.tools.browser_move.playwright_runtime.config import BrowserInstanceConfig

model = init_model(provider="OpenAI", model_name="gpt-4.1", api_key=KEY, api_base=BASE, temperature=0)
agent = create_browser_agent(
    model, language="en", max_iterations=40,
    browser_instance=BrowserInstanceConfig(key=f"wa-{task_id}", driver_mode="remote",
                                           cdp_url="http://127.0.0.1:9222"),
)
result = await agent.invoke({"query": prompt, "conversation_id": f"wa-task-{task_id}"})
# result["output"], result["result_type"] in {"answer","error"},
# result["progress_state"]["last_page"]["url"]
```

**The vision agent** skips the browser sub-agent's preset and builds a `DeepAgent` and registers Playwright MCP itself, with images bridged to the model:

```python
from openjiuwen.core.foundation.tool import McpServerConfig
from openjiuwen.harness.factory import create_deep_agent

mcp = McpServerConfig(
    server_id=f"playwright_wa_{task_id}", server_name="playwright",
    server_path="stdio://playwright", client_type="stdio",
    params={"command": "playwright-mcp",
            "args": [f"--cdp-endpoint={cdp}", "--caps=vision"]},
    include_image_content=True,          # screenshots become image input
)
agent = create_deep_agent(model=model, system_prompt=SYSTEM, mcps=[mcp],
                          tools=[ViewTaskImageTool(image_paths)], max_iterations=40, language="en")
```

**The prompt** gives the intent, the already-open start URL(s) and the allowed sites, says to finish on the result page for navigation tasks, to answer `N/A` for impossible tasks (WebArena's unachievable-task convention), and to end with `<answer>…</answer>`. `DONE` is mapped to an empty answer.

**Scoring** needs only two things from the agent, because every WebArena evaluator reads either the last action's `answer` or the live `page`:

| `eval_types` | Reads | What the agent must do |
| --- | --- | --- |
| `string_match` (exact / must\_include / fuzzy via GPT-4) | `answer` | Put the exact value in `<answer>` |
| `url_match` | `page.url` | End on the right page |
| `program_html` | re-loads URLs on `page`, runs JS locators | Actually make the change |
| `page_image_query` (VWA only, 42 tasks) | page images + BLIP-2 captioner | Make the change; evaluator needs a GPU or slow CPU run |

`task_env.py evaluate` therefore builds `trajectory = [create_stop_action(answer)]` and picks the tab whose URL matches the agent's reported last URL (else the last open tab). Dropping the step-by-step trajectory is fine: no evaluator reads earlier steps.

## VisualWebArena specifics

VWA has 910 tasks (Classifieds 234, plus Shopping and Reddit); 346 of them come with input images, all stored as local paths under `environment_docker/webarena-homepage/static/input_images/`. The agent has to see two kinds of image: those **task inputs**, and the **pages** themselves.

- **Task images** — `prepare` copies them into the task folder; `run_agent.py` registers a `view_task_image(index)` tool that returns them in `ToolOutput.data["multimodal"]` as data URLs, which agent-core forwards as an image message after the tool result. It must be a `Tool` subclass: a `@tool` function's return value was serialised to plain data in my test and the image was dropped.
- **Page screenshots** — only reach the model with `include_image_content=True` on the Playwright MCP config, i.e. `--agent deep`. With it, `browser_take_screenshot` results arrived as `image_url` parts in the request (verified).
- **Vision model check** — at start-up agent-core sends a one-off probe (a small red PNG, expects the word "red"). A model that fails it is treated as image-blind and images are not sent. Use a real vision model (GPT-4.1/4o, Gemini, Qwen-VL, Claude) and check `run.log` if images seem missing.
- **`--caps=vision`** adds x/y mouse tools for targets that only exist visually; the system prompt tells the model to prefer snapshot refs.
- **Resets** — 62 VWA tasks set `require_reset`; `prepare` resets Classifieds through its token endpoint, as the official code does. Shopping and Reddit have no reset hook: run their state-changing tasks on a fresh container, or accept drift.
- **`page_image_query` evals** load BLIP-2 (`Salesforce/blip2-flan-t5-xl`, about 12 GB VRAM in fp16) inside `evaluate`. Without a GPU it runs on CPU very slowly.

## Gotchas and validity caveats

- **Slow `npx` start.** Launching `npx -y @playwright/mcp@0.0.78` cost about 71 s per task in my sandbox (the stdio connect waited on package resolution). With a global install and `PLAYWRIGHT_MCP_COMMAND=$(command -v playwright-mcp)` plus `PLAYWRIGHT_MCP_ARGS=""`, agent start-up dropped to 1–2 s.
- **Shutdown noise.** The deep mode raised `RuntimeError: Attempted to exit cancel scope in a different task` while the MCP stdio client closed. `run_agent.py` writes its result before shutdown and ignores that error; old Playwright 1.37 also prints harmless `Connection closed` futures on CDP detach.
- **Two Playwright versions on one Chrome.** Playwright 1.37 (evaluator) and the MCP server's newer Playwright both attached to current Google Chrome without trouble in my test. If you hit protocol errors, upgrade Playwright in the VWA venv first.
- **Cookies, not full storage state.** `prepare` loads the `cookies` of each auth file into Chrome's default context; localStorage from the storage state is not restored (WebArena logins are cookie-based).
- **No external internet.** WebArena assumes the agent stays on the sandbox. In deep mode set `WA_ALLOWED_ORIGINS` to the site origins (passed as Playwright MCP `--allowed-origins`). The browser mode has no such switch in my harness; the prompt restricts it.
- **Don't widen the tool set.** Leave the `storage` and `network` capabilities off: cookie or request-mock tools would let an agent bypass the UI. `core` already includes `browser_evaluate` / `browser_run_code` (arbitrary page JS), which some leaderboards disallow — decide and report it.
- **Comparability.** The official numbers use 30 steps per task; the harness defaults to `max_iterations=40` ReAct turns, and the browser agent's helper tools batch several actions per turn. Report your limits, model and agent mode next to scores.
- **Judge dependency.** `fuzzy_match` and `ua_match` call `gpt-4-1106-preview`. If that model is unavailable on your account, point `OPENAI_BASE_URL` at a compatible endpoint and say which judge you used.
- **Parallelism.** Each task gets its own Chrome and port, so several orchestrators can run at once on disjoint task ranges, but tasks that write to the same site can still interfere. Run write-heavy sites serially.

## Alternatives

| Route | How openJiuwen fits | When to choose it |
| --- | --- | --- |
| **This harness** (official evaluators over CDP) | Uses openJiuwen's own browser stack unchanged | You want to measure openJiuwen's browser agent as it ships |
| **BrowserGym / AgentLab** (`browsergym-webarena`, `browsergym-visualwebarena`; `WA_` / `VWA_` env prefixes) | BrowserGym owns the browser and its action space, so you would wrap an openJiuwen `ReActAgent`/LLM as an AgentLab agent emitting BrowserGym actions; the Playwright MCP browser agent does not plug in | Parallel runs, leaderboard-style reporting, many benchmarks under one API. The WebArena README now recommends AgentLab for new experiments |
| **WebArena-Verified** (ServiceNow, `pip install webarena-verified`) | Its evaluators score the agent's response and captured network traces, so any agent can be scored | You want the re-audited 812 tasks (or the 258-task hard subset) with less brittle string matching |

The [WebArena README](https://github.com/web-arena-x/webarena) notes that AgentLab adds parallel experiments via BrowserGym and unified leaderboard reporting. [WebArena-Verified](https://github.com/ServiceNow/webarena-verified) keeps the original containers but re-audits every task, reference answer and evaluator.

## What was tested, and sources

Tested in a Linux sandbox (Python 3.13 for openJiuwen built from agent-core `main`, Python 3.11 for VWA with its full `requirements.txt`, Google Chrome headless). A local static site stood in for the WebArena sites, and a scripted OpenAI-compatible server stood in for the model (navigate → view image / screenshot → answer).

| Check | Result |
| --- | --- |
| `prepare` → agent → `evaluate` with real openJiuwen agent, `--agent browser` | 3/3 mock tasks scored 1.0 (`url_match`, `string_match`, `program_html`) |
| Same with `--agent deep` | 3/3 scored 1.0 |
| Task image reaches model (deep mode) | Yes, as `image_url` part after `view_task_image` |
| Screenshot reaches model (deep mode) | Yes, after `browser_take_screenshot` |
| Images in browser-sub-agent mode | No: screenshot tool not exposed, tool results arrive as text |
| Real WebArena / VWA sites, real LLM | Not run |

Next step: run 10–20 tasks per site against your docker hosts with `--headed` on a few, read `agent_result.json` for failures, and only then launch full passes.

**Sources**

- [openjiuwen-ai/agent-core](https://github.com/openjiuwen-ai/agent-core) — `harness/subagents/browser_agent.py`, `harness/tools/browser_move/`, `harness/factory.py`, `core/foundation/tool/mcp/base.py`, `docs/en/2.Development Guide/API Docs/openjiuwen.harness/subagents/browser_agent.md`
- [web-arena-x/webarena](https://github.com/web-arena-x/webarena) — README, `browser_env/env_config.py`, `evaluation_harness/`
- [web-arena-x/visualwebarena](https://github.com/web-arena-x/visualwebarena) — README, `run.py`, `browser_env/envs.py`, `evaluation_harness/evaluators.py`, `config_files/`
- [browsergym-webarena on PyPI](https://pypi.org/project/browsergym-webarena/) and [browsergym-visualwebarena](https://pypi.org/project/browsergym-visualwebarena)
- [ServiceNow/webarena-verified](https://github.com/ServiceNow/webarena-verified)
