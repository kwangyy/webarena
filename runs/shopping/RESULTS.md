# shopping benchmark report (2026-12-23 14:10:20 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: am1n3e/webarena-verified-shopping (slim image, not the original). Scores are out of 130 readers, 57 writers, 187 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | 40/130 = 30.8% (83/130 run) | 0/57 = 0.0% (0/57 run) | 40/187 = 21.4% (83/187 run) | 6 | 0 | 0 | 152 |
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
| vlaa_gui | noskills | a | 10/34 (15 run) |
