#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
AIAA_PYTHON="${PYTHON:-python3}"
"$AIAA_PYTHON" baseline_study/scripts/rebuild_analysis.py
PYTHONPATH="$PWD/extension_A/src" "$AIAA_PYTHON" extension_A/scripts/rebuild_A_analysis.py
