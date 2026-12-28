#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export PYTORCH_ENABLE_MPS_FALLBACK=1
if [ ! -x .venv/bin/python ]; then
    "${PYTHON:-python3}" -m venv .venv
fi
py=.venv/bin/python
"$py" -c 'import tkinter'
if [ ! -f .venv/unix-v1 ]; then
    if [[ $(uname) == Linux ]]; then
        index=cpu
        if command -v nvidia-smi >/dev/null; then index=cu130; fi
        "$py" -m pip install torch==2.14.1 --index-url "https://download.pytorch.org/whl/${TORCH_INDEX:-$index}"
    else
        "$py" -m pip install torch==2.14.1 pyobjc-framework-Quartz pyobjc-framework-Cocoa
    fi
    "$py" -m pip install -r requirements.txt
    touch .venv/unix-v1
fi
"$py" prepare.py
exec "$py" dictate.py "$@"
