# All other_agents runs (merged)

Built 2026-12-24 13:54 UTC from other-agents-runs and the 10 branches under runs/merged/. One row per run in ALL_RESULTS.jsonl (site and source_branch added; credit_error_402 marks 0-score runs from the OpenRouter 402 stop around 23:05-23:40 UTC 2026-12-23 (ended_by model_unavailable), which are not real results). Each site has 91 or fewer tasks per kind; shopping_admin is 91 readers + 91 writers per pass.

Updated 2026-12-24 20:10 UTC: only the other-agents-runs-reddit-vlaa rows (final state, 212 runs) were replaced. Rows from the other branches are still as of the build time above.

Updated 2026-12-25 03:24 UTC: the other-agents-runs-2 gitlab rows (final state, 360 runs) were replaced; its runs/ re-copied under runs/merged/other-agents-runs-2/.

Updated 2026-12-25 15:40 UTC: the 36 gitlab+wikipedia no-skills rows from wsl-pc were added (files under runs/merged/wsl-pc/gitlab_wikipedia; source_branch is null because they had no branch). No other rows changed.

Finished categories (no-skills passes done, merged at their final state): shopping_admin (cloud-1, all 3 agents, passes a and b), reddit agent_s3 (cloud-4), reddit vlaa_gui (cloud-10) and gitlab agent_s3 (cloud-2).

| Site | Agent | Skills | Pass | Machine(s) | Finished | Passed | 402 zeros | Still marked running |
|---|---|---|---|---|---|---|---|---|
| gitlab | agent_s3 | noskills | a | cloud-2 | 180 | 133 | 0 | 0 |
| gitlab | agent_s3 | noskills | b | cloud-2 | 180 | 125 | 0 | 0 |
| gitlab | os_symphony | noskills | a | cloud-5 | 115 | 77 | 5 | 0 |
| gitlab | vlaa_gui | noskills | a | cloud-6 | 148 | 97 | 5 | 0 |
| gitlab+wikipedia | agent_s3 | noskills | a | wsl-pc | 6 | 3 | 0 | 0 |
| gitlab+wikipedia | agent_s3 | noskills | b | wsl-pc | 6 | 4 | 0 | 0 |
| gitlab+wikipedia | os_symphony | noskills | a | wsl-pc | 6 | 3 | 0 | 0 |
| gitlab+wikipedia | os_symphony | noskills | b | wsl-pc | 6 | 3 | 0 | 0 |
| gitlab+wikipedia | vlaa_gui | noskills | a | wsl-pc | 6 | 3 | 0 | 0 |
| gitlab+wikipedia | vlaa_gui | noskills | b | wsl-pc | 6 | 4 | 0 | 0 |
| reddit | agent_s3 | noskills | a | cloud-4 | 106 | 80 | 0 | 0 |
| reddit | agent_s3 | noskills | b | cloud-4 | 106 | 88 | 0 | 0 |
| reddit | agent_s3 | skills | a | cloud-4 | 80 | 63 | 0 | 0 |
| reddit | os_symphony | noskills | a | cloud-9 | 106 | 78 | 1 | 0 |
| reddit | os_symphony | noskills | b | cloud-9 | 6 | 0 | 6 | 2 |
| reddit | vlaa_gui | noskills | a | cloud-10 | 106 | 81 | 0 | 0 |
| reddit | vlaa_gui | noskills | b | cloud-10 | 106 | 82 | 0 | 0 |
| shopping | agent_s3 | noskills | a | cloud-3 | 187 | 102 | 0 | 0 |
| shopping | agent_s3 | noskills | b | cloud-3 | 79 | 35 | 7 | 2 |
| shopping | os_symphony | noskills | a | cloud-7 | 151 | 80 | 1 | 0 |
| shopping | vlaa_gui | noskills | a | cloud-8 | 173 | 86 | 5 | 0 |
| shopping_admin | agent_s3 | noskills | a | cloud-1 | 182 | 119 | 0 | 0 |
| shopping_admin | agent_s3 | noskills | b | cloud-1 | 182 | 118 | 0 | 0 |
| shopping_admin | agent_s3 | skills | a | cloud-1, wsl-pc | 172 | 129 | 0 | 0 |
| shopping_admin | os_symphony | noskills | a | cloud-1 | 182 | 118 | 0 | 0 |
| shopping_admin | os_symphony | noskills | b | cloud-1 | 182 | 112 | 0 | 0 |
| shopping_admin | os_symphony | skills | a | cloud-2 | 182 | 135 | 0 | 0 |
| shopping_admin | os_symphony | skills | b | cloud-2 | 181 | 133 | 0 | 0 |
| shopping_admin | vlaa_gui | noskills | a | cloud-1 | 182 | 113 | 0 | 0 |
| shopping_admin | vlaa_gui | noskills | b | cloud-1 | 182 | 120 | 0 | 0 |
| shopping_admin | vlaa_gui | skills | a | cloud-2 | 128 | 93 | 0 | 0 |
| **total** | | | | | **3620** | **2417** | **30** | **4** |

Note: shopping_admin agent_s3 skills pass a: 79 readers ran on wsl-pc (other-agents-runs-3); 45 of them were also run on cloud-1. The user chose to use the wsl-pc results for that pass; cloud-1 imported the 41 it lacked (shown in runs/shopping_admin with machine wsl-pc). Here each wsl-pc run is counted once, from other-agents-runs-3; the 38 cloud-1 duplicates are kept as rows with machine cloud-1.
Note: the skills passes were stopped on 2026-12-24 when the user said only the no-skills passes are to be run; skills results already finished are kept.
Note: shopping_admin runs from 2026-12-24 06:25 UTC carry a usage block (tokens and cost per model).
Note: reddit vlaa_gui (cloud-10, WebArena-Verified slim image) no-skills: pass a 81/106, pass b 82/106. The 7 runs hit by the 402 stop were rerun; writers 732-735 of pass a were rerun on a freshly reset site. Reader 723 of pass a timed out with an empty answer but the grader scored it 1. 5 runs scored 0 because the grader crashed (595 and 618 in both passes, 619 in pass a); the agent had answered N/A. The usage block is present for 110 of the 212 runs (all of pass b, 4 of pass a). Writers 600-623 of pass b ran with a rule that ends a run after 3 failed steps in a row; it never triggered.
Note: gitlab agent_s3 (cloud-2) no-skills: pass a 133/180, pass b 125/180 (fuzzy tasks 5/8 and 6/8). Writer 804 of pass a, hit by the 402 stop, was rerun (timed out, 0). Runs from 2026-12-24 carry a usage block; pass b cost $11.17 in total ($0.062 per task). The skills passes were removed from its queue on 2026-12-24 and never ran.
Note: gitlab+wikipedia (wsl-pc) no-skills, tasks 556-561 (6 writers, program_html), run 2026-12-25 on one PC, GitLab reset before each pass: agent_s3 3/6 and 4/6, os_symphony 3/6 and 3/6 (one 1800 s timeout in each pass, scored 0), vlaa_gui 3/6 and 4/6. The prompt does not give Wikipedia's address and says to stay on the start site, so these scores mostly measure GitLab use; none of the 36 trajectories or agent logs mentions Wikipedia or its address, so no agent appears to have used it. The 17 map tasks were not run. Run from this PC only, with no source branch.
