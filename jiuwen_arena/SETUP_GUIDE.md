# Setting up WebArena: the sites on a server and the runner on your laptop

WebArena has two halves:

- **The server** runs the websites in Docker. Each site is one container built from a published image.
- **The client** (your laptop, in WSL or Linux) runs the agent, a Chromium browser and the graders. It reaches the sites over HTTP.

```
 laptop (client)                                server (Docker host)
 ┌──────────────────────────────┐   HTTP     ┌────────────────────────────────┐
 │ run_task.py  (.venv, py3.10) │ ─────────▶ │ shopping        :7770          │
 │   browser + graders          │            │ shopping_admin  :7780 (/admin) │
 │ openjiuwen_agent.py          │            │ forum (reddit)  :9999          │
 │   (.venv-agent, py3.12)      │            │ gitlab          :8023          │
 └──────────────────────────────┘   SSH      │ wikipedia       :8888          │
   reset_sites.sh ─────────────────────────▶ │ map             :3000          │
                                             └────────────────────────────────┘
```

Throughout, replace `<host>` with the server's public IP or hostname. For example, `157.230.85.206`.

---

## Part 1: the server

### 1.1 What you need

- A Linux server with Docker, reachable over SSH as a user who can run `docker`.
- **Open inbound ports:** 22 (SSH), plus each site's port: 7770, 7780, 9999, 8023, 8888 and 3000.
- **Disk:** each loaded image is large. The shopping image alone is **141 GB** once loaded, and loading briefly needs space for the tar as well as the image.

On a server with limited disk, such as our 581 GB one, run **one site at a time**:

1. Download the site's tar.
2. `docker load` it.
3. Delete the tar.
4. Run and test that site.
5. When you move on to the next site, remove this site's container and image.

Check space before each download:

```bash
df -h /
docker images
docker system df
```

**Work only with these sites' own containers and images:** `shopping`, `shopping_admin`, `forum`, `gitlab`, `wikipedia` and the map. Other services may share the server; never run `docker system prune` or stop containers you don't own.

### 1.2 Downloading images: always on the server

Download directly on the server, never on the laptop. Use `nohup` or `tmux` so a dropped SSH session doesn't kill the download, and `wget -c` so it can resume:

```bash
mkdir -p ~/webarena-images && cd ~/webarena-images
nohup wget -c --progress=dot:giga <URL> > download.log 2>&1 &
tail -f download.log
```

Each site below lists its mirrors. The CMU (`metis.lti.cs.cmu.edu`) and archive.org mirrors are the easiest to fetch with `wget`. Google Drive links need a browser or `gdown`.

### 1.3 Shopping (customer store), port 7770

**Image:** `shopping_final_0712`. **Mirrors:**
- http://metis.lti.cs.cmu.edu/webarena-images/shopping_final_0712.tar
- https://archive.org/download/webarena-env-shopping-image

```bash
cd ~/webarena-images
wget -c http://metis.lti.cs.cmu.edu/webarena-images/shopping_final_0712.tar
docker load --input shopping_final_0712.tar && rm shopping_final_0712.tar   # free the space once loaded

docker run --name shopping -p 7770:80 -d shopping_final_0712
sleep 60   # Magento needs about a minute to start

# Tell Magento its public address (no trailing slash in the first command)
docker exec shopping /var/www/magento2/bin/magento setup:store-config:set --base-url="http://<host>:7770"
docker exec shopping mysql -u magentouser -pMyPassword magentodb -e 'UPDATE core_config_data SET value="http://<host>:7770/" WHERE path = "web/secure/base_url";'
docker exec shopping /var/www/magento2/bin/magento cache:flush
```

**Check:** `curl -s -o /dev/null -w "%{http_code}\n" http://<host>:7770` should print `200`.

**Logins:**
- Customer: `emma.lopez@gmail.com` / `Password.123`.
- The store's own admin page at `:7770/admin`, which the graders use: `admin` / `admin1234`.

