# gitlab benchmark report (2026-12-24 13:10:02 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 69 readers, 111 writers, 180 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task | Cost |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | |
| os_symphony | noskills | a | 46/69 = 66.7% | 60/111 = 54.1% (77/111 run) | 106/180 = 58.9% (146/180 run) | 15 | 0 | 0 | 243 | $3.94 (36 of 146 runs logged) |
| os_symphony | noskills | b | not run | | | | | | | |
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
