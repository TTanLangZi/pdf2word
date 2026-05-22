#!/usr/bin/env python3
"""
一键打包：在当前机器能打出的平台写入 运行包/ 。

- macOS 本机: 运行包/macos/
- Linux 本机:   运行包/linux/
- Windows 本机: 运行包/windows/

无法在单机上交叉编译；要一次性凑齐三端，请用:
  python scripts/build_all.py --github   # 触发 GitHub Actions（需 gh CLI 与远程仓库）
或在各系统分别执行本脚本。
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RELEASE = ROOT / "运行包"
BUILD_SCRIPT = ROOT / "scripts" / "build.py"


def current_platforms() -> list[str]:
    if sys.platform == "darwin":
        return ["macos"]
    if sys.platform in ("win32", "cygwin"):
        return ["windows"]
    if sys.platform.startswith("linux"):
        return ["linux"]
    return []


def build_local(clean: bool, use_spec_on_mac: bool) -> int:
    plats = current_platforms()
    if not plats:
        print("未识别的系统，无法打包。")
        return 1

    RELEASE.mkdir(parents=True, exist_ok=True)
    for plat in plats:
        print(f"\n========== 打包 {plat} ==========")
        cmd = [sys.executable, str(BUILD_SCRIPT), "--clean"]
        if plat == "macos" and use_spec_on_mac:
            cmd.append("--spec")
        code = subprocess.call(cmd, cwd=ROOT)
        if code != 0:
            return code
    return 0


def resolve_gh_repo() -> str | None:
    import os
    import re

    if os.environ.get("GH_REPO"):
        return os.environ["GH_REPO"]
    try:
        url = subprocess.check_output(
            ["git", "remote", "get-url", "origin"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except subprocess.CalledProcessError:
        return None
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+)", url)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def trigger_github() -> int:
    repo = resolve_gh_repo()
    if not repo:
        print("错误: 未检测到 git 仓库。请先运行:")
        print("  ./scripts/setup_github.sh 你的用户名/pdf2word")
        print("或: export GH_REPO=你的用户名/pdf2word")
        return 1
    print(f"触发 GitHub Actions 多平台构建 ({repo}) …")
    return subprocess.call(
        ["gh", "workflow", "run", "build-packages.yml", "-R", repo, "--ref", "main"],
        cwd=ROOT,
    )


def write_release_readme() -> None:
    RELEASE.mkdir(parents=True, exist_ok=True)
    readme = RELEASE / "README.md"
    readme.write_text(
        """# 运行包

各平台可执行文件目录：

| 目录 | 说明 | 运行方式 |
|------|------|----------|
| `macos/` | macOS 应用 | 双击 `Pdf2Word.app` |
| `windows/` | Windows 程序 | 运行 `Pdf2Word/Pdf2Word.exe` 或单文件 `Pdf2Word.exe` |
| `linux/` | Linux 程序 | 运行 `Pdf2Word/Pdf2Word` |

## 如何生成

在 **对应操作系统** 上执行：

```bash
python scripts/build_all.py
```

或在项目根目录：

```bash
./scripts/build_all.sh      # macOS / Linux
scripts\\build_all.bat      # Windows
```

## 一次性构建三端

将项目推送到 GitHub 后执行：

```bash
gh workflow run build-packages.yml
gh run watch
# 从 Actions 产物下载 macos/windows/linux 压缩包，解压到本目录对应子文件夹
```
""",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--github", action="store_true", help="触发 GitHub Actions")
    parser.add_argument("--no-spec", action="store_true", help="macOS 不用 .app，用目录版")
    parser.add_argument("--clean", action="store_true", help="保留（build.py 已 --clean）")
    args = parser.parse_args()

    write_release_readme()

    if args.github:
        return trigger_github()

    code = build_local(clean=True, use_spec_on_mac=not args.no_spec)
    if code == 0:
        print(f"\n全部完成。运行包目录: {RELEASE.resolve()}")
        for sub in sorted(RELEASE.iterdir()) if RELEASE.exists() else []:
            if sub.is_dir() and not sub.name.startswith("."):
                print(f"  [{sub.name}]")
                for item in sorted(sub.iterdir())[:5]:
                    print(f"    - {item.name}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
