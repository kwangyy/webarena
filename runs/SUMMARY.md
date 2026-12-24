# All other_agents runs (merged)

Built 2026-12-24 from other-agents-runs and the 10 branches under runs/merged/. One row per run in ALL_RESULTS.jsonl (site and source_branch added; credit_error_402 marks 0-score runs from the OpenRouter 402 stop around 23:05-23:40 UTC 2026-12-23 (ended_by model_unavailable), which are not real results). Each site has 91 or fewer tasks per kind; shopping_admin is 91 readers + 91 writers per pass.

| Site | Agent | Skills | Pass | Machine(s) | Finished | Passed | 402 zeros | Still marked running |
|---|---|---|---|---|---|---|---|---|
| gitlab | agent_s3 | noskills | a | cloud-2 | 173 | 128 | 1 | 0 |
| gitlab | os_symphony | noskills | a | cloud-5 | 115 | 77 | 5 | 0 |
| gitlab | vlaa_gui | noskills | a | cloud-6 | 148 | 97 | 5 | 0 |
| reddit | agent_s3 | noskills | a | cloud-4 | 106 | 80 | 0 | 0 |
| reddit | agent_s3 | noskills | b | cloud-4 | 99 | 78 | 5 | 0 |
| reddit | os_symphony | noskills | a | cloud-9 | 106 | 78 | 1 | 0 |
| reddit | os_symphony | noskills | b | cloud-9 | 6 | 0 | 6 | 0 |
| reddit | vlaa_gui | noskills | a | cloud-10 | 106 | 77 | 4 | 0 |
| reddit | vlaa_gui | noskills | b | cloud-10 | 3 | 0 | 3 | 0 |
| shopping | agent_s3 | noskills | a | cloud-3 | 187 | 102 | 0 | 0 |
| shopping | agent_s3 | noskills | b | cloud-3 | 79 | 35 | 7 | 0 |
| shopping | os_symphony | noskills | a | cloud-7 | 151 | 80 | 1 | 0 |
| shopping | vlaa_gui | noskills | a | cloud-8 | 173 | 86 | 5 | 0 |
| shopping_admin | agent_s3 | noskills | a | cloud-1 | 182 | 119 | 0 | 0 |
| shopping_admin | agent_s3 | noskills | b | cloud-1 | 182 | 118 | 0 | 0 |
| shopping_admin | agent_s3 | skills | a | cloud-1, wsl-pc | 124 | 83 | 7 | 0 |
| shopping_admin | os_symphony | noskills | a | cloud-1 | 182 | 118 | 0 | 0 |
| shopping_admin | os_symphony | noskills | b | cloud-1 | 182 | 112 | 0 | 0 |
| shopping_admin | os_symphony | skills | a | cloud-2 | 182 | 135 | 0 | 0 |
| shopping_admin | os_symphony | skills | b | cloud-2 | 181 | 133 | 0 | 0 |
| shopping_admin | vlaa_gui | noskills | a | cloud-1 | 182 | 113 | 0 | 0 |
| shopping_admin | vlaa_gui | noskills | b | cloud-1 | 182 | 120 | 0 | 0 |
| shopping_admin | vlaa_gui | skills | a | cloud-2 | 128 | 93 | 0 | 0 |
| **total** | | | | | **3159** | **2062** | **50** | **0** |

Note: shopping_admin agent_s3 skills pass a was run twice for 45 readers (wsl-pc on other-agents-runs-3 and cloud-1); both rows are kept, told apart by machine.
