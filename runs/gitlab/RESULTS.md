# gitlab benchmark report (2026-12-25 08:50:49 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 88/111 = 79.3% | 134/180 = 74.4% | 18 | 0 | 0 | 250 | $6.76 (70 of 180 runs logged) |
| os_symphony | noskills | b | 45/69 = 65.2% | 20/111 = 18.0% (29/111 run) | 65/180 = 36.1% (98/180 run) | 13 | 0 | 0 | 308 | $9.41 |
| os_symphony | noskills | **avg** | 45.5/69 = 65.9% | 54.0/111 = 48.6% | 99.5/180 = 55.3% | | | | | |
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
| os_symphony | noskills | b | 5/8 |
