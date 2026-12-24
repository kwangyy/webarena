# Findings to include in the final report
- 516-520 (noskills a) scored 0 although the product WAS added (rows in wishlist_item). Emma's wishlist shows 10 items per page, oldest first, and the grader reads page 1 only. Earlier writers (465-469, 512-515) plus one item added by a reader (SEPHORA brush, 23 Dec 12:53Z) had filled page 1. Agent S3 noskills a: 516 scored 1, 517-520 scored 0. No grading changed.
- 528-531: grader wants the literal text "it broke after three days of use"; agent paraphrased it (read for 528, 529, 531). 529 also used the wrong order.
- 521: footer form subscribed emma.lopez@example.com as a guest (customer_id 0), so the account's General Subscription box stays unticked. Agent S3 also 0.
- Empty-answer credit: 368 (a). Check 792, 793.
- 510 rerun after the credit error; usage logged from that rerun onward.
- 24 Dec 09:41Z onward: rule "3 failed tries in a row = failed" (usage_hook/fail_rule.py). The 173 earlier runs never had more than 2 in a row, so it would not have changed them.
- The user asked for the average cost per pass after 3 passes with the rule.
