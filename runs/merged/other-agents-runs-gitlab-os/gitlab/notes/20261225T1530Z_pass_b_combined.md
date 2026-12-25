# os_symphony, GitLab, no skills: pass a and combined pass b (slim image)
Pass b joins 114 runs from cloud-5 (this branch), 37 from cloud-6 (other-agents-runs-gitlab-vlaa, 3ac45011) and 29 from cloud-2 (other-agents-runs-2, eb3d2947). Every task is present once. RESULTS.md on this branch counts only cloud-5's runs.

| | Readers | Writers | Total | Timeouts | Median s/task | Cost |
|---|---|---|---|---|---|---|
| Pass a | 46/69 = 66.7% | 88/111 = 79.3% | 134/180 = 74.4% | 18 | 250 | $6.76 for the 70 runs logged |
| Pass b | 45/69 = 65.2% | 87/111 = 78.4% | 132/180 = 73.3% | 20 | 274 | $17.21 for all 180 |
| Average | 45.5/69 = 65.9% | 87.5/111 = 78.8% | 133/180 = 73.9% | | | |

No run stopped early in either pass.
- Pass b sites, each reset separately: cloud-5 readers 45/69 and writers 389-485 36/45; cloud-6 writers 522-670 27/37; cloud-2 writers 736-811 24/29.
- Pass a sites: readers and writers 389-668 on the first; writers 669-811 on a fresh site after the machine was lost.
- LLM-graded tasks (168, 173-177, 783, 789): a 4/8, b 5/8. Empty answers after timeouts were credited: 783, 789 in a; 168, 783, 789 in b.
- 0/16 in both passes: 293-297, 441-445, 590-592, 658-660 (see the unwinnable tasks note). Without them: a 134/164 = 81.7%, b 132/164 = 80.5%.
- 749 in pass a: the agent lost the browser, gave up, and grading then failed because the browser was closed. Scored 0.
- Same result in both passes: 164 of 180 tasks (125 passed twice, 39 failed twice). Only a: 106 170 306 340 418 669 670 806 810. Only b: 104 136 175 411 412 661 749.
