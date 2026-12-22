# shopping_admin benchmark report (2026-12-22 16:07:15 UTC)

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
| os_symphony | skills | b | 65/91 = 71.4% | 62/91 = 68.1% (80/91 run) | 127/182 = 69.8% (171/182 run) | 23 | 0 | 1 | 298 |
| os_symphony | skills | **avg** | 65.0/91 = 71.4% | 66.0/91 = 72.5% | 131.0/182 = 72.0% | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 26 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | skills | a | 14/26 |
| os_symphony | skills | b | 15/26 |