### 1.4 Shopping admin (CMS), port 7780

**Image:** `shopping_admin_final_0719`. **Mirrors:**
- http://metis.lti.cs.cmu.edu/webarena-images/shopping_admin_final_0719.tar
- https://archive.org/download/webarena-env-shopping-admin-image

```bash
wget -c http://metis.lti.cs.cmu.edu/webarena-images/shopping_admin_final_0719.tar
docker load --input shopping_admin_final_0719.tar && rm shopping_admin_final_0719.tar

docker run --name shopping_admin -p 7780:80 -d shopping_admin_final_0719
sleep 60

# Stop Magento from forcing a password change
docker exec shopping_admin php /var/www/magento2/bin/magento config:set admin/security/password_is_forced 0
docker exec shopping_admin php /var/www/magento2/bin/magento config:set admin/security/password_lifetime 0

docker exec shopping_admin /var/www/magento2/bin/magento setup:store-config:set --base-url="http://<host>:7780"
docker exec shopping_admin mysql -u magentouser -pMyPassword magentodb -e 'UPDATE core_config_data SET value="http://<host>:7780/" WHERE path = "web/secure/base_url";'
docker exec shopping_admin /var/www/magento2/bin/magento cache:flush
```

**Check:** `http://<host>:7780/admin` should show the admin login. **Login:** `admin` / `admin1234`.

### 1.5 Forum (Reddit-like Postmill), port 9999

**Image:** `postmill-populated-exposed-withimg`. **Mirrors:**
- http://metis.lti.cs.cmu.edu/webarena-images/postmill-populated-exposed-withimg.tar
- https://archive.org/download/webarena-env-forum-image

```bash
wget -c http://metis.lti.cs.cmu.edu/webarena-images/postmill-populated-exposed-withimg.tar
docker load --input postmill-populated-exposed-withimg.tar && rm postmill-populated-exposed-withimg.tar

docker run --name forum -p 9999:80 -d postmill-populated-exposed-withimg

# Lift the 3-posts-per-hour limit for the agents' account (redo after every reset)
docker exec -u postgres forum psql postmill -qAt -c "UPDATE users SET trusted = true WHERE username = 'MarvelsGrantMan136'"
```

**Check:** `curl -s -o /dev/null -w "%{http_code}\n" http://<host>:9999` should print `200`. The agents log in as `MarvelsGrantMan136`.

### 1.6 GitLab, port 8023

**Image:** `gitlab-populated-final-port8023`. **Mirrors:**
- http://metis.lti.cs.cmu.edu/webarena-images/gitlab-populated-final-port8023.tar
- https://archive.org/download/webarena-env-gitlab-image

```bash
wget -c http://metis.lti.cs.cmu.edu/webarena-images/gitlab-populated-final-port8023.tar
docker load --input gitlab-populated-final-port8023.tar && rm gitlab-populated-final-port8023.tar

docker run --name gitlab -d -p 8023:8023 gitlab-populated-final-port8023 /opt/gitlab/embedded/bin/runsvdir-start

# Wait until the container reports healthy (1-5 minutes)
until [ "$(docker inspect -f '{{.State.Health.Status}}' gitlab)" = healthy ]; do sleep 10; done

docker exec gitlab update-permissions
docker exec gitlab sed -i "s|^external_url.*|external_url 'http://<host>:8023'|" /etc/gitlab/gitlab.rb
docker exec gitlab gitlab-ctl reconfigure
```

**Check:** `http://<host>:8023/explore` should load. The agents log in as `byteblaze`.

If GitLab returns **502** after a restart, clear its stale Postgres lock:

```bash
docker exec gitlab rm -f /var/opt/gitlab/postgresql/data/postmaster.pid
docker exec -u gitlab-psql gitlab /opt/gitlab/embedded/bin/pg_resetwal -f /var/opt/gitlab/postgresql/data
docker exec gitlab gitlab-ctl restart
```

### 1.7 Wikipedia (Kiwix), port 8888

