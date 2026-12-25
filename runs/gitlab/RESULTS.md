# gitlab benchmark report (2026-12-25 02:07:18 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 88/111 = 79.3% | 134/180 = 74.4% | 18 | 0 | 0 | 250 | $6.76 (70 of 180 runs logged) |
| os_symphony | noskills | b | 24/69 = 34.8% (40/69 run) | 0/111 = 0.0% (0/111 run) | 24/180 = 13.3% (40/180 run) | 4 | 0 | 0 | 364 | $3.71 |
| os_symphony | noskills | **avg** | 35.0/69 = 50.7% | 44.0/111 = 39.6% | 79.0/180 = 43.9% | | | | | |
| vlaa_gui | noskills | a | not run | | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | | |
| agent_s3 | skills | a | not run | | | | | | | |
| agent_s3 | skills | b | not run | | | | | | | |
| os_symphony | skills | a | not run | | | | | | | |
| os_symphony | skills | b | not run | | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | | |

## The 8 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | noskills | a | 4/8 |
| os_symphony | noskills | b | 3/8 (6 run) |
