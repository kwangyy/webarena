# shopping_admin benchmark report (2026-12-23 03:24:21 UTC)

Model deepseek/deepseek-v4.1-flash, grader openai/gpt-4.1. Scores are out of 91 readers, 91 writers, 182 total.

| Agent | Skills | Pass | Readers | Writers | Total | Timeouts | Stopped early | Gave up | Median s/task |
|---|---|---|---|---|---|---|---|---|---|
| agent_s3 | noskills | a | not run | | | | | | |
| agent_s3 | noskills | b | not run | | | | | | |
| os_symphony | noskills | a | not run | | | | | | |
| os_symphony | noskills | b | not run | | | | | | |
| vlaa_gui | noskills | a | not run | | | | | | |
| vlaa_gui | noskills | b | not run | | | | | | |
| agent_s3 | skills | a | not run | | | | | | |
| agent_s3 | skills | b | not run | | | | | | |
| os_symphony | skills | a | 65/91 = 71.4% | 70/91 = 76.9% | 135/182 = 74.2% | 20 | 0 | 0 | 312 |
| os_symphony | skills | b | 65/91 = 71.4% | 68/91 = 74.7% (90/91 run) | 133/182 = 73.1% (181/182 run) | 23 | 0 | 1 | 300 |
| os_symphony | skills | **avg** | 65.0/91 = 71.4% | 69.0/91 = 75.8% | 134.0/182 = 73.6% | | | | |
| vlaa_gui | skills | a | 60/91 = 65.9% (85/91 run) | 22/91 = 24.2% (27/91 run) | 82/182 = 45.1% (112/182 run) | 9 | 0 | 0 | 152 |
| vlaa_gui | skills | b | not run | | | | | | |

## The 26 LLM-graded tasks (fuzzy_match)

| Agent | Skills | Pass | Score |
|---|---|---|---|
| os_symphony | skills | a | 14/26 |
| os_symphony | skills | b | 15/26 |
| vlaa_gui | skills | a | 14/26 (23 run) |

## Readers rerun after writers

These readers crashed in pass a with the vlaa_gui bug fixed on Dec 23 (AttributeError completed_tasks). Their first results were set aside, and they were rerun after some pass-a writers had already changed the site. Their pass-a scores above are from the rerun.

| Agent | Run | First score (crashed) | Rerun score |
|---|---|---|---|
| vlaa_gui | 62_sa_skills_a_r | 0.0 | pending |
| vlaa_gui | 107_sa_skills_a_r | 0.0 | pending |
| vlaa_gui | 183_sa_skills_a_r | 1.0 | pending |
| vlaa_gui | 197_sa_skills_a_r | 0.0 | pending |
| vlaa_gui | 204_sa_skills_a_r | 0.0 | pending |
| vlaa_gui | 348_sa_skills_a_r | 0.0 | pending |
