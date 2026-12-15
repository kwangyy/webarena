"""Agent S3 (simular-ai/Agent-S, gui_agents.s3), built as osworld_setup/s3/run_local.py builds it.

Worker + reflection on the main model, OSWorldACI grounding on a UI-TARS-style
model; no code agent (env=None hides call_code_agent) and no behaviour best-of-N.
"""

from typing import Optional

from gui_agents.s3.agents.agent_s import AgentS3
from gui_agents.s3.agents.grounding import OSWorldACI, agent_action

from other_agents.adapters import HIDDEN_ACTION_ERROR, Models


def _hidden(*args, **kwargs):
    raise RuntimeError(HIDDEN_ACTION_ERROR)


class WebArenaACI(OSWorldACI):
    final_answer: Optional[str] = None

    @agent_action
    def done(self, answer: str = ""):
        """End the task. Call it once, when you are finished. For a question, answer is only the requested
        information, exactly as the website shows it (e.g. 'Quest Lumaflex Band', '25.99', '2022-03-04'). For a task
        that changes or shows something, answer is 'Done', called while the browser shows the result.
        Args:
            answer:str, the final answer
        """
        self.final_answer = str(answer).strip()
        return "DONE"

    @agent_action
    def fail(self):
        """End the task as impossible: what it asks for does not exist on these websites or cannot be done here.
        It is recorded as the answer N/A."""
        return "FAIL"

    # Not offered (no @agent_action): no other applications, files or code execution.
    open = switch_applications = set_cell_values = call_code_agent = _hidden


class Adapter:
    def __init__(self, models: Models, screen: tuple[int, int], results_dir: str) -> None:
        engine_params = {"engine_type": "open_router", "model": models.model,
                         "base_url": models.api_base, "api_key": models.api_key}
        grounding_params = {"engine_type": "open_router", "model": models.ground_model,
                            "base_url": models.ground_api_base, "api_key": models.ground_api_key,
                            "grounding_width": models.grounding_width, "grounding_height": models.grounding_height}
        self.aci = WebArenaACI(env=None, platform="linux", engine_params_for_generation=engine_params,
                               engine_params_for_grounding=grounding_params, width=screen[0], height=screen[1])
        self.agent = AgentS3(engine_params, self.aci, platform="linux", max_trajectory_length=8,
                             enable_reflection=True)
        self.agent.reset()

    @property
    def answer(self) -> Optional[str]:
        return self.aci.final_answer

    def predict(self, instruction: str, screenshot: bytes, last_step: bool) -> tuple[dict, str]:
        info, actions = self.agent.predict(instruction=instruction, observation={"screenshot": screenshot})
        return info, actions[0] if actions else "WAIT"
