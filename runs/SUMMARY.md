# All other_agents runs (merged)

Built 2026-12-24 13:54 UTC from other-agents-runs and the 10 branches under runs/merged/. One row per run in ALL_RESULTS.jsonl (site and source_branch added; credit_error_402 marks 0-score runs from the OpenRouter 402 stop around 23:05-23:40 UTC 2026-12-23 (ended_by model_unavailable), which are not real results). Each site has 91 or fewer tasks per kind; shopping_admin is 91 readers + 91 writers per pass.

Finished categories (no-skills passes done, merged at their final state): shopping_admin (cloud-1, all 3 agents, passes a and b) and reddit agent_s3 (cloud-4).

| Site | Agent | Skills | Pass | Machine(s) | Finished | Passed | 402 zeros | Still marked running |
|---|---|---|---|---|---|---|---|---|
| gitlab | agent_s3 | noskills | a | cloud-2 | 173 | 128 | 1 | 0 |
| gitlab | os_symphony | noskills | a | cloud-5 | 115 | 77 | 5 | 0 |
| gitlab | vlaa_gui | noskills | a | cloud-6 | 148 | 97 | 5 | 0 |
| reddit | agent_s3 | noskills | a | cloud-4 | 106 | 80 | 0 | 0 |
| reddit | agent_s3 | noskills | b | cloud-4 | 106 | 88 | 0 | 0 |
| reddit | agent_s3 | skills | a | cloud-4 | 80 | 63 | 0 | 0 |
| reddit | os_symphony | noskills | a | cloud-9 | 106 | 78 | 1 | 0 |
| reddit | os_symphony | noskills | b | cloud-9 | 6 | 0 | 6 | 2 |
| reddit | vlaa_gui | noskills | a | cloud-10 | 106 | 77 | 4 | 0 |
| reddit | vlaa_gui | noskills | b | cloud-10 | 3 | 0 | 3 | 1 |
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
| **total** | | | | | **3294** | **2181** | **38** | **5** |

Note: shopping_admin agent_s3 skills pass a: 79 readers ran on wsl-pc (other-agents-runs-3); 45 of them were also run on cloud-1. The user chose to use the wsl-pc results for that pass; cloud-1 imported the 41 it lacked (shown in runs/shopping_admin with machine wsl-pc). Here each wsl-pc run is counted once, from other-agents-runs-3; the 38 cloud-1 duplicates are kept as rows with machine cloud-1.
Note: the skills passes were stopped on 2026-12-24 when the user said only the no-skills passes are to be run; skills results already finished are kept.
Note: shopping_admin runs from 2026-12-24 06:25 UTC carry a usage block (tokens and cost per model).
