#!/usr/bin/env python
"""Run one WebArena / VisualWebArena task with the openJiuwen browser sub-agent.

Runs inside the *openJiuwen* virtualenv (``pip install openjiuwen`` or an
editable install of github.com/openjiuwen-ai/agent-core). It attaches the
agent to the Chrome that ``task_env.py prepare`` already set up, over CDP.

    python run_agent.py --task <dir>/agent_task.json --cdp http://127.0.0.1:9222 --out <dir>/agent_result.json

Model settings come from the same variables the openJiuwen examples use:
MODEL_PROVIDER, MODEL_NAME, API_KEY, API_BASE (and LLM_SSL_VERIFY).
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import mimetypes
import os
import re
import time
from pathlib import Path

from openjiuwen.core.foundation.llm import init_model
from openjiuwen.core.foundation.tool import McpServerConfig, Tool, ToolCard, ToolOutput
from openjiuwen.harness.factory import create_deep_agent
from openjiuwen.harness.subagents import create_browser_agent
from openjiuwen.harness.tools.browser_move.playwright_runtime.config import BrowserInstanceConfig

ANSWER_RE = re.compile(r"<answer>(.*?)</answer>", re.S | re.I)

PROMPT = """You are being evaluated on a web task in a self-hosted sandbox.

TASK: {intent}

The browser is already logged in and open at: {start_urls}
Only use these sandbox sites ({sites}); there is no access to the public internet.
{image_note}
Rules:
- Do not ask the user anything; work autonomously until the task is done.
- If the task asks you to find or navigate to a page, finish with the browser ON that page.
- If the task asks you to change something (post, edit, order, settings ...), make the change and confirm it saved.
- If the task asks for information, give it as short and exact as possible (just the value, list or number).
- If the task is impossible on these sites, answer N/A.

