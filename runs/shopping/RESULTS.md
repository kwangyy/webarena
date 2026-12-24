# shopping benchmark report (2026-12-24 19:04:31 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | 66/130 = 50.8% | 31/57 = 54.4% | 97/187 = 51.9% | 31 | 0 | 0 | 229 |
| os_symphony | noskills | b | 48/130 = 36.9% (106/130 run) | 0/57 = 0.0% (0/57 run) | 48/187 = 25.7% (106/187 run) | 16 | 0 | 0 | 254 |
| os_symphony | noskills | **avg** | 57.0/130 = 43.8% | 15.5/57 = 27.2% | 72.5/187 = 38.8% | | | | |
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
| os_symphony | noskills | a | 24/34 |
| os_symphony | noskills | b | 14/34 (21 run) |
