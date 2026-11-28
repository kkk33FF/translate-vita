#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
PY="$PWD/translation-plugin/.venv/bin/python"
if [[ ! -x "$PY" ]]; then PY="$PWD/.desktop-venv/bin/python"; fi
(cd translation-plugin/native-capture && "$PY" -m unittest test_receiver test_panel test_control test_prefs test_layout_store test_remote_gateway)
(cd translation-plugin && "$PY" -m unittest test_image_translation test_groq_routing)
(cd scripts && "$PY" -m unittest test_activate_m4)
echo 'Python 測試完成（不呼叫付費 API、不連接 PSV）。'
