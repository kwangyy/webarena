# gitlab benchmark report (2026-12-24 09:04:58 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 45/69 = 65.2% | 88/111 = 79.3% | 133/180 = 73.9% | 11 | 0 | 0 | 136 |
| agent_s3 | noskills | b | 11/69 = 15.9% (20/69 run) | 0/111 = 0.0% (0/111 run) | 11/180 = 6.1% (20/180 run) | 0 | 0 | 0 | 115 |
| agent_s3 | noskills | **avg** | 28.0/69 = 40.6% | 44.0/111 = 39.6% | 72.0/180 = 40.0% | | | | |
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
| agent_s3 | noskills | b | 2/8 (3 run) |
