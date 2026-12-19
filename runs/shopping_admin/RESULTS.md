# shopping_admin benchmark report (2026-12-19 05:50:07 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 91 readers, 91 writers, 182 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 61/91 = 67.0% | 58/91 = 63.7% | 119/182 = 65.4% | 20 | 0 | 0 | 162 |
| agent_s3 | noskills | b | 60/91 = 65.9% | 58/91 = 63.7% | 118/182 = 64.8% | 28 | 0 | 0 | 142 |
| agent_s3 | noskills | **avg** | 60.5/91 = 66.5% | 58.0/91 = 63.7% | 118.5/182 = 65.1% | | | | |
| os_symphony | noskills | a | 64/91 = 70.3% | 54/91 = 59.3% | 118/182 = 64.8% | 35 | 1 | 0 | 351 |
| os_symphony | noskills | b | 25/91 = 27.5% (47/91 run) | 0/91 = 0.0% (0/91 run) | 25/182 = 13.7% (47/182 run) | 11 | 2 | 0 | 238 |
| os_symphony | noskills | **avg** | 44.5/91 = 48.9% | 27.0/91 = 29.7% | 71.5/182 = 39.3% | | | | |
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
| agent_s3 | noskills | b | 14/26 |
| os_symphony | noskills | a | 15/26 |
| os_symphony | noskills | b | 7/26 (12 run) |
