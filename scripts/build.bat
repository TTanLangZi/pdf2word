@echo off
REM Windows 打包入口
setlocal enabledelayedexpansion

cd /d "%~dp0\.."

if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
)

call .venv\Scripts\activate.bat
python -m pip install -q -r requirements.txt -r requirements-build.txt

REM 默认目录模式；传 --onefile 则打单文件 exe
python scripts\build.py --clean %*

endlocal
