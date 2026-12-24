# gitlab benchmark report (2026-12-24 15:28:05 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 40/69 = 58.0% | 86/111 = 77.5% | 126/180 = 70.0% | 7 | 0 | 0 | 170 |
| vlaa_gui | noskills | b | 47/69 = 68.1% | 12/111 = 10.8% (14/111 run) | 59/180 = 32.8% (83/180 run) | 4 | 0 | 0 | 142 |
| vlaa_gui | noskills | **avg** | 43.5/69 = 63.0% | 49.0/111 = 44.1% | 92.5/180 = 51.4% | | | | |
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
| vlaa_gui | noskills | b | 6/8 |
