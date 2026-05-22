#!/usr/bin/env bash
# 首次把本项目关联到 GitHub（解决 "not a git repository"）
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -z "${1:-}" ]]; then
  echo "用法: ./scripts/setup_github.sh 你的GitHub用户名/仓库名"
  echo "示例: ./scripts/setup_github.sh TTanLangZi/pdf2word"
  echo ""
  echo "请先在 https://github.com/new 创建空仓库（不要勾选 README）。"
  exit 1
fi

REPO="$1"
REMOTE="https://github.com/${REPO}.git"

if ! git rev-parse --git-dir >/dev/null 2>&1; then
  echo "→ git init"
  git init
fi

if ! git rev-parse HEAD >/dev/null 2>&1; then
  echo "→ 首次提交"
  git add .
  git commit -m "初始提交：PDF 转 Word 批量工具"
fi

if git remote get-url origin >/dev/null 2>&1; then
  echo "→ 更新 origin 为 $REMOTE"
  git remote set-url origin "$REMOTE"
else
  echo "→ 添加 origin $REMOTE"
  git remote add origin "$REMOTE"
fi

git branch -M main 2>/dev/null || true

echo ""
echo "接下来在终端执行（会要求登录 GitHub）："
echo "  git push -u origin main"
echo ""
echo "推送成功后，触发云端打包："
echo "  gh workflow run build-packages.yml -R $REPO"
echo "  gh run watch -R $REPO"
echo ""
echo "下载 Windows 运行包："
echo "  export GH_REPO=$REPO"
echo "  ./scripts/download_packages.sh"
