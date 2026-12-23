# reddit benchmark report (2026-12-23 18:05:10 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 7/11 = 63.6% | 73/95 = 76.8% | 80/106 = 75.5% | 2 | 0 | 0 | 96 |
| agent_s3 | noskills | b | 7/11 = 63.6% (9/11 run) | 0/95 = 0.0% (0/95 run) | 7/106 = 6.6% (9/106 run) | 0 | 0 | 0 | 265 |
| agent_s3 | noskills | **avg** | 7.0/11 = 63.6% | 36.5/95 = 38.4% | 43.5/106 = 41.0% | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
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
| agent_s3 | noskills | a | 1/2 |
| agent_s3 | noskills | b | 0/2 (0 run) |
