# Resuming the shopping_admin benchmark on another machine

State when stopped (2026-12-15 23:54 UTC): 131 of 2184 task runs done, all in combination 1
(agent_s3, no skills, pass a). Stopped by the driver because the model provider returned HTTP 429
for 5 runs in a row. The key itself was fine ($978 left of a $2000 limit).

| Combination | Pass a | Pass b |
|---|---|---|
| agent_s3 noskills | readers 91/91 run (61 passed); writers 40/91 run (26 passed) | not started |
| os_symphony, vlaa_gui noskills; all three with skills | not started | not started |

## Protocol (unchanged from the original request)
Six combinations in order: agent_s3, os_symphony, vlaa_gui without skills, then the same three with
`--skills-dir jiuwen_skills`. Each gets passes a and b. Each pass: reset shopping_admin, run the 91 readers
3 at a time, then the 91 writers one at a time. Task lists: `results/other_agents/shopping_admin_{readers,writers}.txt`
(91 + 91; 759 and 760 excluded). The 26 LLM-graded tasks (fuzzy_match) are listed in `shopping_admin_fuzzy.txt`
(rebuild with the step 3 script plus `[t["task_id"] for t in only if "fuzzy_match" in (t["eval"].get("reference_answers") or {})]`).

## 1. Machine fixes needed beyond the original setup list
- `sudo apt-get install -y python3-tk`. Without it, `import pyautogui` exits silently (mouseinfo calls sys.exit),
  every agent dies at step 1, and 2 extra desktop tests fail (expect 34 passed, 1 failed).
- Only if the kernel has no IPv6 (`ls /proc/net/if_inet6` fails): nginx in `shopping_admin_final_0719` won't start
  (`listen [::]:80`). Fix: tag the original `:orig`, `docker create` a container, `docker cp` out
  `/etc/nginx/http.d/default.conf` and `/etc/nginx/conf.d/default.conf`, delete the `listen [::]` lines, copy them back,
  then `docker commit` as `shopping_admin_final_0719:latest`. The container is never started, so no data changes.
- WebArena's Playwright needs Chromium build 1055: `webarena/.venv/bin/python -m playwright install chromium`.
- NLTK punkt behind a proxy: set `NLTK_ALLOW_PROXIED_URLOPEN=1` for the download.

## 2. Restore the finished runs from this branch
```bash
cd ~/webarena && mkdir -p results/other_agents
for f in <branch>/runs/shopping_admin/logs/*.tgz; do tar -xzf "$f" -C results/other_agents; done
```
Each run folder gets `result.json`, `trajectory.jsonl`, `agent.log`, `instruction_full.txt` and `run_task.log`.
`results.jsonl` holds the same scores in compact form.

**Pass a writers must be rerun:** they changed the site cumulatively on the old machine. A fresh site
would grade writer 41+ against a different store, and writer 504 was cut off by the 429s mid-run. Delete them:
`rm -rf results/other_agents/agent_s3/*_sa_noskills_a_w`. Keep the pass a readers: they ran on a freshly reset
site and readers don't change it.

## 3. Run with the driver (tools/ on this branch)
`tools/driver.py` resumes from disk: it skips any task with a `result.json`, resets the site at the start of each
pass (marker files in `state/`), retries Chrome startup crashes (up to 2 times), reruns readers that were cut off,
redoes a pass's writers from a reset if a writer was cut off, never retries a writer that ran without a result
(marks it "gave up"), and stops after 5 runs in a row with "no model call succeeded" (writes `state/STOP`, exit 3).
Exit codes: 0 = chunk done, 10 = all done, 3 = model down, 4 = reset failed.

Paths are hardcoded: `HOME=/root/sa_driver` in driver.py, publish.py and chunk.sh (`STATE` in report.py),
and the repo at `~/webarena`. Copy `tools/*` to `/root/sa_driver/`, or edit those constants.
`ensure_docker()` uses `sudo dockerd`; if Docker runs as a service there, it is already up and that step is skipped.
On a machine that stays on, run one long chunk instead of hourly ones:
```bash
LAUNCH_WINDOW=100000000 setsid nohup python3 /root/sa_driver/driver.py > /root/sa_driver/chunk_last.log 2>&1 < /dev/null &
```
The pass a reset marker is not on the new machine, so the driver resets the site first, then runs the 91 pass a writers.
`report.py` prints the per-pass table (readers, writers, total, timeouts, stopped early, gave up, median seconds),
the averages of passes a and b, and the LLM-graded tasks. `publish.py` pushes compact results and incremental log
archives to `other-agents-runs`. It needs a worktree of that branch at `/root/runs_branch`
(`git worktree add /root/runs_branch other-agents-runs`), and it refuses to commit anything that looks like a key.

## 4. Before resuming
- Check the model answers: `run_task.py 41 --agent agent_s3 --tag smoke2` should give score 1.0 and "hollister".
  If it is 429 again, wait.
- Cost: about $0.15 per task run so far, so the remaining ~2,100 runs come to about $310.
- Speed: about 17 readers per hour (3 in parallel) and 3 to 8 writers per hour (one at a time).
  At that pace, the 11.5 passes left take about 6 to 7 days of running.

## 5. Findings so far (for the final report)
- deepseek-v4.1-flash often returns empty content: 746 "Response from agent should not be None" retries in the
  first 94 runs. These retries are the main cause of the 30-minute timeouts (13% of runs, usually after only 30–60 steps).
- WebArena's grader gives credit to empty answers on unachievable tasks: for `fuzzy_match: "N/A"` it falls back to the
  LLM `ua_match` (evaluators.py:152–163), and gpt-4.1 accepted an empty answer. This happened on tasks 247 and 491
  (both timeouts, both scored 1.0). Report these cases separately; the grading itself was not changed.
- Chrome exits at startup in about 4% of launches. The driver retries, and the retry has always worked.
- The OpenRouter key was swapped mid-run on 2026-12-15, so usage before and after the whole run can't be compared.
  The first key was at $12.58 before the run.
- `test_setup_opens_start_tabs_with_cookies` fails by design (the grader uses the last tab opened, as in jiuwen_arena).
- Per-chunk notes are in `notes/`; the driver's full log is `driver.log`.
