# shopping benchmark report (2026-12-24 12:51:40 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 63/130 = 48.5% | 34/57 = 59.6% | 97/187 = 51.9% | 20 | 0 | 0 | 167 |
| vlaa_gui | noskills | b | 36/130 = 27.7% (71/130 run) | 0/57 = 0.0% (0/57 run) | 36/187 = 19.3% (71/187 run) | 5 | 0 | 0 | 150 |
| vlaa_gui | noskills | **avg** | 49.5/130 = 38.1% | 17.0/57 = 29.8% | 66.5/187 = 35.6% | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 34 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| vlaa_gui | noskills | a | 26/34 |
| vlaa_gui | noskills | b | 9/34 (14 run) |
