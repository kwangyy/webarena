# jiuwen_arena — run WebArena / VisualWebArena with openJiuwen agent-core

Three small scripts that put an openJiuwen agent into the official WebArena / VisualWebArena
evaluation loop without touching either codebase:

| Script | Runs in | Does |
|---|---|---|
| `task_env.py prepare` | VWA venv (py3.10/3.11) | fresh auto-login cookies, Classifieds reset, geolocation, opens the task's start tab(s) in a Chrome reached over CDP, copies input images |
| `run_agent.py` | openJiuwen venv (py3.11–3.13) | attaches an openJiuwen agent to that Chrome over CDP, runs the intent, writes `agent_result.json` (answer, final URL) |
| `task_env.py evaluate` | VWA venv | rebuilds the STOP action from the answer, picks the final page, calls the official `evaluator_router` → `score.json` |
| `orchestrate.py` | any python3 | per task: fresh Chrome → prepare → agent → evaluate → kill Chrome; appends to `summary.jsonl`, resumable |

The two venvs are separate on purpose: VWA pins `openai==1.3.5`, `playwright==1.37`, `transformers==4.34`,
`torch==2.0.1`; openJiuwen needs `openai>=1.108`, `transformers>=4.52`, `mcp>=1.30`, Python ≥3.11.

## Agent modes (`--agent`)

* `browser` (default) — `openjiuwen.harness.subagents.create_browser_agent`: Playwright MCP + compact probes,
  batch interactions, progress/completion tracking. DOM/text only — it does not show screenshots to the model.
  Good fit for WebArena.
* `deep` — `create_deep_agent` + the official Playwright MCP with `include_image_content=True` and `--caps=vision`.
  Screenshots and the task's input images reach the model as real image input. Use this for VisualWebArena
  (needs a vision-capable model).

## Quick start

```bash
# 1) VWA venv (evaluator for BOTH datasets)
git clone https://github.com/web-arena-x/visualwebarena && cd visualwebarena
uv venv -p 3.11 ~/venvs/vwa && VIRTUAL_ENV=~/venvs/vwa uv pip install -r requirements.txt && VIRTUAL_ENV=~/venvs/vwa uv pip install -e .
~/venvs/vwa/bin/playwright install chromium

# 2) openJiuwen venv
uv venv -p 3.11 ~/venvs/jiuwen && VIRTUAL_ENV=~/venvs/jiuwen uv pip install -U openjiuwen   # or: pip install -e path/to/agent-core
npm i -g @playwright/mcp@0.0.78            # avoids a slow `npx` resolve on every task

# 3) site URLs + judge key (see .env.example), then generate configs once
source jiuwen_arena/.env                    # DATASET, site URLs, OPENAI_API_KEY, MODEL_*, ...
cd visualwebarena && ~/venvs/vwa/bin/python scripts/generate_test_data.py && bash prepare.sh

# 4) run
python3 jiuwen_arena/orchestrate.py \
  --vwa-root ~/visualwebarena --vwa-python ~/venvs/vwa/bin/python --jiuwen-python ~/venvs/jiuwen/bin/python \
  --configs ~/visualwebarena/config_files/vwa/test_classifieds --agent deep --start 0 --end 20 \
  --results results/vwa_classifieds
```

For WebArena use `DATASET=webarena`, the seven WebArena URLs, `--configs .../config_files/wa/test_webarena`
and (usually) `--agent browser`.

Reset the sites (docker) after a full pass: tasks mutate GitLab, Reddit, the shop and the CMS.
