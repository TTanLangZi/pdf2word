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
  echo "或按 docs/从Mac获取Windows运行包.md 在网页上下载 Artifacts。"
  exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "请先登录: gh auth login"
  exit 1
fi

# 解析 GitHub 仓库 owner/repo
resolve_repo() {
  if [[ -n "${GH_REPO:-}" ]]; then
    echo "$GH_REPO"
    return
  fi
  if git rev-parse --git-dir >/dev/null 2>&1; then
    local url
    url="$(git remote get-url origin 2>/dev/null || true)"
    if [[ -n "$url" ]]; then
      if [[ "$url" =~ github\.com[:/]([^/]+)/([^/.]+) ]]; then
        echo "${BASH_REMATCH[1]}/${BASH_REMATCH[2]}"
        return
      fi
    fi
  fi
  return 1
}

REPO="$(resolve_repo || true)"
if [[ -z "${REPO:-}" ]]; then
  echo "错误: 当前目录不是 git 仓库，且未设置 GH_REPO。"
  echo ""
  echo "请先完成其一："
  echo "  1) 初始化并关联 GitHub 仓库："
  echo "       cd $ROOT"
  echo "       git init && git add . && git commit -m \"init\""
  echo "       git remote add origin https://github.com/你的用户名/pdf2word.git"
  echo "       git push -u origin main"
  echo ""
  echo "  2) 或临时指定仓库后下载："
  echo "       export GH_REPO=你的用户名/pdf2word"
  echo "       ./scripts/download_packages.sh"
  exit 1
fi

echo "使用仓库: $REPO"

RELEASE_DIR="$ROOT/运行包"
mkdir -p "$RELEASE_DIR"

echo "查找最近一次成功的 build-packages 构建 …"
RUN_ID="$(gh run list -R "$REPO" --workflow=build-packages.yml --limit=10 --json databaseId,conclusion \
  | python3 -c "
import json, sys
runs = json.load(sys.stdin)
for r in runs:
    if r.get('conclusion') == 'success':
        print(r['databaseId'])
        break
else:
    sys.exit(1)
" 2>/dev/null)" || {
  echo "未在 $REPO 找到成功的 build-packages 构建。"
  echo "请先在 GitHub 网页: Actions → build-packages → Run workflow"
  echo "或: gh workflow run build-packages.yml -R $REPO"
  exit 1
}

echo "下载 run #$RUN_ID …"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

gh run download "$RUN_ID" -R "$REPO" --dir "$TMP"

for plat in macos windows linux; do
  src="$TMP/运行包-$plat"
  [[ -d "$src" ]] || continue
  dest="$RELEASE_DIR/$plat"
  rm -rf "$dest"
  mkdir -p "$dest"
  cp -R "$src"/* "$dest/"
  echo "已更新: $dest"
done

if [[ -d "$TMP/运行包-全平台/运行包" ]]; then
  cp "$TMP/运行包-全平台/运行包/README.md" "$RELEASE_DIR/README.md" 2>/dev/null || true
fi

echo ""
echo "完成。运行包目录: $RELEASE_DIR"
ls -la "$RELEASE_DIR"
