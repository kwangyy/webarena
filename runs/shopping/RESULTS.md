# shopping benchmark report (2026-12-24 16:50:19 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 63/130 = 48.5% | 34/57 = 59.6% | 97/187 = 51.9% | 20 | 0 | 0 | 167 |
| vlaa_gui | noskills | b | 59/130 = 45.4% (123/130 run) | 0/57 = 0.0% (0/57 run) | 59/187 = 31.6% (123/187 run) | 12 | 0 | 0 | 204 |
| vlaa_gui | noskills | **avg** | 61.0/130 = 46.9% | 17.0/57 = 29.8% | 78.0/187 = 41.7% | | | | |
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
| vlaa_gui | noskills | b | 21/34 (28 run) |
