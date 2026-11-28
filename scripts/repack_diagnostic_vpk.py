"""Replace only VitaTranslate's plugin in an existing personalized VPK.

Keep the original VPK and both connection records unchanged. Run locally;
the input and output contain private pairing credentials.
"""
import argparse
from copy import copy
import os
from pathlib import Path
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from plugin_pairing import personalize

PLUGIN = 'payload/psv_translate_capture_v08.suprx'
NETWORK = 'payload/vitatranslate-network.bin'
ADMIN = 'payload/vitatranslate-admin.bin'


def repack(source, output):
    source, output = Path(source), Path(output)
    if output.exists():
        raise FileExistsError('Refusing to overwrite an existing VPK.')
    assets = ROOT / 'desktop-assets'
    fd, tmp = tempfile.mkstemp(prefix='.diagnostic-', dir=output.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(source) as original:
            names = original.namelist()
            if len(names) != len(set(names)) or not {PLUGIN, NETWORK, ADMIN, 'sce_sys/param.sfo', 'eboot.bin'}.issubset(names):
                raise ValueError('Expected an existing personalized VitaTranslate VPK.')
            network, admin = original.read(NETWORK), original.read(ADMIN)
            if any(len(p) != 391 or p[:4] != b'VTN1' or p[326] != 4 for p in (network, admin)):
                raise ValueError('Invalid pairing records.')
            if original.testzip() is not None or original.read(PLUGIN)[:4] != b'SCE\0':
                raise ValueError('Invalid source VPK.')
            replacement = personalize((assets / 'psv_translate_capture_v08.suprx').read_bytes(),
                                      (assets / 'capture-pairing-template.zlib').read_bytes(), network)
            with zipfile.ZipFile(tmp, 'w') as target:
                for info in original.infolist():
                    target.writestr(copy(info), replacement if info.filename == PLUGIN else original.read(info))
            with zipfile.ZipFile(tmp) as verified:
                if verified.testzip() is not None or verified.namelist() != names or verified.read(PLUGIN) != replacement:
                    raise ValueError('Diagnostic VPK verification failed.')
                if any(verified.read(n) != original.read(n) for n in names if n != PLUGIN):
                    raise ValueError('Unexpected change outside the plugin.')
        os.link(tmp, output)  # atomic publication; never overwrites the original
    finally:
        os.unlink(tmp)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    repack(args.original, args.output)
    print('Diagnostic VPK verified; original pairing and other files preserved.')
