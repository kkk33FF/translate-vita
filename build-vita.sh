#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$PWD"
umask 077
export VITASDK="${VITASDK:-$ROOT/toolchain/vitasdk}"
export PATH="$VITASDK/bin:$PATH"
export TAIHEN_DIR="${TAIHEN_DIR:-$VITASDK/arm-vita-eabi}"
export BEARSSL_DIR="${BEARSSL_DIR:-$ROOT/toolchain/bearssl-0.6}"
test -x "$VITASDK/bin/arm-vita-eabi-gcc" || { echo "缺少 VitaSDK，請參閱使用教學第 3 步。"; exit 1; }
test -f "$TAIHEN_DIR/include/taihen.h" && test -f "$TAIHEN_DIR/lib/libtaihen_stub.a" || { echo "缺少 taiHEN headers/stubs，請依教學安裝 taihen package。"; exit 1; }
if [[ ! -f "$BEARSSL_DIR/build/libbearssl.a" ]]; then
  mkdir -p toolchain
  if [[ ! -d "$BEARSSL_DIR" ]]; then
    curl -fL https://bearssl.org/bearssl-0.6.tar.gz -o toolchain/bearssl-0.6.tar.gz
    tar -xzf toolchain/bearssl-0.6.tar.gz -C toolchain
  fi
  make -C "$BEARSSL_DIR" build/libbearssl.a CC=arm-vita-eabi-gcc AR=arm-vita-eabi-ar CFLAGS='-Os -ffunction-sections -fdata-sections -fno-builtin -DBR_USE_UNIX_TIME=0 -DBR_USE_WIN32_TIME=0'
fi
translation-plugin/.venv/bin/python scripts/prepare.py headers
bash translation-plugin/native-capture/build.sh
bash translation-plugin/manager/build.sh
mkdir -p dist
cp translation-plugin/native-capture/build/psv_translate_capture.suprx dist/psv_translate_capture_v08.suprx
cp translation-plugin/manager/build/VitaTranslate.vpk dist/VitaTranslate.vpk
echo "編譯完成。請將 dist 內的兩個檔案複製到 PSV 的 ux0:data/。"
echo "這兩個檔案含有你的專屬連線憑證，請勿公開分享。"
