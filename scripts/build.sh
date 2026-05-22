#!/usr/bin/env bash
# macOS / Linux 打包入口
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

# 默认打包到 运行包/<当前平台>/；--app 使用 .app
if [[ "$(uname -s)" == "Darwin" ]] && [[ "${1:-}" == "--app" ]]; then
  shift
  python scripts/build.py --spec --clean "$@"
else
  python scripts/build.py --clean "$@"
fi