Wikipedia is read-only and never needs a reset. It uses a `.zim` data file instead of an image tar.

```bash
mkdir -p ~/webarena-images/wiki && cd ~/webarena-images/wiki
wget -c http://metis.lti.cs.cmu.edu/webarena-images/wikipedia_en_all_maxi_2022-05.zim
docker run -d --name=wikipedia --volume=$HOME/webarena-images/wiki/:/data -p 8888:80 \
  ghcr.io/kiwix/kiwix-serve:3.3.0 wikipedia_en_all_maxi_2022-05.zim
```

**Check:** `http://<host>:8888/wikipedia_en_all_maxi_2022-05/A/User:The_other_Kiwix_guy/Landing` should load.

### 1.8 Map (OpenStreetMap), port 3000

The map is the biggest site: about 1.5–2 days to build and about 230 GB on disk. Its original data source has been offline since November 2026, so follow **[MAP_SITE_SETUP.md](MAP_SITE_SETUP.md)**, which has the full procedure we used. The map is read-only and never needs a reset.

### 1.9 Resetting a site between runs

Tasks change the sites: they place orders, edit addresses and create posts. Reset a site before each pass by replacing its container with a fresh one from the image.

From the **laptop**, the reset script does all of it over SSH, including the base-URL and trusted-account steps:

```bash
WEBARENA_SSH=root@<host> jiuwen_arena/reset_sites.sh shopping
WEBARENA_SSH=root@<host> jiuwen_arena/reset_sites.sh shopping_admin forum gitlab
```

It touches only the named containers. To do the same by hand on the server, for example for shopping:

```bash
docker stop shopping && docker rm shopping
docker run --name shopping -p 7770:80 -d shopping_final_0712
# then repeat the base-URL commands from 1.3
```

### 1.10 Taking a site down to free disk

```bash
docker stop forum && docker rm forum
docker rmi postmill-populated-exposed-withimg   # only if you will re-download it later
df -h /
```

### 1.11 Testing every site at once

```bash
H=<host>
for p in 7770 7780 9999 8023 8888 3000; do
  echo "$p: $(curl -s -o /dev/null -w '%{http_code}' http://$H:$p)"
done
```

---

## Part 2: the client (your laptop)

### 2.1 Prerequisites

- **WSL2 (Ubuntu) or Linux.** All commands run from the repository root.
- **`uv`**, for the Python virtual environments.
- **Node.js** with `npx` on the PATH. The agent starts Playwright MCP with it.
- **SSH key access** to the server, for `reset_sites.sh`:
  ```bash
  ssh-copy-id root@<host>
  ssh -o BatchMode=yes root@<host> 'docker ps'   # should list containers without asking for a password
  ```

### 2.2 Get the code

```bash
git clone <repo-url> webarena && cd webarena
```

### 2.3 WebArena's environment (browser host and graders, Python 3.10)

```bash
uv venv -p 3.10 .venv
uv pip install --python .venv/bin/python -r requirements.txt python-dotenv pytest pytest-asyncio
uv pip install --python .venv/bin/python -e .
.venv/bin/python -c "import nltk, sys; [nltk.download(r, download_dir=sys.prefix + '/nltk_data') for r in ('punkt', 'punkt_tab')]"
```

Don't skip the NLTK step. The `must_include` grader needs `punkt_tab`; without it, every such grade fails with a `LookupError` and scores 0.

### 2.4 The agent's environment (Python 3.12)

```bash
uv venv -p 3.12 .venv-agent
uv pip install --python .venv-agent/bin/python -r jiuwen_arena/requirements-agent.txt
npx -y playwright install chromium
```

### 2.5 The `.env` file

Create `.env` in the repository root. **Never commit it**: it holds API keys.

