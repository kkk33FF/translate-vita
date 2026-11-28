#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ROOT="$(cd ../.. && pwd)"
SDK="${VITASDK:-$ROOT/toolchain/vitasdk}"
export PATH="$SDK/bin:$PATH"
mkdir -p build
chmod 700 build
BEAR="${BEARSSL_DIR:-$ROOT/toolchain/bearssl-0.6}"
DESKTOP_ARGS=(-DVT_PRIVATE_BUILD=1)
if [[ "${PSV_DESKTOP:-0}" == 1 ]]; then
  DESKTOP_ARGS=(-DPSV_DESKTOP=1)
elif [[ -n "${VITA_ADMIN_CONFIG:-}" ]]; then
  install -m 600 "$VITA_ADMIN_CONFIG" build/admin_config.h
else
  python3 "$ROOT/scripts/prepare.py" headers
fi
"${BUILD_PYTHON:-../.venv/bin/python}" generate_assets.py

arm-vita-eabi-gcc -std=gnu11 -Os -Wall -Wextra -Werror "${DESKTOP_ARGS[@]}" -Ibuild -I"$BEAR/inc" -L"${TAIHEN_DIR:-$SDK/arm-vita-eabi}/lib" -Wl,-q,-z,nocopyreloc \
  -o build/manager.elf manager.c admin_client.c "$BEAR/build/libbearssl.a" -lSceDisplay_stub -lSceCtrl_stub -lSceTouch_stub \
  -lSceIofilemgr_stub -lSceSysmem_stub -lSceLibKernel_stub -lSceKernelThreadMgr_stub \
  -lScePgf_stub -lSceSysmodule_stub -lSceProcessmgr_stub -lSceNet_stub -lSceAppUtil_stub -ltaihen_stub
vita-elf-create build/manager.elf build/manager.velf
vita-make-fself -c build/manager.velf build/eboot.bin
vita-mksfoex -s TITLE_ID=VTTR00001 'Vita Translate' build/param.sfo
vita-pack-vpk -s build/param.sfo -b build/eboot.bin -a build/icon0.png=sce_sys/icon0.png build/VitaTranslate.vpk
ls -lh build/VitaTranslate.vpk
