#!/usr/bin/env bash
# 从 GitHub Actions 下载运行包产物到 运行包/ 目录（需已安装并登录 gh）
#
# 若项目未 git init，请指定仓库：
#   export GH_REPO=你的用户名/pdf2word
#   ./scripts/download_packages.sh
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if ! command -v gh >/dev/null 2>&1; then
  echo "请先安装 GitHub CLI: brew install gh && gh auth login"
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "请先登录: gh auth login"
  exit 1
fi

resolve_repo() {
  if [[ -n "${GH_REPO:-}" ]]; then
    echo "$GH_REPO"
    return
  fi
  if git rev-parse --git-dir >/dev/null 2>&1; then
    local url
    url="$(git remote get-url origin 2>/dev/null || true)"
    if [[ -n "$url" ]] && [[ "$url" =~ github\.com[:/]([^/]+)/([^/.]+) ]]; then
      echo "${BASH_REMATCH[1]}/${BASH_REMATCH[2]}"
      return
    fi
  fi
  return 1
}

REPO="$(resolve_repo || true)"
if [[ -z "${REPO:-}" ]]; then
  echo "错误: 请设置 export GH_REPO=用户名/pdf2word"
  exit 1
fi

echo "使用仓库: $REPO"

RELEASE_DIR="$ROOT/运行包"
mkdir -p "$RELEASE_DIR"

# 优先：整体 workflow 成功的 run
RUN_ID="$(gh run list -R "$REPO" --workflow=build-packages.yml --limit=15 --json databaseId,conclusion \
  | python3 -c "
import json, sys
for r in json.load(sys.stdin):
    if r.get('conclusion') == 'success':
        print(r['databaseId'])
        break
else:
    sys.exit(1)
" 2>/dev/null || true)"

# 否则：最近一次 run，按产物名逐个下载（允许部分平台成功）
if [[ -z "${RUN_ID:-}" ]]; then
  echo "未找到全部成功的构建，尝试从最近一次 run 下载各平台产物 …"
  RUN_ID="$(gh run list -R "$REPO" --workflow=build-packages.yml --limit=1 --json databaseId --jq '.[0].databaseId')"
fi

if [[ -z "${RUN_ID:-}" ]]; then
  echo "未找到任何 build-packages 记录。"
  echo "请先: gh workflow run build-packages.yml -R $REPO"
  exit 1
fi

echo "使用 workflow run #$RUN_ID"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
DOWNLOADED=0

for plat in macos windows linux; do
  if gh run download "$RUN_ID" -R "$REPO" --name "运行包-$plat" --dir "$TMP" 2>/dev/null; then
    src="$TMP"
    [[ -d "$TMP/运行包-$plat" ]] && src="$TMP/运行包-$plat"
    dest="$RELEASE_DIR/$plat"
    rm -rf "$dest"
    mkdir -p "$dest"
    cp -R "$src"/* "$dest/" 2>/dev/null || cp -R "$src"/. "$dest/"
    echo "已更新: $dest"
    DOWNLOADED=$((DOWNLOADED + 1))
    rm -rf "$TMP"/*
  fi
done

if [[ "$DOWNLOADED" -eq 0 ]]; then
  echo "未能下载任何产物。请打开:"
  echo "  https://github.com/$REPO/actions"
  echo "确认 build (windows-latest) 等为绿色后重试。"
  exit 1
fi

echo ""
echo "完成 ($DOWNLOADED 个平台)。目录: $RELEASE_DIR"
ls -la "$RELEASE_DIR"
