"""A scripted stand-in for a model-driven agent, for tests and for a model-free smoke test of a server.

It plays the pyautogui actions of a JSON file (SCRIPTED_ACTIONS) one per step,
then calls done() with the file's answer:

    {"actions": ["import pyautogui; pyautogui.hotkey('ctrl', 'l')", ...], "answer": "Done"}

It needs no agent package, so any of the agent venvs can run it.
"""
import json
import os
from typing import Optional

from other_agents.adapters import Models


class Adapter:
    def __init__(self, models: Models, screen: tuple, results_dir: str) -> None:
        with open(os.environ["SCRIPTED_ACTIONS"], encoding="utf-8") as f:
            script = json.load(f)
        self.actions = list(script.get("actions", []))
        self.final_answer = str(script.get("answer", ""))
        self.answer: Optional[str] = None

    def predict(self, instruction: str, screenshot: bytes, last_step: bool) -> tuple:
        info = {"screenshot_bytes": len(screenshot), "instruction_chars": len(instruction)}
        if self.actions:
            return info, self.actions.pop(0)
        self.answer = self.final_answer
        return info, "DONE"
