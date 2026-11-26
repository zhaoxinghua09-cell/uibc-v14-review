#!/usr/bin/env bash
# Run the six-command UIBC v1.4 review suite.
# This wrapper writes receipt.json in the repository root.
set -u
cd "$(dirname "$0")"
PY=python3
if ! command -v python3 >/dev/null 2>&1; then
  PY=python
fi
"$PY" run_minimal.py
