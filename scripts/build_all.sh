#!/usr/bin/env bash
# 打包当前平台 → 运行包/<平台>/
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
if [[ ! -d ".venv" ]]; then
  "$PYTHON" -m venv .venv
fi
# shellcheck source=/dev/null
source ".venv/bin/activate"

pip install -q -r requirements.txt -r requirements-build.txt
python scripts/build_all.py "$@"
