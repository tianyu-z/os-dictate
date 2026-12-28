@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto install
python -m venv .venv || goto fail
:install
if exist .venv\ready-v1 goto run
"%PY%" -m pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130 || goto fail
"%PY%" -m pip install -r requirements.txt || goto fail
"%PY%" -c "import torch; assert torch.cuda.is_bf16_supported() and torch.cuda.is_available(), 'Check NVIDIA driver and GPU'" || goto fail
echo ready>.venv\ready-v1
:run
"%PY%" prepare.py || goto fail
"%PY%" dictate.py || goto fail
exit /b 0
:fail
pause
exit /b 1
