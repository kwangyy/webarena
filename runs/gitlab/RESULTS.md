# gitlab benchmark report (2026-12-24 13:30:09 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 40/69 = 58.0% | 86/111 = 77.5% | 126/180 = 70.0% | 7 | 0 | 0 | 170 |
| vlaa_gui | noskills | b | 37/69 = 53.6% (58/69 run) | 0/111 = 0.0% (0/111 run) | 37/180 = 20.6% (58/180 run) | 2 | 0 | 0 | 136 |
| vlaa_gui | noskills | **avg** | 38.5/69 = 55.8% | 43.0/111 = 38.7% | 81.5/180 = 45.3% | | | | |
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
| vlaa_gui | noskills | b | 4/8 (6 run) |
