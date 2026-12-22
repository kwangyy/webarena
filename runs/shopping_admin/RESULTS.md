# shopping_admin benchmark report (2026-12-22 11:08:57 UTC)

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
| os_symphony | skills | b | 65/91 = 71.4% | 38/91 = 41.8% (51/91 run) | 103/182 = 56.6% (142/182 run) | 22 | 0 | 0 | 297 |
| os_symphony | skills | **avg** | 65.0/91 = 71.4% | 54.0/91 = 59.3% | 119.0/182 = 65.4% | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 26 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | skills | a | 14/26 |
| os_symphony | skills | b | 15/26 |
