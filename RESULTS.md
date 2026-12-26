# No-skills runs: harness comparison

Built 2026-12-25 from ALL_RESULTS.jsonl (in this folder): one row per run from all 10 results branches and the wsl-pc runs, merged at other-agents-runs 5d1c8d25. Every number below can be recomputed from it: a task passed when score >= 1; cost is the row's cost_usd (from the usage block in the run's result.json; null where nothing was logged). Only the no-skills setting, passes a and b, sites GitLab, Reddit, Shopping, Shopping admin and GitLab + Wikipedia (tasks 556-561, added 2026-12-26). The full branches (scripts, logs, trajectories) are kept in the history of this branch before the commit that trimmed it, and in the user's archive.

## Setup

- Same planner for all three harnesses: DeepSeek V4.1 Flash (deepseek/deepseek-v4.1-flash via OpenRouter), default reasoning effort.
- Same grounding model: UI-TARS 1.5 7B (bytedance/ui-tars-1.5-7b).
- 100-step limit and 30-minute time limit per task; WebArena graders (fuzzy_match graded by gpt-4.1).
- Each pass: site reset, then readers, then writers one at a time.

## Score (tasks passed)

| Site (tasks) | Harness | Pass a | Pass b | Average % |
|---|---|---|---|---|
| GitLab (180) | agent_s3 | 133/180 | 125/180 | 71.7% |
| GitLab (180) | os_symphony | 134/180 | 132/180 | 73.9% |
| GitLab (180) | vlaa_gui | 126/180 | 131/180 | 71.4% |
| Reddit (106) | agent_s3 | 80/106 | 88/106 | 79.2% |
| Reddit (106) | os_symphony | 78/106 | 87/106 | 77.8% |
| Reddit (106) | vlaa_gui | 81/106 | 82/106 | 76.9% |
| Shopping (187) | agent_s3 | 102/187 | 100/187 | 54.0% |
| Shopping (187) | os_symphony | 97/187 | 97/187 | 51.9% |
| Shopping (187) | vlaa_gui | 97/187 | 98/187 | 52.1% |
| Shopping admin (182) | agent_s3 | 119/182 | 118/182 | 65.1% |
| Shopping admin (182) | os_symphony | 118/182 | 112/182 | 63.2% |
| Shopping admin (182) | vlaa_gui | 113/182 | 120/182 | 64.0% |
| GitLab + Wikipedia (6) | agent_s3 | 3/6 | 4/6 | 58.3% |
| GitLab + Wikipedia (6) | os_symphony | 3/6 | 3/6 | 50.0% |
| GitLab + Wikipedia (6) | vlaa_gui | 3/6 | 4/6 | 58.3% |
| **All sites (661)** | **agent_s3** | **437/661** | **435/661** | **66.0%** |
| **All sites (661)** | **os_symphony** | **430/661** | **431/661** | **65.1%** |
| **All sites (661)** | **vlaa_gui** | **420/661** | **435/661** | **64.7%** |

## Cost per run (logged runs only)

Usage logging started on 2026-12-23/24 and at different times on each machine, so only part of each pass has a cost. Averages are over logged runs only; long runs (timeouts, step limit) cost much more than short ones, so the average depends on which runs were logged.

| Site | Harness | Runs | Runs with cost logged | Logged cost (USD) | Average per logged run (USD) |
|---|---|---|---|---|---|
| GitLab | agent_s3 | 360 | 186 | 11.99 | 0.064 |
| GitLab | os_symphony | 360 | 250 | 23.97 | 0.096 |
| GitLab | vlaa_gui | 360 | 217 | 13.55 | 0.062 |
| Reddit | agent_s3 | 212 | 12 | 1.24 | 0.103 |
| Reddit | os_symphony | 212 | 107 | 6.17 | 0.058 |
| Reddit | vlaa_gui | 212 | 110 | 6.95 | 0.063 |
| Shopping | agent_s3 | 374 | 115 | 10.49 | 0.091 |
| Shopping | os_symphony | 374 | 224 | 20.58 | 0.092 |
| Shopping | vlaa_gui | 374 | 202 | 15.99 | 0.079 |
| Shopping admin | agent_s3 | 364 | 0 | none logged | none logged |
| Shopping admin | os_symphony | 364 | 0 | none logged | none logged |
| Shopping admin | vlaa_gui | 364 | 0 | none logged | none logged |
| GitLab + Wikipedia | agent_s3 | 12 | 0 | none logged | none logged |
| GitLab + Wikipedia | os_symphony | 12 | 0 | none logged | none logged |
| GitLab + Wikipedia | vlaa_gui | 12 | 0 | none logged | none logged |
| **All sites** | **agent_s3** | **1322** | **313** | **23.71** | **0.076** |
| **All sites** | **os_symphony** | **1322** | **581** | **50.72** | **0.087** |
| **All sites** | **vlaa_gui** | **1322** | **529** | **36.49** | **0.069** |

Nothing was logged for the Shopping admin no-skills passes: they finished before per-run logging existed there (it started on 2026-12-24 06:25 UTC, during the agent_s3 skills pass, whose runs average $0.087 per logged run). Reddit agent_s3 has 12 logged runs only. Nothing was logged for GitLab + Wikipedia either.

## Known caveats

From the run notes under runs/merged/<branch>/<site>/notes/ unless marked otherwise:

- GitLab 590-592 and 658-660 cannot be passed as written: for 590-592 the task text says 2023 and the reference answer wants 2030 (gitlab-os notes, 20261224T1230Z_unwinnable_tasks.md).
- GitLab 525-527 (star repositories): reported as helped by stars left by earlier runs on the same site. Reported by the coordinating session; not found in the merged run notes.
- GitLab os_symphony pass b ran on three machines with their own freshly reset GitLab sites: all readers and writers 389-485 on cloud-5, writers 522-670 on cloud-6, writers 736-811 on cloud-2. Each of its 180 tasks appears exactly once.
- Shopping: empty answers on N/A fuzzy tasks (mostly timeouts) were scored 1 by the grader, e.g. readers 225, 368, 792, 793, 796 (shopping notes, FINDINGS.md).
- Shopping wishlist tasks: the grader reads only page 1 of the wishlist (10 items, oldest first), so items added by earlier runs push new ones off it; 516-520 scored 0 although the item was added (shopping-os notes, findings_for_final_report.md).
- Refund tasks graded on an exact phrase: reported by the coordinating session; not found in the merged run notes.
- Shopping admin agent_s3 skills and other skills passes are not part of this comparison.
- GitLab + Wikipedia (tasks 556-561, wsl-pc): the prompt does not give Wikipedia's address and says to stay on the start site, and none of the 36 run logs mentions Wikipedia, so these scores measure GitLab use. With 6 tasks per pass, one task is 16.7 points. os_symphony hit the 30-minute limit once in each pass (559 in a, 560 in b). The 17 map tasks were not run.
