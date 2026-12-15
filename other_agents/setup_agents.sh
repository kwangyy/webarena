#!/usr/bin/env bash
# Build one venv per agent in the repository root, from the clones setup_server.sh pins:
#   .venv-agent-s3     Agent S3      ./agent-s      (gui_agents.s3)
#   .venv-vlaa-gui     VLAA-GUI      ./vlaa-gui     (vlaa_gui)
#   .venv-os-symphony  OS-Symphony   ./os-symphony  (mm_agents.os_symphony, used from the clone)
# Then runs each adapter's test in its venv. Re-runnable. Needs uv, and the system packages in
# other_agents/README.md (xvfb, xclip, tesseract-ocr).
#   other_agents/setup_agents.sh                 # all three
#   other_agents/setup_agents.sh vlaa_gui        # one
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

vlaa_gui() {
  uv venv -q --allow-existing -p 3.12 .venv-vlaa-gui
  uv pip install -q --python .venv-vlaa-gui/bin/python -e ./vlaa-gui
  uv pip install -q --python .venv-vlaa-gui/bin/python psutil pydantic requests $COMMON
}

os_symphony() {
  uv venv -q --allow-existing -p 3.12 .venv-os-symphony
  # Its requirements.txt is a full conda export (file:// pins, 300+ packages); these are what
  # mm_agents/os_symphony imports. easyocr brings torch and torchvision: take both CPU builds first, from the
  # same index (PyPI's torchvision is built for its own torch and fails with "torchvision::nms does not exist").
  uv pip install -q --python .venv-os-symphony/bin/python torch torchvision --index-url https://download.pytorch.org/whl/cpu
  uv pip install -q --python .venv-os-symphony/bin/python openai anthropic backoff numpy pyautogui pytesseract \
      easyocr imagehash rapidfuzz scikit-image pyyaml $COMMON
}

declare -A CLONE=([agent_s3]=agent-s [vlaa_gui]=vlaa-gui [os_symphony]=os-symphony)
declare -A VENV=([agent_s3]=.venv-agent-s3 [vlaa_gui]=.venv-vlaa-gui [os_symphony]=.venv-os-symphony)
agents=("$@")
[ ${#agents[@]} -eq 0 ] && agents=(agent_s3 vlaa_gui os_symphony)
for a in "${agents[@]}"; do
  [ -n "${CLONE[$a]:-}" ] || { echo "unknown agent: $a (agent_s3, vlaa_gui, os_symphony)" >&2; exit 2; }
  [ -d "${CLONE[$a]}" ] || { echo "${CLONE[$a]}/ missing: run ./setup_server.sh first" >&2; exit 1; }
  echo "== $a"
  "$a"
  # The adapter's own check (no model or sites needed; xvfb-run because importing pyautogui needs a display).
  # The other agents' tests skip.
  xvfb-run -a "${VENV[$a]}/bin/python" -m pytest -q -p no:cacheprovider other_agents/tests/test_adapters.py
done
