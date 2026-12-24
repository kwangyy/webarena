# shopping_admin benchmark report (2026-12-24 07:21:03 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 91 readers, 91 writers, 182 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 61/91 = 67.0% | 58/91 = 63.7% | 119/182 = 65.4% | 20 | 0 | 0 | 162 |
| agent_s3 | noskills | b | 60/91 = 65.9% | 58/91 = 63.7% | 118/182 = 64.8% | 28 | 0 | 0 | 142 |
| agent_s3 | noskills | **avg** | 60.5/91 = 66.5% | 58.0/91 = 63.7% | 118.5/182 = 65.1% | | | | |
| os_symphony | noskills | a | 64/91 = 70.3% | 54/91 = 59.3% | 118/182 = 64.8% | 35 | 1 | 0 | 351 |
| os_symphony | noskills | b | 56/91 = 61.5% | 56/91 = 61.5% | 112/182 = 61.5% | 35 | 2 | 0 | 282 |
| os_symphony | noskills | **avg** | 60.0/91 = 65.9% | 55.0/91 = 60.4% | 115.0/182 = 63.2% | | | | |
| vlaa_gui | noskills | a | 56/91 = 61.5% | 57/91 = 62.6% | 113/182 = 62.1% | 24 | 0 | 0 | 222 |
| vlaa_gui | noskills | b | 63/91 = 69.2% | 57/91 = 62.6% | 120/182 = 65.9% | 23 | 0 | 0 | 230 |
| vlaa_gui | noskills | **avg** | 59.5/91 = 65.4% | 57.0/91 = 62.6% | 116.5/182 = 64.0% | | | | |
| agent_s3 | skills | a | 63/91 = 69.2% (85/91 run) | 0/91 = 0.0% (0/91 run) | 63/182 = 34.6% (85/182 run) | 7 | 0 | 0 | 102 |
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
| os_symphony | noskills | b | 15/26 |
| vlaa_gui | noskills | a | 16/26 |
| vlaa_gui | noskills | b | 17/26 |
| agent_s3 | skills | a | 13/26 (24 run) |
