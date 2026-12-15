"""OS-Symphony (OS-Copilot/OS-Symphony), built as run_os_symphony.py builds it for OSWorld.

Orchestrator + Reflection-Memory Agent on the main model, grounder on a
UI-TARS-style model, with the settings of crucial_scripts/run_os_symphony_aws_official.sh
(temperature 0.1, first image kept, 8 trajectory images, smart resize for
UI-TARS-1.5, reflection on). On the last step OS-Symphony switches to its
"eager" prompt, where only done() and fail() are allowed.

Off, through the tool config (os_symphony_tools.yaml): the coder agent, the
searcher agent (it browses the public internet in a second VM) and open().

OS-Symphony is not a package: its repository root goes on sys.path
(OS_SYMPHONY_ROOT, default ./os-symphony as setup_server.sh clones it).
"""

import os
import sys
from typing import Optional

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.abspath(os.environ.get("OS_SYMPHONY_ROOT") or os.path.join(REPO_ROOT, "os-symphony")))

from mm_agents.os_symphony.agents.os_aci import OSACI, agent_action  # noqa: E402
from mm_agents.os_symphony.agents.os_symphony import OSSymphony  # noqa: E402
from mm_agents.os_symphony.utils.process_context import set_current_result_dir  # noqa: E402

from other_agents.adapters import HIDDEN_ACTION_ERROR, Models  # noqa: E402

TOOL_CONFIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "os_symphony_tools.yaml")


def _hidden(*args, **kwargs):
    raise RuntimeError(HIDDEN_ACTION_ERROR)


class WebArenaOSACI(OSACI):
    final_answer: Optional[str] = None

    @agent_action
    def done(self, answer: str = ""):
        """
        End the task with success and give its answer. Call it once, when you are finished. For a question, answer is
        only the requested information, exactly as the website shows it (e.g. 'Quest Lumaflex Band', '25.99',
        '2022-03-04'). For a task that changes or shows something, answer is 'Done', called while the browser shows
        the result. You must ensure all visual information aligns with the user's true intent.
        """
        self.final_answer = str(answer).strip()
        return ("""DONE""", {"function": "done", "args": {"answer": self.final_answer}})

    @agent_action
    def fail(self):
        """End the task as impossible: what it asks for does not exist on these websites or cannot be done here.
        It is recorded as the answer N/A."""
        return ("""FAIL""", {"function": "fail", "args": {}})

    # Not offered (no @agent_action), besides being disabled in the tool config.
    open = call_code_agent = call_search_agent = _hidden


class Adapter:
    def __init__(self, models: Models, screen: tuple[int, int], results_dir: str) -> None:
        def main(name: str, **extra):
            return {"engine_type": "open_router", "model": models.model, "base_url": models.api_base,
                    "api_key": models.api_key, "temperature": 0.1, "agent_name": name, **extra}

        orchestrator = main("orchestrator", tool_config=TOOL_CONFIG, keep_first_image=True)
        memoryer = main("memoryer", max_images=8)
        grounder = {"engine_type": "open_router", "model": models.ground_model, "base_url": models.ground_api_base,
                    "api_key": models.ground_api_key, "grounding_width": models.grounding_width,
                    "grounding_height": models.grounding_height,
                    "grounding_smart_resize": "ui-tars-1.5" in models.ground_model.lower(),
                    "grounder_zoom_in_time": 1, "agent_name": "grounder"}
        unused_coder = main("coder", budget=20)
        unused_searcher = main("searcher", budget=20, type="vlm", engine="google")
        self.aci = WebArenaOSACI(env=None, search_env=None, platform="linux", client_password="",
                                 engine_params_for_ocr=main("ocr"), engine_params_for_grounder=grounder,
                                 engine_params_for_coder=unused_coder, engine_params_for_searcher=unused_searcher,
                                 screen_width=screen[0], screen_height=screen[1])
        self.agent = OSSymphony(orchestrator, memoryer, self.aci, platform="linux", client_password="",
                                max_trajectory_length=8, enable_reflection=True)
        set_current_result_dir(results_dir)
        self.agent.reset(result_dir=results_dir)

    @property
    def answer(self) -> Optional[str]:
        return self.aci.final_answer

    def predict(self, instruction: str, screenshot: bytes, last_step: bool) -> tuple[dict, str]:
        info, actions = self.agent.predict(instruction, {"screenshot": screenshot}, last_step)
        return info, actions[0] if actions else "WAIT"