When you are done, end your reply with exactly one line of the form
<answer>YOUR FINAL ANSWER</answer>
(use <answer>DONE</answer> for pure navigation/action tasks with nothing to report).
"""


DEEP_SYSTEM_PROMPT = """You are a web agent operating a real Chrome browser through the Playwright tools.
Work step by step: look at the page (browser_snapshot for structure, browser_take_screenshot when the
task depends on what things look like), then act (click, type, select, navigate, tabs).
Prefer element refs from the latest snapshot; use the x/y mouse tools only for purely visual targets.
Never claim success without evidence on the page. Finish with the exact <answer>...</answer> line
the task asks for."""


class ViewTaskImageTool(Tool):
    """Shows the task's input image(s) to the model as multimodal input.

    A ``multimodal`` list of data-URL images in ``ToolOutput.data`` is forwarded to
    the model as image input right after the tool message (the mechanism read_file
    and Playwright screenshots use). Subclass ``Tool`` directly: a ``@tool`` function's
    return value is serialised to plain data and its images would be dropped.
    """

    def __init__(self, paths: list[str]):
        super().__init__(
            ToolCard(
                name="view_task_image",
                description="Show the task's input image number `index` (0-based). "
                "Call this before acting on any task that refers to an image.",
                input_params={
                    "type": "object",
                    "properties": {"index": {"type": "integer", "description": "0-based image index"}},
                    "required": ["index"],
                },
            )
        )
        self.paths = paths

    async def invoke(self, inputs, **kwargs) -> ToolOutput:
        index = int((inputs or {}).get("index", 0))
        if not 0 <= index < len(self.paths):
            return ToolOutput(success=False, error=f"index must be in [0, {len(self.paths) - 1}]")
        path = self.paths[index]
        mime = mimetypes.guess_type(path)[0] or "image/png"
        data_url = f"data:{mime};base64,{base64.b64encode(Path(path).read_bytes()).decode()}"
        return ToolOutput(
            success=True,
            data={
                "content": f"Input image {index} is attached as multimodal input.",
                "multimodal": [
                    {"type": "image", "source": "task_input", "source_path": path, "mime_type": mime, "data_url": data_url}
                ],
            },
        )

    async def stream(self, inputs, **kwargs):
        yield await self.invoke(inputs, **kwargs)


async def run(args: argparse.Namespace) -> dict:
    task = json.loads(Path(args.task).read_text())
    model = init_model(
        provider=os.environ.get("MODEL_PROVIDER", "OpenAI"),
        model_name=os.environ["MODEL_NAME"],
        api_key=os.environ["API_KEY"],
        api_base=os.environ.get("API_BASE", "https://api.openai.com/v1"),
        temperature=float(os.environ.get("TEMPERATURE", "0")),
        verify_ssl=os.environ.get("LLM_SSL_VERIFY", "true").lower() in ("1", "true", "yes"),
    )

    images = task.get("images") or []
    tools = [ViewTaskImageTool(images)] if images else None
    image_note = (
        f"This task comes with {len(images)} input image(s). Call view_task_image(index) to look at them first.\n"
        if images
        else ""
    )

    workspace = str(Path(args.out).parent / "workspace")
    if args.agent == "browser":
        # Pre-built openJiuwen browser sub-agent: Playwright MCP + probes, batching,
        # progress tracking. DOM/text-centric: it does not pass screenshots to the model.
        agent = create_browser_agent(
            model,
            language="en",
            max_iterations=args.max_iterations,
            tools=tools,
            workspace=workspace,
            browser_instance=BrowserInstanceConfig(
                key=f"wa-{task['task_id']}",
                driver_mode="remote",
                cdp_url=args.cdp,
            ),
            # "vision" adds coordinate-based mouse tools for visually positioned targets.
            browser_capabilities=["vision"] if args.vision else None,
        )
    else:
        # Plain DeepAgent + official Playwright MCP with image content bridged to the
        # model: screenshots and task images are seen as real image input (needed for VWA).
        pw_cmd = os.environ.get("PLAYWRIGHT_MCP_COMMAND", "npx")
        pw_args = ["-y", "@playwright/mcp@0.0.78"] if Path(pw_cmd).name == "npx" else []
        pw_args += [f"--cdp-endpoint={args.cdp}", "--caps=vision", f"--output-dir={Path(args.out).parent / 'pw-output'}"]
        if os.environ.get("WA_ALLOWED_ORIGINS"):
            pw_args.append(f"--allowed-origins={os.environ['WA_ALLOWED_ORIGINS']}")
        mcp = McpServerConfig(
            server_id=f"playwright_wa_{task['task_id']}",
            server_name="playwright",
            server_path="stdio://playwright",
            client_type="stdio",
            params={"command": pw_cmd, "args": pw_args},
            include_image_content=True,
        )
        agent = create_deep_agent(
            model=model,
            system_prompt=DEEP_SYSTEM_PROMPT,
            mcps=[mcp],
            tools=tools,
            max_iterations=args.max_iterations,
            workspace=workspace,
            language="en",
        )

    query = PROMPT.format(
        intent=task["intent"],
        start_urls=" and ".join(task["start_urls"]) or "about:blank",
        sites=", ".join(task["sites"]),
        image_note=image_note,
    )

    t0 = time.time()
    try:
        result = await asyncio.wait_for(
            agent.invoke({"query": query, "conversation_id": f"wa-task-{task['task_id']}"}),
            timeout=args.timeout,
        )
        error = None
    except Exception as exc:  # keep going: an errored run is scored on whatever state it left
        result, error = {}, repr(exc)

    output = str(result.get("output") or "")
    m = ANSWER_RE.findall(output)
    answer = m[-1].strip() if m else ""
    if answer.upper() == "DONE":
        answer = ""
    progress = result.get("progress_state") or {}
    out = {
        "task_id": task["task_id"],
        "answer": answer,
        "result_type": result.get("result_type"),
        "last_page_url": (progress.get("last_page") or {}).get("url") or None,
        "error": error,
        "seconds": round(time.time() - t0, 1),
        "raw_output": output,
    }
    # Write before returning: MCP stdio teardown can raise while asyncio.run() exits.
    Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("task_id", "answer", "result_type", "error", "seconds")}), flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True)
    ap.add_argument("--cdp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-iterations", type=int, default=int(os.environ.get("WA_MAX_ITERATIONS", "40")))
    ap.add_argument("--timeout", type=float, default=float(os.environ.get("WA_TASK_TIMEOUT_S", "900")))
    ap.add_argument("--vision", action="store_true", help="also expose the Playwright 'vision' (x/y mouse) tools")
    ap.add_argument("--agent", choices=["browser", "deep"], default=os.environ.get("WA_AGENT", "browser"),
                    help="browser = openJiuwen browser sub-agent (text/DOM); deep = DeepAgent + Playwright MCP with screenshots")
    args = ap.parse_args()
    try:
        asyncio.run(run(args))
    except Exception as exc:  # teardown noise after the result was written
        if not Path(args.out).exists():
            raise
        print(f"[run_agent] ignored shutdown error: {exc!r}")


if __name__ == "__main__":
    main()
