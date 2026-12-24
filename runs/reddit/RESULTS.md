# reddit benchmark report (2026-12-24 08:36:08 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 7/11 = 63.6% | 73/95 = 76.8% | 80/106 = 75.5% | 2 | 0 | 0 | 96 |
| agent_s3 | noskills | b | 8/11 = 72.7% | 80/95 = 84.2% | 88/106 = 83.0% | 2 | 0 | 0 | 90 |
| agent_s3 | noskills | **avg** | 7.5/11 = 68.2% | 76.5/95 = 80.5% | 84.0/106 = 79.2% | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | not run | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | |
| agent_s3 | skills | a | 5/11 = 45.5% (5/11 run) | 0/95 = 0.0% (0/95 run) | 5/106 = 4.7% (5/106 run) | 0 | 0 | 0 | 167 |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 2 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| agent_s3 | noskills | a | 1/2 |
| agent_s3 | noskills | b | 1/2 |
| agent_s3 | skills | a | 0/2 (0 run) |
