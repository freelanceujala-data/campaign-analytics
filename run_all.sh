#!/usr/bin/env bash
# Runs the full pipeline: generate -> clean -> analyse -> dashboard
set -euo pipefail
cd "$(dirname "$0")"

# use python3 if available, otherwise python (Windows / some conda setups)
PY="${PYTHON:-$(command -v python3 || command -v python)}"

"$PY" src/generate_data.py
"$PY" src/clean_data.py
"$PY" src/analyze.py > /dev/null
"$PY" src/dashboard.py
"$PY" src/make_banner.py
echo "Done. See reports/"
