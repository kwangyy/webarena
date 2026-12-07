#!/usr/bin/env bash
# Two passes over one site: reset the site, readers 3 at a time, then writers one at a time.
#   jiuwen_arena/run_site_passes.sh <reset-name> <tag-prefix> <readers-file> <writers-file>
set -uo pipefail
cd "$(dirname "$0")/.."
site=$1 prefix=$2 readers=$3 writers=$4
R=results/jiuwen_arena
for p in a b; do
  echo "=== pass $p: reset $site $(date)"
  jiuwen_arena/reset_sites.sh "$site" || { echo "RESET FAILED"; exit 1; }
  .venv/bin/python jiuwen_arena/run_parallel.py --tag ${prefix}${p}_r --max-parallel 3 --task-file "$readers" > $R/${prefix}${p}_r_run.log 2>&1
  .venv/bin/python jiuwen_arena/run_parallel.py --tag ${prefix}${p}_w --max-parallel 1 --task-file "$writers" > $R/${prefix}${p}_w_run.log 2>&1
  echo "=== pass $p done $(date)"; tail -1 $R/${prefix}${p}_r_run.log; tail -1 $R/${prefix}${p}_w_run.log
done
echo ALL_PASSES_DONE
