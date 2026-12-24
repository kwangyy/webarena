# shopping benchmark report (2026-12-24 09:43:46 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | 3 failed tries | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | 68/130 = 52.3% | 34/57 = 59.6% | 102/187 = 54.5% | 13 | 0 | 0 | 0 | 120 |
| agent_s3 | noskills | b | 64/130 = 49.2% (123/130 run) | 0/57 = 0.0% (0/57 run) | 64/187 = 34.2% (123/187 run) | 3 | 0 | 0 | 0 | 105 |
| agent_s3 | noskills | **avg** | 66.0/130 = 50.8% | 17.0/57 = 29.8% | 83.0/187 = 44.4% | | | | | |
| os_symphony | noskills | a | not run | | | | | | | |
| os_symphony | noskills | b | not run | | | | | | | |
| vlaa_gui | noskills | a | not run | | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | | |
| agent_s3 | skills | a | not run | | | | | | | |
| agent_s3 | skills | b | not run | | | | | | | |
| os_symphony | skills | a | not run | | | | | | | |
| os_symphony | skills | b | not run | | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | | |

## The 34 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| agent_s3 | noskills | a | 23/34 |
| agent_s3 | noskills | b | 19/34 (27 run) |
