# gitlab benchmark report (2026-12-24 09:06:33 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 45/69 = 65.2% | 88/111 = 79.3% | 133/180 = 73.9% | 11 | 0 | 0 | 136 |
| agent_s3 | noskills | b | 12/69 = 17.4% (22/69 run) | 0/111 = 0.0% (0/111 run) | 12/180 = 6.7% (22/180 run) | 1 | 0 | 0 | 133 |
| agent_s3 | noskills | **avg** | 28.5/69 = 41.3% | 44.0/111 = 39.6% | 72.5/180 = 40.3% | | | | |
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
| agent_s3 | noskills | b | 3/8 (4 run) |
