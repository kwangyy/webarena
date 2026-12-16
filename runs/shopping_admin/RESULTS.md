# shopping_admin benchmark report (2026-12-16 19:39:32 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 91 readers, 91 writers, 182 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 61/91 = 67.0% | 58/91 = 63.7% | 119/182 = 65.4% | 20 | 0 | 0 | 162 |
| agent_s3 | noskills | b | 9/91 = 9.9% (14/91 run) | 0/91 = 0.0% (0/91 run) | 9/182 = 4.9% (14/182 run) | 1 | 0 | 0 | 148 |
| agent_s3 | noskills | **avg** | 35.0/91 = 38.5% | 29.0/91 = 31.9% | 64.0/182 = 35.2% | | | | |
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

## The 26 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| agent_s3 | noskills | a | 17/26 |
| agent_s3 | noskills | b | 0/26 (0 run) |
