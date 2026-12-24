# gitlab benchmark report (2026-12-24 10:41:38 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | 3 failed tries | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 46/111 = 41.4% (56/111 run) | 92/180 = 51.1% (125/180 run) | 14 | 0 | 0 | 241 | 0 | $2.16 (15 of 125 runs logged) |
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
