Apply prompt fixes to the shopping skill that are designed to get success on these tasks. After each changes, reran each tasks 2 passes and record the new suceed rate compared to the runs in shopping187_analysis.md.

Task 509 - 510, 792 and 793, tell the agent that what the grader mean when saying "Highest rated" or "Best rating" is to sort by price and only consider the listing in the first page (12 items), pick the highest rated with >5 reviews. If there is none, answer N/A

Task 585 - 589, also tell the agent to use /sales/order/history/?limit=50 to get the history directly instead of using dropdown.

Task 792 - 793, continuing from the Highest rated product prompt, tell the agent that there is no feature to filter by arbitrary price bounds so the agent should just answer N/A if asked such question.