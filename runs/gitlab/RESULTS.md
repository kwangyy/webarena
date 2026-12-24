# gitlab benchmark report (2026-12-24 10:01:35 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | 3 failed tries | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 44/111 = 39.6% (54/111 run) | 90/180 = 50.0% (123/180 run) | 13 | 0 | 0 | 233 | 0 | $1.79 (13 of 123 runs logged) |
| os_symphony | noskills | b | not run | | | | | | | | |
| vlaa_gui | noskills | a | not run | | | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | | | |
| agent_s3 | skills | a | not run | | | | | | | | |
| agent_s3 | skills | b | not run | | | | | | | | |
| os_symphony | skills | a | not run | | | | | | | | |
| os_symphony | skills | b | not run | | | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | | | |

## The 8 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | noskills | a | 4/8 |
