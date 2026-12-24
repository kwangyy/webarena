# shopping benchmark report (2026-12-24 07:36:14 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 68/130 = 52.3% | 34/57 = 59.6% | 102/187 = 54.5% | 13 | 0 | 0 | 120 |
| agent_s3 | noskills | b | 38/130 = 29.2% (80/130 run) | 0/57 = 0.0% (0/57 run) | 38/187 = 20.3% (80/187 run) | 1 | 0 | 0 | 97 |
| agent_s3 | noskills | **avg** | 53.0/130 = 40.8% | 17.0/57 = 29.8% | 70.0/187 = 37.4% | | | | |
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

## The 34 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| agent_s3 | noskills | a | 23/34 |
| agent_s3 | noskills | b | 9/34 (14 run) |
