# reddit benchmark report (2026-12-24 06:58:50 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | 6/11 = 54.5% | 72/95 = 75.8% | 78/106 = 73.6% | 6 | 0 | 0 | 210 |
| os_symphony | noskills | b | 5/11 = 45.5% (6/11 run) | 0/95 = 0.0% (0/95 run) | 5/106 = 4.7% (6/106 run) | 0 | 0 | 0 | 412 |
| os_symphony | noskills | **avg** | 5.5/11 = 50.0% | 36.0/95 = 37.9% | 41.5/106 = 39.2% | | | | |
| vlaa_gui | noskills | a | not run | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 2 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | noskills | a | 1/2 |
| os_symphony | noskills | b | 0/2 (0 run) |
