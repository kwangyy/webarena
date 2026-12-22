# shopping_admin benchmark report (2026-12-22 13:55:58 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 91 readers, 91 writers, 182 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | not run | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | 65/91 = 71.4% | 70/91 = 76.9% | 135/182 = 74.2% | 20 | 0 | 0 | 312 |
| os_symphony | skills | b | 65/91 = 71.4% | 55/91 = 60.4% (73/91 run) | 120/182 = 65.9% (164/182 run) | 22 | 0 | 1 | 292 |
| os_symphony | skills | **avg** | 65.0/91 = 71.4% | 62.5/91 = 68.7% | 127.5/182 = 70.1% | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 26 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | skills | a | 14/26 |
| os_symphony | skills | b | 15/26 |
