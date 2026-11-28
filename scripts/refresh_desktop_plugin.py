"""Refresh generic desktop plugin assets after a PSV_DESKTOP=1 native build."""
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from plugin_pairing import SLOT,personalize

build=ROOT/'translation-plugin/native-capture/build'
assets=ROOT/'desktop-assets'
velf=(build/'capture.velf').read_bytes()
plugin=(build/'psv_translate_capture.suprx').read_bytes()
packed=zlib.compress(velf,9)
# Build-time independent comparison to the official SDK for two dummy pairings.
with tempfile.TemporaryDirectory() as d:
    for host,port in ((b'vita-test.example.ts.net',10000),(b'192.168.50.1',18767)):
        pairing=struct.pack('!4s256sH64s65s',b'VTN1',host,port,b'a'*64,b'\x04'+b'\0'*64)
        expected=personalize(plugin,packed,pairing)
        v=Path(d)/'check.velf';f=Path(d)/'check.suprx'
        v.write_bytes(velf.replace(SLOT,pairing))
        subprocess.run(['vita-make-fself',str(v),str(f)],check=True)
        if expected!=f.read_bytes():raise ValueError('Desktop output differs from VitaSDK')
(assets/'psv_translate_capture_v08.suprx').write_bytes(plugin)
(assets/'capture-pairing-template.zlib').write_bytes(packed)
print('Generic assets refreshed; official SDK byte comparison passed.')
