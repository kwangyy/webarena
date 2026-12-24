# gitlab benchmark report (2026-12-24 10:31:00 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 45/69 = 65.2% | 88/111 = 79.3% | 133/180 = 73.9% | 11 | 0 | 0 | 136 |
| agent_s3 | noskills | b | 18/69 = 26.1% (31/69 run) | 0/111 = 0.0% (0/111 run) | 18/180 = 10.0% (31/180 run) | 1 | 0 | 0 | 147 |
| agent_s3 | noskills | **avg** | 31.5/69 = 45.7% | 44.0/111 = 39.6% | 75.5/180 = 41.9% | | | | |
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
| agent_s3 | noskills | b | 4/8 (6 run) |