```bash
# Sites
SHOPPING=http://<host>:7770
SHOPPING_ADMIN=http://<host>:7780/admin
REDDIT=http://<host>:9999
GITLAB=http://<host>:8023
MAP=http://<host>:3000
WIKIPEDIA=http://<host>:8888/wikipedia_en_all_maxi_2022-05/A/User:The_other_Kiwix_guy/Landing
HOMEPAGE=http://<host>:4399

# The agent's model, via OpenRouter
OPENROUTER_API_KEY=<your key>
OPENROUTER_API_BASE=https://openrouter.ai/api/v1
MODEL_NAME=<model id, e.g. deepseek/deepseek-v4.1-flash>

# The judge model for the fuzzy_match / N/A graders.
# Official WebArena uses gpt-4-1106-preview. Pick a model your provider still serves:
# if it has been retired, every fuzzy-match grade crashes.
GRADER_MODEL=<judge model id>
OPENAI_API_KEY=<key, if the judge is called through OpenAI directly>
```

The site URLs must use the same `<host>` as the base URLs you set on the server. Magento redirects any other host name.

### 2.6 Check the setup

```bash
.venv/bin/python -m pytest tests/test_jiuwen_arena.py
.venv-agent/bin/python -m pytest -p no:cacheprovider --noconftest tests/test_jiuwen_arena_agent.py

# One quick real task (task 27 is a read-only Reddit task; pick one for a site you have up)
.venv/bin/python jiuwen_arena/run_task.py 27 --tag smoke
cat results/jiuwen_arena/27_smoke/result.json
```

---

## Part 3: running tasks

```bash
# Single task
.venv/bin/python jiuwen_arena/run_task.py 48 --tag try1

# Several tasks, or a whole site, in parallel
.venv/bin/python jiuwen_arena/run_parallel.py --tag try1 48 49 50
.venv/bin/python jiuwen_arena/run_parallel.py --tag shop --site shopping --max-parallel 3

# Task list from a file (one task id per line)
.venv/bin/python jiuwen_arena/run_parallel.py --tag try1 --task-file my_tasks.txt
```

**A full site in two passes**, the way our reported numbers were produced:

```bash
jiuwen_arena/run_site_passes.sh <reset-name> <tag-prefix> <readers-file> <writers-file>
# e.g.
jiuwen_arena/run_site_passes.sh shopping shopping187 \
  results/jiuwen_arena/shopping_readers.txt results/jiuwen_arena/shopping_writers.txt
```

- Each pass resets the site, runs the read-only tasks 3 at a time, then runs the site-changing tasks one at a time.
- Task files list **one id per line**.
- A full shopping pass of 187 tasks takes about **3 hours**.

**Results** go to `results/jiuwen_arena/<task_id>_<tag>/`:
- `result.json`: score, status, answer, and `grade_error` if the grader crashed.
- `answer.json`
- `trajectory.pretty.json`: the agent's full reasoning and actions.
- `final_url.txt`

Each batch also writes a scoreboard to `results/jiuwen_arena/_parallel_logs_<tag>/scoreboard.json`.

---

## Part 4: troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Magento redirects to another host, or keeps answering 302 | Base URL not set after a fresh container | Rerun the base-URL commands, or use `reset_sites.sh` |
| `grade_error: AssertionError` on shopping order or review tasks | A task changed the store's admin password, so the grader's REST login fails | Reset shopping. Keep tasks from opening the admin panel |
| Every fuzzy-match grade crashes, "model is no longer available" | `GRADER_MODEL` was retired by the provider | Point `GRADER_MODEL` at a model that is still served |
| `LookupError: punkt_tab` | NLTK data missing | Rerun the NLTK line in 2.3 |
| Forum: "You cannot post more" | The account isn't trusted after a reset | Run the `trusted = true` command in 1.5 |
| GitLab 502 | Stale Postgres lock after a restart | See the commands in 1.6 |
| `run_parallel.py: error: no tasks given` | Task file has ids on one line | Put one id per line |
| SSH drops during a long download or reset | Session timeout | Use `nohup`/`tmux`. Rerun `reset_sites.sh <site>`, which is safe to repeat |
