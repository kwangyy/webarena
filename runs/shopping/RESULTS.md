# shopping benchmark report (2026-12-24 13:39:00 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 68/130 = 52.3% | 34/57 = 59.6% | 102/187 = 54.5% | 13 | 0 | 0 | 120 |
| agent_s3 | noskills | b | 68/130 = 52.3% | 18/57 = 31.6% (25/57 run) | 86/187 = 46.0% (155/187 run) | 7 | 0 | 0 | 105 |
| agent_s3 | noskills | **avg** | 68.0/130 = 52.3% | 26.0/57 = 45.6% | 94.0/187 = 50.3% | | | | |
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
| agent_s3 | noskills | b | 23/34 |
