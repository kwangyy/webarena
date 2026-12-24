# reddit benchmark report (2026-12-24 10:53:38 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Site: WebArena-Verified's slim image (am1n3e/webarena-verified-reddit), not the original WebArena image. Scores are out of 11 readers, 95 writers, 106 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | 3 failed tries | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | | |
| os_symphony | noskills | a | not run | | | | | | | |
| os_symphony | noskills | b | not run | | | | | | | |
| vlaa_gui | noskills | a | 6/11 = 54.5% | 75/95 = 78.9% | 81/106 = 76.4% | 4 | 0 | 0 | 0 | 185 |
| vlaa_gui | noskills | b | 7/11 = 63.6% | 32/95 = 33.7% (37/95 run) | 39/106 = 36.8% (48/106 run) | 2 | 0 | 0 | 0 | 112 |
| vlaa_gui | noskills | **avg** | 6.5/11 = 59.1% | 53.5/95 = 56.3% | 60.0/106 = 56.6% | | | | | |
| agent_s3 | skills | a | not run | | | | | | | |
| agent_s3 | skills | b | not run | | | | | | | |
| os_symphony | skills | a | not run | | | | | | | |
| os_symphony | skills | b | not run | | | | | | | |
| vlaa_gui | skills | a | not run | | | | | | | |
| vlaa_gui | skills | b | not run | | | | | | | |

## The 2 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| vlaa_gui | noskills | a | 2/2 |
| vlaa_gui | noskills | b | 2/2 |
