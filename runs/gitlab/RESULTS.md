# gitlab benchmark report (2026-12-24 23:51:36 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 88/111 = 79.3% | 134/180 = 74.4% | 18 | 0 | 0 | 250 | $6.76 (70 of 180 runs logged) |
| os_symphony | noskills | b | 6/69 = 8.7% (10/69 run) | 0/111 = 0.0% (0/111 run) | 6/180 = 3.3% (10/180 run) | 0 | 0 | 0 | 242 | $0.51 |
| os_symphony | noskills | **avg** | 26.0/69 = 37.7% | 44.0/111 = 39.6% | 70.0/180 = 38.9% | | | | | |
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
| os_symphony | noskills | b | 0/8 (0 run) |
