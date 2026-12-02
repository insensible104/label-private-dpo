#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source /usr/local/Ascend/ascend-toolkit/set_env.sh >/dev/null 2>&1
export PYTHONPATH="$PWD/src"
export TOKENIZERS_PARALLELISM=false
export MPLCONFIGDIR="$PWD/runs/plot-cache"
exec .venv/bin/python -u scripts/run_all.py
