#!/usr/bin/env bash
# Two passes over one site with one agent, as jiuwen_arena/run_site_passes.sh:
# reset the site, run its read-only tasks 3 at a time, then its site-changing tasks one at a time.
#   other_agents/run_site_passes.sh <agent> <reset-name> <tag-prefix> <readers-file> <writers-file> [run_task options...]
#   other_agents/run_site_passes.sh agent_s3 shopping shopping187 \
#       results/other_agents/shopping_readers.txt results/other_agents/shopping_writers.txt
# <reset-name> is a site of reset_sites.sh (forum, shopping, shopping_admin, gitlab), or "none" for map and wikipedia.
# Python: WebArena's venv, $WEBARENA_PYTHON or webarena/.venv/bin/python.
set -uo pipefail
cd "$(dirname "$0")/.."
agent=$1 site=$2 prefix=$3 readers=$4 writers=$5
shift 5
PY=${WEBARENA_PYTHON:-webarena/.venv/bin/python}
R=results/other_agents/$agent
mkdir -p "$R"
for p in a b; do
  echo "=== $agent pass $p: reset $site $(date)"
  if [ "$site" != none ]; then other_agents/reset_sites.sh "$site" || { echo "RESET FAILED"; exit 1; }; fi
  $PY other_agents/run_parallel.py --agent "$agent" --tag "${prefix}${p}_r" --max-parallel 3 --task-file "$readers" "$@" > "$R/${prefix}${p}_r_run.log" 2>&1
  $PY other_agents/run_parallel.py --agent "$agent" --tag "${prefix}${p}_w" --max-parallel 1 --task-file "$writers" "$@" > "$R/${prefix}${p}_w_run.log" 2>&1
  echo "=== $agent pass $p done $(date)"; tail -1 "$R/${prefix}${p}_r_run.log"; tail -1 "$R/${prefix}${p}_w_run.log"
done
echo ALL_PASSES_DONE
