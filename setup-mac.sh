#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
umask 077
if [[ "$(uname -s)" != Darwin ]]; then echo "目前僅支援 macOS 主機"; exit 1; fi
command -v brew >/dev/null || { echo "請先依 https://brew.sh 安裝 Homebrew"; exit 1; }
brew install python@3.11 cmake make
PY="$(brew --prefix python@3.11)/bin/python3.11"
"$PY" -m venv translation-plugin/.venv
translation-plugin/.venv/bin/python -m pip install -r translation-plugin/requirements.txt
mkdir -p toolchain
translation-plugin/.venv/bin/python scripts/prepare.py setup
echo "電腦端設定完成。請執行 bash build-vita.sh。"
