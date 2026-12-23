# reddit benchmark report (2026-12-23 23:12:44 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 6/11 = 54.5% | 71/95 = 74.7% | 77/106 = 72.6% | 4 | 4 | 0 | 172 |
| vlaa_gui | noskills | b | 0/11 = 0.0% (2/11 run) | 0/95 = 0.0% (0/95 run) | 0/106 = 0.0% (2/106 run) | 0 | 2 | 0 | 94 |
| vlaa_gui | noskills | **avg** | 3.0/11 = 27.3% | 35.5/95 = 37.4% | 38.5/106 = 36.3% | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 2 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| vlaa_gui | noskills | a | 2/2 |
| vlaa_gui | noskills | b | 0/2 (0 run) |
