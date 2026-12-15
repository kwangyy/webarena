#!/usr/bin/env bash
# Build one venv per agent in the repository root, from the clones setup_server.sh pins:
#   .venv-agent-s3     Agent S3      ./agent-s      (gui_agents.s3)
# Then runs each adapter's test in its venv. Re-runnable. Needs uv, and the system packages in
# other_agents/README.md (xvfb, xclip, tesseract-ocr).
#   other_agents/setup_agents.sh                 # all of them
#   other_agents/setup_agents.sh agent_s3        # one
set -euo pipefail
cd "$(dirname "$0")/.."

# What every agent process needs besides its agent: the harness's own imports, X11 input and the clipboard.
COMMON="python-dotenv pyperclip python-xlib pillow pytest"

agent_s3() {
  uv venv -q --allow-existing -p 3.12 .venv-agent-s3
  # gui-agents' setup.py also pulls paddleocr/paddlepaddle, together, selenium, fastapi ...; Agent S3 itself
  # imports none of them, so the package goes in without them and with what gui_agents/s3 imports.
  uv pip install -q --python .venv-agent-s3/bin/python --no-deps -e ./agent-s
  uv pip install -q --python .venv-agent-s3/bin/python numpy backoff openai anthropic pytesseract \
      opencv-python-headless pyautogui tiktoken $COMMON
}



declare -A CLONE=([agent_s3]=agent-s)
declare -A VENV=([agent_s3]=.venv-agent-s3)
agents=("$@")
[ ${#agents[@]} -eq 0 ] && agents=(agent_s3)
for a in "${agents[@]}"; do
  [ -n "${CLONE[$a]:-}" ] || { echo "unknown agent: $a (agent_s3)" >&2; exit 2; }
  [ -d "${CLONE[$a]}" ] || { echo "${CLONE[$a]}/ missing: run ./setup_server.sh first" >&2; exit 1; }
  echo "== $a"
  "$a"
  # The adapter's own check (no model or sites needed; xvfb-run because importing pyautogui needs a display).
  # The other agents' tests skip.
  xvfb-run -a "${VENV[$a]}/bin/python" -m pytest -q -p no:cacheprovider other_agents/tests/test_adapters.py
done
