# shopping_admin benchmark report (2026-12-21 18:06:43 UTC)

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
| os_symphony | skills | b | 29/91 = 31.9% (43/91 run) | 0/91 = 0.0% (0/91 run) | 29/182 = 15.9% (43/182 run) | 4 | 0 | 0 | 189 |
| os_symphony | skills | **avg** | 47.0/91 = 51.6% | 35.0/91 = 38.5% | 82.0/182 = 45.1% | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 26 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | skills | a | 14/26 |
| os_symphony | skills | b | 5/26 (11 run) |
