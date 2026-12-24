# reddit benchmark report (2026-12-24 07:18:23 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | 6/11 = 54.5% | 72/95 = 75.8% | 78/106 = 73.6% | 6 | 0 | 0 | 210 |
| os_symphony | noskills | b | 7/11 = 63.6% (10/11 run) | 0/95 = 0.0% (0/95 run) | 7/106 = 6.6% (10/106 run) | 1 | 0 | 0 | 481 |
| os_symphony | noskills | **avg** | 6.5/11 = 59.1% | 36.0/95 = 37.9% | 42.5/106 = 40.1% | | | | |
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
| os_symphony | noskills | b | 0/2 (1 run) |
