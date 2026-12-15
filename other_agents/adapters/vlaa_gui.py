"""VLAA-GUI (UCSC-VLAA/VLAA-GUI), built and run as vlaa_gui/run_agent.py does on Linux.

Manager/worker with reflection, the gate (loop detection, feasibility check)
and the Completeness Verifier, which checks every done() against the screen
and sends the agent back to work when it is not convinced, as in run_agent.
Off: the coding agent (action space "pyautogui", not "pyautogui_coding") and
the search agent (search_engine None).

The main model goes through VLAA-GUI's "vllm" engine, which is a plain
OpenAI-compatible chat-completions client. Its "openai" engine uses OpenAI's
stateful Responses API (previous_response_id), which OpenRouter does not keep.
"""

from typing import Optional

from vlaa_gui.agents.agent import Agent
from vlaa_gui.agents.grounding import OSWorldACI, agent_action
from vlaa_gui.agents.verifier_agent import VerifierAgent

from other_agents.adapters import HIDDEN_ACTION_ERROR, Models


def _hidden(*args, **kwargs):
    raise RuntimeError(HIDDEN_ACTION_ERROR)


class WebArenaACI(OSWorldACI):
    final_answer: Optional[str] = None

    @agent_action
    def done(self, answer: str = ""):
        """End the task with success and give its answer. Call it once, when you are finished. For a question, answer
        is only the requested information, exactly as the website shows it (e.g. 'Quest Lumaflex Band', '25.99',
        '2022-03-04'). For a task that changes or shows something, answer is 'Done', called while the browser shows
        the result."""
        self.final_answer = str(answer).strip()
        self.returned_info = self.final_answer
        return "DONE"

    @agent_action
    def fail(self):
        """Report that the task is infeasible: what it asks for does not exist on these websites or cannot be done
        here. It is recorded as the answer N/A."""
        return "FAIL"

    # Not offered (no @agent_action): no other applications, files, code execution or web search.
    open = switch_applications = set_cell_values = call_code_agent = call_search_agent = _hidden


class Adapter:
    def __init__(self, models: Models, screen: tuple[int, int], results_dir: str) -> None:
        engine_params = {"engine_type": "vllm", "model": models.model, "base_url": models.api_base,
                         "api_key": models.api_key, "thinking": False}
        grounding_params = {"engine_type": "vllm", "model": models.ground_model,
                            "base_url": models.ground_api_base, "api_key": models.ground_api_key,
                            "thinking": False, "grounding_width": models.grounding_width,
                            "grounding_height": models.grounding_height}
        unused_searcher = {"engine_type": "vllm", "model": models.model, "base_url": models.api_base,
                           "api_key": models.api_key}
        self.aci = WebArenaACI(platform="linux", env=None, engine_params_for_generation=engine_params,
                               engine_params_for_grounding=grounding_params,
                               engine_params_for_searcher=unused_searcher, width=screen[0], height=screen[1],
                               grounding_model_type="unified",
                               # Built even with coding off (it refuses empty params); never called.
                               code_agent_engine_params=dict(engine_params))
        self.agent = Agent(engine_params, self.aci, platform="linux", action_space="pyautogui",
                           observation_type="screenshot", search_engine=None, with_reflection=True,
                           reflection_engine_params=dict(engine_params), memory_type="null",
                           memory_root_path=results_dir, coding_agent_flag=False,
                           enable_gate=True, loop_detection=True, feasibility_check=True)
        self.verifier = VerifierAgent(engine_params, platform="linux")
        # The verifier always asks for thinking (call_llm_safe_with_thinking), which the vllm engine lacks:
        # every DONE then fails with "Thinking is not enabled for this engine". Give it the fallback
        # LMMEngineOpenAI has when thinking is off: a plain call, no thoughts.
        engine = self.verifier.agent.engine
        engine.thinking = True
        engine.generate_with_thinking = lambda messages, **kw: (engine.generate(messages, **kw), None)
        self.instruction: Optional[str] = None
        self.traj_lines: list[str] = []
        self.agent.reset()

    @property
    def answer(self) -> Optional[str]:
        return self.aci.final_answer

    def predict(self, instruction: str, screenshot: bytes, last_step: bool) -> tuple[dict, str]:
        if instruction != self.instruction:
            self.instruction, self.traj_lines = instruction, [f"Task: {instruction}"]
        obs = {"screenshot": screenshot}
        info, code = self.agent.predict(instruction=instruction, observation=obs)
        action = code[0] if code else "WAIT"
        if action.strip() != "DONE":
            return info, action
        # run_agent's Completeness Verifier: a DONE stands only if the verifier sees the task complete.
        verdict = self.verifier.verify_completion(instruction=instruction, observation=obs,
                                                  trajectory="\n".join(self.traj_lines),
                                                  executor_plan=info.get("executor_plan"))
        info = {**info, "verifier": verdict}
        if verdict.get("complete"):
            return info, "DONE"
        self.traj_lines.append(f"Verifier rejected DONE: reason={verdict.get('reason')}, "
                               f"missing_steps={verdict.get('missing_steps')}")
        self.agent.restart_after_failed_verification(reason=verdict.get("reason", ""),
                                                     missing_steps=verdict.get("missing_steps", ""))
        self.aci.final_answer = None
        return info, "NEXT"
