#!/usr/bin/env python3
"""
跨平台打包脚本（PyInstaller），产物复制到 运行包/<平台>/ 。

用法:
  python scripts/build.py                    # 当前平台 → 运行包/
  python scripts/build.py --onefile
  python scripts/build.py --spec             # macOS 生成 .app
  python scripts/build.py --clean
  python scripts/build.py --platform macos   # 指定平台子目录名

一键打当前机所能支持的全部包:
  python scripts/build_all.py
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("PYINSTALLER_CONFIG_DIR", str(ROOT / ".cache" / "pyinstaller"))

DIST = ROOT / "dist"
BUILD = ROOT / "build"
SPEC = ROOT / "pdf2word.spec"
MAIN = ROOT / "main.py"
RELEASE = ROOT / "运行包"

APP_NAME = "Pdf2Word"


def _log(msg: str) -> None:
    """避免 Windows CI 控制台 cp1252 无法输出中文。"""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode("ascii", errors="replace").decode("ascii"))


HIDDEN_IMPORTS = [
    "pdf2docx",
    "pdf2docx.converter",
    "fitz",
    "docx",
    "lxml",
    "lxml.etree",
    "PIL",
    "PIL.Image",
]


def detect_platform() -> str:
    if sys.platform == "darwin":
        return "macos"
    if sys.platform in ("win32", "cygwin"):
        return "windows"
    if sys.platform.startswith("linux"):
        return "linux"
    return sys.platform


def platform_dir(name: str | None = None) -> Path:
    return RELEASE / (name or detect_platform())


def ensure_pyinstaller() -> None:
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        _log("Installing pyinstaller...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(ROOT / "requirements-build.txt")],
            cwd=ROOT,
        )


def clean_build_dirs() -> None:
    for path in (BUILD, DIST):
        if path.exists():
            shutil.rmtree(path)
            _log(f"Removed: {path}")
    auto_spec = ROOT / "main.spec"
    if auto_spec.exists():
        auto_spec.unlink()


def base_pyinstaller_args(*, onefile: bool) -> list[str]:
    args = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--name",
        APP_NAME,
        "--windowed",
        "--noconfirm",
        str(MAIN),
    ]
    if onefile:
        args.insert(-1, "--onefile")
    else:
        args.insert(-1, "--onedir")
    for mod in HIDDEN_IMPORTS:
        args.extend(["--hidden-import", mod])
    args.extend(["--collect-all", "pdf2docx"])
    return args


def run_pyinstaller_cli(onefile: bool, do_clean: bool) -> int:
    if do_clean:
        clean_build_dirs()
    cmd = base_pyinstaller_args(onefile=onefile)
    _log(f"Platform: {detect_platform()} ({platform.platform()})")
    _log("Run: " + " ".join(cmd))
    return subprocess.call(cmd, cwd=ROOT)


def run_pyinstaller_spec(do_clean: bool) -> int:
    if do_clean:
        clean_build_dirs()
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", str(SPEC)]
    _log(f"Platform: {detect_platform()} ({platform.platform()})")
    _log("Run: " + " ".join(cmd))
    return subprocess.call(cmd, cwd=ROOT)


def collect_artifacts_from_dist(onefile: bool) -> list[Path]:
    """从 dist/ 收集本次构建产物路径。"""
    plat = detect_platform()
    found: list[Path] = []

    if plat == "macos":
        app = DIST / f"{APP_NAME}.app"
        if app.exists():
            found.append(app)
        elif (DIST / APP_NAME / APP_NAME).exists():
            found.append(DIST / APP_NAME)
    elif plat == "windows":
        if onefile:
            exe = DIST / f"{APP_NAME}.exe"
            if exe.exists():
                found.append(exe)
        folder = DIST / APP_NAME
        if folder.exists():
            found.append(folder)
    else:
        if onefile:
            exe = DIST / APP_NAME
            if exe.is_file():
                found.append(exe)
        folder = DIST / APP_NAME
        if folder.exists():
            found.append(folder)

    return found


def copy_to_release(artifacts: list[Path], target: Path) -> None:
    """复制到 运行包/<平台>/，先清空该平台目录。"""
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True, exist_ok=True)

    for src in artifacts:
        dest = target / src.name
        if src.is_dir():
            shutil.copytree(src, dest, symlinks=True)
        else:
            shutil.copy2(src, dest)
        _log(f"  -> {dest.relative_to(ROOT)}")


def install_to_release(*, onefile: bool, plat_name: str | None) -> bool:
    artifacts = collect_artifacts_from_dist(onefile)
    if not artifacts:
        _log("No artifacts in dist/. Check PyInstaller output.")
        return False

    dest = platform_dir(plat_name)
    _log(f"\nCopy to: {dest.relative_to(ROOT)}/")
    copy_to_release(artifacts, dest)
    return True


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="批量 PDF 转 Word — 打包到 运行包/")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--onefile", action="store_true", help="单文件可执行")
    mode.add_argument("--spec", action="store_true", help="macOS 使用 spec 生成 .app")
    parser.add_argument("--clean", action="store_true", help="打包前清理 build/ dist/")
    parser.add_argument(
        "--platform",
        choices=("macos", "windows", "linux"),
        default=None,
        help="运行包子目录名（默认按当前系统自动识别）",
    )
    parser.add_argument(
        "--no-copy",
        action="store_true",
        help="仅构建到 dist/，不复制到 运行包/",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    ensure_pyinstaller()

    plat = args.platform or detect_platform()
    if plat != detect_platform():
        _log(
            f"Warning: host={detect_platform()}, requested --platform {plat}. "
            "Cross-compile is not supported."
        )
        return 1

    use_spec = args.spec or (plat == "macos" and not args.onefile)
    if use_spec and plat == "macos":
        code = run_pyinstaller_spec(args.clean)
        onefile = False
    else:
        code = run_pyinstaller_cli(onefile=args.onefile, do_clean=args.clean)
        onefile = args.onefile

    if code != 0:
        _log(f"Build failed, exit code: {code}")
        return code

    if args.no_copy:
        _log(f"Build done (dist only): {DIST.resolve()}")
        return 0

    if not install_to_release(onefile=onefile, plat_name=plat):
        return 1

    _log(f"\nDone: {platform_dir(plat).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
