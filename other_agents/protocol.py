"""What the agent process leaves for the parent. No imports, so every venv can use it."""

ANSWER_FILE = "answer.json"  # {"answer": str, "by": "done" | "fail", ...}, written by gui_agent.py
FINAL_URL_FILE = "final_url.txt"  # written by the parent: the URL of the tab that was graded
EXIT_NO_ANSWER = 3  # the agent stopped (step limit) without calling done() or fail()
SUMMARY_FILE = "agent_summary.json"  # always written by gui_agent.py: steps, how it ended, blocked actions
