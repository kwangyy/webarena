# shopping benchmark report (2026-12-24 18:33:40 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | 66/130 = 50.8% | 31/57 = 54.4% | 97/187 = 51.9% | 31 | 0 | 0 | 229 |
| os_symphony | noskills | b | 43/130 = 33.1% (99/130 run) | 0/57 = 0.0% (0/57 run) | 43/187 = 23.0% (99/187 run) | 16 | 0 | 0 | 207 |
| os_symphony | noskills | **avg** | 54.5/130 = 41.9% | 15.5/57 = 27.2% | 70.0/187 = 37.4% | | | | |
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
| os_symphony | noskills | b | 11/34 (18 run) |
