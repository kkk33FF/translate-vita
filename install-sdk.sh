#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
umask 077
export VITASDK="${VITASDK:-$ROOT/toolchain/vitasdk}"
export PATH="$VITASDK/bin:$PATH"
command -v brew >/dev/null || { echo "請先安裝 Homebrew"; exit 1; }
brew install cmake wget make
mkdir -p toolchain
if [[ ! -x "$VITASDK/bin/arm-vita-eabi-gcc" ]]; then
  if [[ -e "$VITASDK" ]]; then echo "VitaSDK 目錄已存在但不完整，請檢查，不會自動刪除"; exit 1; fi
  if [[ ! -d toolchain/vdpm ]]; then git clone https://github.com/vitasdk/vdpm.git toolchain/vdpm; fi
  (cd toolchain/vdpm && bash bootstrap-vitasdk.sh)
fi
if [[ ! -f "$VITASDK/arm-vita-eabi/include/taihen.h" || ! -f "$VITASDK/arm-vita-eabi/lib/libtaihen_stub.a" ]]; then
  "$VITASDK/bin/vdpm" install taihen
fi
test -f "$VITASDK/arm-vita-eabi/include/taihen.h"
test -f "$VITASDK/arm-vita-eabi/lib/libtaihen_stub.a"
echo "VitaSDK 準備完成。"
