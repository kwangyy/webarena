# gitlab benchmark report (2026-12-24 11:51:17 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 40/69 = 58.0% | 86/111 = 77.5% | 126/180 = 70.0% | 7 | 0 | 0 | 170 |
| vlaa_gui | noskills | b | 11/69 = 15.9% (17/69 run) | 0/111 = 0.0% (0/111 run) | 11/180 = 6.1% (17/180 run) | 0 | 0 | 0 | 91 |
| vlaa_gui | noskills | **avg** | 25.5/69 = 37.0% | 43.0/111 = 38.7% | 68.5/180 = 38.1% | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 8 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| vlaa_gui | noskills | a | 5/8 |
| vlaa_gui | noskills | b | 1/8 (1 run) |
