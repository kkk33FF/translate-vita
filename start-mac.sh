#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
umask 077
PY=translation-plugin/.venv/bin/python
test -x "$PY" && test -f .private/translation.json || { echo '請先執行 bash setup-mac.sh'; exit 1; }
# Refuse to start over another instance or unrelated service.
if lsof -nP -iTCP:18765 -iTCP:18767 -sTCP:LISTEN >/dev/null 2>&1; then
  echo '18765 或 18767 已被占用。請先停止先前的 Vita Translate 服務。'
  exit 1
fi
mkdir -p captures
"$PY" translation-plugin/server.py &
SERVER=$!
GATEWAY=
cleanup(){ kill "$SERVER" 2>/dev/null || true; if [[ -n "$GATEWAY" ]]; then kill "$GATEWAY" 2>/dev/null || true; fi; }
trap cleanup EXIT
trap 'exit 0' INT TERM
for i in {1..20}; do
 if curl -fsS http://127.0.0.1:18765/api/status >/dev/null 2>&1; then break; fi
 kill -0 "$SERVER" 2>/dev/null || { echo '翻譯服務啟動失敗'; exit 1; }
 sleep 1
done
curl -fsS http://127.0.0.1:18765/api/status >/dev/null
"$PY" translation-plugin/native-capture/remote_gateway.py &
GATEWAY=$!
echo '服務已啟動，請保持這個終端機視窗開啟。按 Ctrl+C 停止。'
echo '本機 API：http://127.0.0.1:18765/api/status（不提供網頁工作台）'
wait "$GATEWAY"
