# gitlab benchmark report (2026-12-24 21:28:13 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 45/69 = 65.2% | 88/111 = 79.3% | 133/180 = 73.9% | 11 | 0 | 0 | 136 |
| agent_s3 | noskills | b | 44/69 = 63.8% | 70/111 = 63.1% (96/111 run) | 114/180 = 63.3% (165/180 run) | 6 | 0 | 0 | 121 |
| agent_s3 | noskills | **avg** | 44.5/69 = 64.5% | 79.0/111 = 71.2% | 123.5/180 = 68.6% | | | | |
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

## The 8 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| agent_s3 | noskills | a | 5/8 |
| agent_s3 | noskills | b | 6/8 |
