#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export PYTORCH_ENABLE_MPS_FALLBACK=1
if [ ! -x .venv/bin/python ]; then
    "${PYTHON:-python3}" -m venv .venv
fi
py=.venv/bin/python
"$py" -c 'import tkinter'
if [ ! -f .venv/desktop-v2 ]; then
    if [[ $(uname) == Darwin ]]; then
        "$py" -m pip install pyobjc-framework-Quartz pyobjc-framework-Cocoa
    fi
    "$py" -m pip install -r requirements.txt
    touch .venv/desktop-v2
fi
if [[ ${DICTATE_ENGINE:-tiny} == qwen && ! -f .venv/qwen-v2 ]]; then
    if [[ $(uname) == Linux ]]; then
        index=cpu
        if command -v nvidia-smi >/dev/null; then index=cu130; fi
        "$py" -m pip install torch==2.14.1 --index-url "https://download.pytorch.org/whl/${TORCH_INDEX:-$index}"
    else
        "$py" -m pip install torch==2.14.1
    fi
    "$py" -m pip install transformers==5.27.1 huggingface-hub==2.8.0
    touch .venv/qwen-v2
fi
"$py" prepare.py
exec "$py" dictate.py "$@"
