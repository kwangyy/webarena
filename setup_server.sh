#!/bin/bash
# Clone the upstream repos next to this script, at the commits this repo was tested with.
# Safe to re-run: existing clones are fetched and checked out at the pinned commit.
set -euo pipefail
cd "$(dirname "$0")"

pin() {  # pin <dir> <url> <commit>
  local dir=$1 url=$2 commit=$3
  [ -d "$dir/.git" ] || git clone "$url" "$dir"
  git -C "$dir" fetch --quiet origin
  git -C "$dir" checkout --quiet "$commit"
  echo "$dir @ $(git -C "$dir" rev-parse --short HEAD)"
}

pin webarena       https://github.com/web-arena-x/webarena.git        dce04686a56253aefba7b18a4fa0937cf1dc987b
pin visualwebarena https://github.com/web-arena-x/visualwebarena.git  89f5af29305c3d1e9f97ce4421462060a70c9a03
pin agent-core     https://github.com/openjiuwen-ai/agent-core.git    5c7c2662b7bcf3998cef975e59f75a07d3b27b22

# Other computer-use agents for other_agents/ (setup_agents.sh then builds a venv for each)
pin agent-s        https://github.com/simular-ai/Agent-S.git          e1415a86ab9fda3a7bb3c9022a2c21c1997d80e0
pin vlaa-gui       https://github.com/UCSC-VLAA/VLAA-GUI.git          6a086a3e345bc5aa56418d0939e6435c09b5e0e9
pin os-symphony    https://github.com/OS-Copilot/OS-Symphony.git      983d2f9f778cc4e19f9c6be7dc672a1245193ec0
