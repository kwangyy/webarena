# gitlab benchmark report (2026-12-25 01:42:35 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 88/111 = 79.3% | 134/180 = 74.4% | 18 | 0 | 0 | 250 | $6.76 (70 of 180 runs logged) |
| os_symphony | noskills | b | 15/69 = 21.7% (27/69 run) | 0/111 = 0.0% (0/111 run) | 15/180 = 8.3% (27/180 run) | 4 | 0 | 0 | 503 | $3.11 |
| os_symphony | noskills | **avg** | 30.5/69 = 44.2% | 44.0/111 = 39.6% | 74.5/180 = 41.4% | | | | | |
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
