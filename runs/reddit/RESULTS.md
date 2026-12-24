# reddit benchmark report (2026-12-24 16:07:38 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | 6/11 = 54.5% | 72/95 = 75.8% | 78/106 = 73.6% | 6 | 0 | 0 | 210 |
| os_symphony | noskills | b | 8/11 = 72.7% | 52/95 = 54.7% (60/95 run) | 60/106 = 56.6% (71/106 run) | 2 | 0 | 0 | 171 |
| os_symphony | noskills | **avg** | 7.0/11 = 63.6% | 62.0/95 = 65.3% | 69.0/106 = 65.1% | | | | |
| vlaa_gui | noskills | a | not run | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | not run | | | | | | |
| os_symphony | skills | b | not run | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | |

## The 2 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | noskills | a | 1/2 |
| os_symphony | noskills | b | 1/2 |
