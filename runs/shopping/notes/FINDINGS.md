# Findings for the final report (main session)
- Slim image. agent_s3 noskills pass a, writers 517-520: the product was added (database rows, "added to your Wish List" banner)
  but scored 0. Earlier writers (465-469, 511-516) had already put 10 items in the wish list; Magento shows 10 per page,
  oldest first, and the grader reads page 1 only. An effect of running the writers cumulatively, not an agent error. Scores not changed.
- Empty answer credited on N/A fuzzy tasks (timeouts), pass a readers: 225 368 792 793 796.
- Writers 528-531: the 528 message says "broke after only three days of use"; the grader needs "it broke after three days of use".
- Writer 521: subscribed emma.lopez@example.com, not the account's own address.
- 586: gave 5 stars instead of 4; 587: reviewed a different PS3 controller. Both zeros fair.
- 653/654: task text says "after just three days of use", grader needs "it broke after three days of use"; typed text not confirmed; 655-657 may be the same.
- 528-531 (pass a): agent typed "broke after only three days of use"; 653 and 656 typed "It broke after just three days of use". The grader needs "it broke after three days of use", so the extra word alone fails them. 656 also misread the SKU (B0041MSF25 for B0041MSF2S).
- Pass a final: readers 68/130, writers 34/57, total 102/187, 13 timeouts, fuzzy 23/34.
- 654, 655, 657 confirmed too: all typed "broke after just three days of use" (copied from the task text). All five of 653-657 fail on that wording.
- Empty deepseek replies (agent_s3), from usage logs of pass b tasks 272/279/281 on Dec 24: calls end at exactly 4,096 completion tokens, all reasoning, so no answer text; the agent then retries. Seen across several providers. 49 such calls out of 270 deepseek calls at 06:49 UTC, about 30% of deepseek cost in those runs.
- Dec 23 23:04 UTC: OpenRouter credits ran out; 7 readers of pass b (272 279 281 282 283 284 285) set aside and rerun on Dec 24 at the user's request.
- Usage logging starts Dec 24; earlier runs have no cost data.
  (Source of the 4,096 limit, confirmed Dec 24 by logging the request: agent_s3 itself sends max_tokens=4096 on every deepseek call.)
- 285 pass b (rerun): score 1 although it hit the 100-step limit: url_match only checks the final page, and the browser was on the right product page. The agent never called done().
- 368 pass b: credited empty answer again (timeout, N/A task).
- Rule added Dec 24 ~09:40 UTC at the user's request: 3 failed tries in a row (no usable action after the agent's own retries) end the run, score 0. Runs with it carry failed_tries_rule=3 in result.json. Pass a and 121 readers of pass b (agent_s3 noskills) ran WITHOUT it. Checked against those 308 runs, it would have ended 3: 230 (pass a, scored 1), 321 (pass a, 0), 332 (pass b, 0).
- User asked: after 3 passes with the rule, send the average cost per pass.
- 794 pass b: first real run ended by the 3-failed-tries rule (step 10, score 0). The grader would have credited its empty answer (graded_score 1).
- 792 pass b: timeout with empty answer, credited 1 by the grader (N/A task).
- 793 pass b: timeout, credited 1 by the grader (N/A task).
- RULE REMOVED Dec 24 10:36 UTC (user dropped it at 09:57: agents run as published). It was on for 9 pass b readers: 387 388 792-798. It ended one, 794 (step 10); its grader score (1, for an empty answer on an N/A task) was put back, result marked ended_by_failed_tries_rule. Not a normal run: it was cut short.
- Dec 24 13:29 UTC: user said only no-skills passes are to be run; agent_s3:skills taken off the queue (never started here).
- Pass b, same wording failure confirmed from the typed text: 528, 529, 531 ("only three days"), 653-657 ("just three days"); 530 typed "The item broke after three days of use" (grader needs "it broke ..."). 656 misread the SKU again (B00411MSF25 for B0041MSF2S).
- FINAL (Dec 24 15:50 UTC, slim image), agent_s3 no skills: pass a 102/187 (68 r, 34 w), pass b 101/187 (68 r, 33 w), average 101.5 (54.3%). Fuzzy 23/34 in both. Same result on 176 of 187 tasks. Empty answers credited: a 225 368 792 793 796; b 368 792 793 794. [superseded: 794 pass b rerun Dec 25 without the 3-failed rule, see below]
- CORRECTED FINAL (Dec 25, slim image), agent_s3 no skills: pass a 102/187, pass b 100/187 (67 r, 33 w), average 101 (54.0%). Fuzzy 23 and 22 of 34. 794 pass b rerun from a reset site without the 3-failed rule: 19 steps, answer "Done" (expected N/A), score 0; the rule-cut run is in set_aside. Credited empty answers now a 5, b 3 (368 792 793). Same result on 177 of 187 tasks.
