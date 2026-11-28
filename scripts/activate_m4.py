"""Opt-in migration of existing M4 LaunchAgents to a staged Git snapshot.

Without --apply this only validates paths/configuration and imports the code.
Existing credentials, bridge and Python venv
stay in the existing data directory; the previous plists are backed up.
"""
import argparse
import os
import plistlib
import socket
import ssl
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

LABELS = {'local.psv.translation': 'server.py',
          'local.psv.tls-gateway': 'native-capture/remote_gateway.py'}


def updated_config(old, label, data, release):
    if old.get('Label') != label or Path(old['WorkingDirectory']).resolve() != data:
        raise ValueError(f'Unexpected existing LaunchAgent: {label}')
    args = old['ProgramArguments']
    if len(args) != 2:
        raise ValueError(f'Unexpected arguments: {label}')
    existing = Path(args[1]).resolve()
    if not existing.is_relative_to(data) or not existing.as_posix().endswith('/translation-plugin/'+LABELS[label]):
        raise ValueError(f'Unexpected existing script: {label}')
    cfg = dict(old)
    cfg['ProgramArguments'] = [args[0], str(release/'translation-plugin'/LABELS[label])]
    cfg['EnvironmentVariables'] = dict(old.get('EnvironmentVariables', {}))
    cfg['EnvironmentVariables'].update(VITATRANSLATE_DATA=str(data),
        VITATRANSLATE_RESOURCES=str(release/'translation-plugin'),
        VITATRANSLATE_LOOPBACK_ONLY='1', VITATRANSLATE_PRIVATE_WORKBENCH='1')
    return cfg


def launchctl(*args, check=True):
    return subprocess.run(['/bin/launchctl', *args], check=check, capture_output=True)


def stop_agent(domain, label):
    target=f'{domain}/{label}'
    if launchctl('print',target,check=False).returncode:
        return
    launchctl('bootout',target)
    for _ in range(30):
        if launchctl('print',target,check=False).returncode:
            return
        time.sleep(0.5)
    raise RuntimeError(f'LaunchAgent did not unload: {label}')


def start_agent(domain, label, path):
    # launchd can return EIO briefly after bootout, even after print stops
    # finding the service. Recheck before retrying to avoid duplicate jobs.
    target=f'{domain}/{label}'
    for _ in range(15):
        if not launchctl('print',target,check=False).returncode:
            return
        result=launchctl('bootstrap',domain,str(path),check=False)
        if not result.returncode:
            return
        time.sleep(1)
    raise RuntimeError(f'Could not bootstrap {label}: {result.stderr.decode(errors="replace").strip()}')


def replace(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(value)
    try:
        tmp.chmod(0o600)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def healthy(data, configs):
    api = int(configs['local.psv.translation']['EnvironmentVariables'].get('PSV_TRANSLATION_PORT','18765'))
    gateway = int(configs['local.psv.tls-gateway']['EnvironmentVariables'].get('VITATRANSLATE_GATEWAY_PORT','18767'))
    expected = ssl.PEM_cert_to_DER_cert((data/'.private/psv-tls-cert.pem').read_text())
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE  # Verify the exact existing local certificate below.
    context.minimum_version = context.maximum_version = ssl.TLSVersion.TLSv1_2
    for _ in range(20):
        try:
            with urllib.request.urlopen(f'http://127.0.0.1:{api}/api/status', timeout=2) as response:
                if response.status != 200: raise RuntimeError('API not ready')
            with socket.create_connection(('127.0.0.1',gateway),timeout=2) as raw, context.wrap_socket(raw,server_hostname='localhost') as conn:
                if conn.getpeercert(binary_form=True) != expected: raise RuntimeError('TLS certificate mismatch')
            return
        except (OSError,RuntimeError):
            time.sleep(1)
    raise RuntimeError('API or TLS gateway did not become healthy')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true',help='Switch both existing agents, with rollback on failure')
    args=parser.parse_args()
    data=(Path.home()/'PSV-Dev-Service').resolve()
    release=Path(__file__).resolve().parents[1]
    if release.parent != data/'releases': raise RuntimeError('Run only from a staged M4 release')
    for name in ('translation.json','native-remote.json','manager-admin.json','psv-tls-cert.pem','psv-tls-key.pem'):
        if not (data/'.private'/name).is_file(): raise RuntimeError(f'Missing existing private file: {name}')
    agents=Path.home()/'Library/LaunchAgents'
    domain=f'gui/{os.getuid()}'
    paths={label:agents/(label+'.plist') for label in LABELS}
    original={label:path.read_bytes() for label,path in paths.items()}
    configs={label:updated_config(plistlib.loads(original[label]),label,data,release) for label in LABELS}
    for label,cfg in configs.items():
        if not Path(cfg['ProgramArguments'][0]).is_file(): raise RuntimeError(f'Missing Python for {label}')
        env={**os.environ,**cfg['EnvironmentVariables'],'PYTHONDONTWRITEBYTECODE':'1'}
        path=Path(cfg['ProgramArguments'][1])
        subprocess.run([cfg['ProgramArguments'][0],'-c',f'import {path.stem}'],cwd=path.parent,env=env,check=True)
        launchctl('print',f'{domain}/{label}')
    if not args.apply:
        print('Preflight passed; no services changed. Use --apply only when ready to switch.')
        return
    backup=Path(tempfile.mkdtemp(prefix='launchagents-',dir=data))
    backup.chmod(0o700)
    for label,value in original.items(): replace(backup/(label+'.plist'),value)
    try:
        for label in reversed(list(LABELS)): stop_agent(domain,label)
        for label,path in paths.items(): replace(path,plistlib.dumps(configs[label]))
        for label,path in paths.items(): start_agent(domain,label,path)
        healthy(data,configs)
    except BaseException:
        print(f'Switch failed; restoring original plists from {backup}',flush=True)
        for label in reversed(list(LABELS)): stop_agent(domain,label)
        for label,path in paths.items(): replace(path,original[label])
        for label,path in paths.items(): start_agent(domain,label,path)
        healthy(data,{label:plistlib.loads(value) for label,value in original.items()})
        print('Original agents restored and healthy.',flush=True)
        raise
    print(f'Switched to {release.name}; previous LaunchAgents saved in {backup}')


if __name__=='__main__': main()
