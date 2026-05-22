@echo off
cd /d "%~dp0\.."
if not exist ".venv\Scripts\python.exe" python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install -q -r requirements.txt -r requirements-build.txt
python scripts\build_all.py %*
