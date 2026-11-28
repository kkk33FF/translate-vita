"""Build a standalone desktop application on the target OS."""
from pathlib import Path
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
args=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir',
      '--windowed','--name','VitaTranslate','--paths','translation-plugin',
      '--paths','translation-plugin/native-capture',
      '--collect-submodules','uvicorn','--exclude-module','numpy',
      '--add-data','desktop-assets:desktop-assets',
      '--add-data','third-party-notices:third-party-notices',
      'desktop.py']
if sys.platform=='darwin':
    args[args.index('--windowed'):args.index('--windowed')]=['--osx-bundle-identifier','io.github.losyoply.vitatranslate']
subprocess.run(args,cwd=root,check=True)
