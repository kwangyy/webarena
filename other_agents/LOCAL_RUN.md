# Running other_agents on this PC (sites at localhost)

Notes from 2026-12-08/09 for the first local run: the WebArena sites in Docker on the same machine, the harness in
WSL2. None of this has been run end to end yet.

## 0. Linux side (one time)

- WSL2 Ubuntu (`wsl --install -d Ubuntu` from Windows) and Docker Desktop with WSL integration on for that distro.
  Containers published by Docker Desktop are reachable at `localhost` from inside WSL2.
- The harness needs Linux: Xvfb, X screenshots, `pyautogui`, and venvs with `bin/python`.
- Work in the WSL filesystem. The `other_agents` work is not committed yet, so copy it rather than cloning
  (or run from `/mnt/d`, slower):

  ```bash
  rsync -a --exclude '.venv*' --exclude webarena --exclude agent-s /mnt/d/webarena/webarena/ ~/webarena/ && cd ~/webarena
  ```

  The `.sh` files are LF (`.gitattributes`), so they run as they are.

## 1. Code and environments

```bash
./setup_server.sh                     # clones webarena + the 3 agents at the pinned commits
sudo apt-get install -y xvfb xclip tesseract-ocr fonts-liberation fonts-noto-color-emoji
npx -y playwright install --with-deps chromium
cd webarena && uv venv -p 3.10 .venv && uv pip install --python .venv/bin/python -r requirements.txt python-dotenv pytest \
  && uv pip install --python .venv/bin/python -e . \
  && .venv/bin/python -c "import nltk, sys; [nltk.download(r, download_dir=sys.prefix + '/nltk_data') for r in ('punkt', 'punkt_tab')]" && cd ..
other_agents/setup_agents.sh agent_s3  # one agent first
```

## 2. The sites

Start with the forum only: task 27 (the smoke test) is a reddit task graded by `string_match`.

```bash
wget http://metis.lti.cs.cmu.edu/webarena-images/postmill-populated-exposed-withimg.tar
docker load --input postmill-populated-exposed-withimg.tar
WEBARENA_SSH=local other_agents/reset_sites.sh forum   # starts it and trusts the forum account
```

Other sites: `docker load` each image once (links in `webarena/environment_docker/README.md`), then
`WEBARENA_SSH=local other_agents/reset_sites.sh shopping` (or `shopping_admin`, `gitlab`) starts it and sets its
host name to `localhost`.

- Every site must be told the host the `.env` URLs use, or it redirects elsewhere: Magento's base URL (shopping,
  shopping_admin), GitLab's `external_url`. `reset_sites.sh` does both; `WEBARENA_HOST` overrides `localhost`.
- Homepage (4399): replace `<your-server-hostname>` in `webarena-homepage/templates/index.html`, then
  `flask run --host=0.0.0.0 --port=4399` (environment_docker README).
- Wikipedia (8888): kiwix-serve with the downloaded `.zim`; nothing to set.
- Map (3000): needs its own backend (`jiuwen_arena/MAP_SITE_SETUP.md` on the jiuwen-agent branch). Skip unless
  running map tasks.
- A task only logs in to and visits its own sites, so the other containers can stay off. All of them together:
  about 180 GB to download; WebArena suggests 4 vCPUs and 16 GB RAM. GitLab and the two Magento stores are the heavy
  ones.
- `export WEBARENA_SSH=local` before `run_site_passes.sh` too, since it calls `reset_sites.sh`.

## 3. `.env` in the repository root

Use `localhost` everywhere; don't mix it with `127.0.0.1` (cookies and Magento's redirects compare host names).

```bash
# The sites: all 7 are required, even for one site's tasks
SHOPPING=http://localhost:7770
SHOPPING_ADMIN=http://localhost:7780/admin
REDDIT=http://localhost:9999
GITLAB=http://localhost:8023
MAP=http://localhost:3000
WIKIPEDIA=http://localhost:8888/wikipedia_en_all_maxi_2022-05/A/User:The_other_Kiwix_guy/Landing
HOMEPAGE=http://localhost:4399

# The agent's model (must take images)
OPENROUTER_API_KEY=<OpenRouter key>
MODEL_NAME=anthropic/claude-opus-5

# The judge for fuzzy_match / ua_match, through OpenRouter. WebArena's graders use openai==0.27.0, which reads
# OPENAI_API_BASE; run_task.py loads .env before importing them.
OPENAI_API_KEY=<OpenRouter key>
OPENAI_API_BASE=https://openrouter.ai/api/v1
GRADER_MODEL=openai/gpt-4.1    # use the same judge as the jiuwen runs, for comparable scores
```

Everything else has a default: `OPENROUTER_API_BASE`, the grounding model (`bytedance/ui-tars-1.5-7b` on
OpenRouter with the same key), `GROUNDING_WIDTH`/`HEIGHT` (1920x1080). Without `GRADER_MODEL` the graders use the
retired `gpt-4-1106-preview` and fuzzy-match grades fail. The OpenRouter judge path has not been tried yet: check
`grade_error` in the first fuzzy-match task's `result.json`.

## 4. Check, then run

```bash
webarena/.venv/bin/python -m pytest other_agents/tests/test_harness.py other_agents/tests/test_desktop.py
echo '{"actions": [], "answer": "0"}' > /tmp/noop.json
SCRIPTED_ACTIONS=/tmp/noop.json webarena/.venv/bin/python other_agents/run_task.py 27 --agent scripted --tag smoke
webarena/.venv/bin/python other_agents/run_task.py 27 --agent agent_s3 --tag smoke --watch
```

- The tests need no sites or model. `test_desktop.py` has never been run (needs Linux with Xvfb).
- The scripted run needs no model: it checks login, display, answer and grading against the local forum.
- `--watch` prints a URL; open it in the Windows browser.

## Not yet tried

- `test_desktop.py`, any run against real sites, any run with a real model.
- `reset_sites.sh` with `WEBARENA_SSH=local` against real Docker (checked only with stub `docker`/`curl`/`ssh`:
  the same 35 commands as ssh mode). Its shopping, shopping_admin and gitlab steps have never run from the script
  in either mode.
- The judge through OpenRouter.
