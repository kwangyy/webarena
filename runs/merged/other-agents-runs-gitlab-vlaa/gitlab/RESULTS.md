# gitlab benchmark report (2026-12-25 14:55:47 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | 0/69 = 0.0% (0/69 run) | 27/111 = 24.3% (37/111 run) | 27/180 = 15.0% (37/180 run) | 4 | 0 | 0 | 343 |
| vlaa_gui | noskills | a | 40/69 = 58.0% | 86/111 = 77.5% | 126/180 = 70.0% | 7 | 0 | 0 | 170 |
| vlaa_gui | noskills | b | 47/69 = 68.1% | 84/111 = 75.7% | 131/180 = 72.8% | 9 | 0 | 0 | 152 |
| vlaa_gui | noskills | **avg** | 43.5/69 = 63.0% | 85.0/111 = 76.6% | 128.5/180 = 71.4% | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 8 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | noskills | b | 0/8 (0 run) |
| vlaa_gui | noskills | a | 5/8 |
| vlaa_gui | noskills | b | 6/8 |
