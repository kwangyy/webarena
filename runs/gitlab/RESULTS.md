# gitlab benchmark report (2026-12-25 11:22:05 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 45/69 = 65.2% | 88/111 = 79.3% | 133/180 = 73.9% | 11 | 0 | 0 | 136 |
| agent_s3 | noskills | b | 44/69 = 63.8% | 81/111 = 73.0% | 125/180 = 69.4% | 8 | 0 | 0 | 124 |
| agent_s3 | noskills | **avg** | 44.5/69 = 64.5% | 84.5/111 = 76.1% | 129.0/180 = 71.7% | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | 0/69 = 0.0% (0/69 run) | 20/111 = 18.0% (22/111 run) | 20/180 = 11.1% (22/180 run) | 1 | 0 | 0 | 270 |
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
| os_symphony | noskills | b | 0/8 (0 run) |
