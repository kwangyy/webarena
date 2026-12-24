# gitlab benchmark report (2026-12-24 10:11:18 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | 3 failed tries | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 45/111 = 40.5% (55/111 run) | 91/180 = 50.6% (124/180 run) | 13 | 0 | 0 | 237 | 0 | $1.88 (14 of 124 runs logged) |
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
