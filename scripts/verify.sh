#!/usr/bin/env bash
# Adapted from Lean-Research-Template. Verify the whole library.
set -euo pipefail
mkdir -p logs
python3 scripts/verify.py --cache "$@" 2>&1 | tee logs/verify.log
