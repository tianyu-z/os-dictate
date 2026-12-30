@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto install
python -m venv .venv || goto fail
:install
if exist .venv\desktop-v2 goto engine
"%PY%" -m pip install -r requirements.txt || goto fail
echo ready>.venv\desktop-v2
:engine
if not "%DICTATE_ENGINE%"=="qwen" goto run
if exist .venv\qwen-v2 goto run
"%PY%" -m pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130 || goto fail
"%PY%" -m pip install transformers==5.27.1 huggingface-hub==2.8.0 || goto fail
echo ready>.venv\qwen-v2
:run
"%PY%" prepare.py || goto fail
"%PY%" dictate.py %* || goto fail
exit /b 0
:fail
pause
exit /b 1
