"""Local-only setup. Never prints credentials. No production API request."""
import argparse
import getpass
import ipaddress
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '.private'
sys.path.insert(0, str(ROOT / 'translation-plugin'))
import groq_admin

def lan_ip(s):
    ip = ipaddress.IPv4Address(s)
    if not any(ip in ipaddress.IPv4Network(n) for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')):
        raise ValueError('請輸入私人區網 IPv4 位址（不是公開 IP）')
    return str(ip)

def private_json(name, value):
    groq_admin.atomic_json(PRIVATE / name, value)

def load(name):
    return json.loads((PRIVATE / name).read_text())

def token():
    return secrets.token_hex(32)

def setup(host=None, vita=None):
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    PRIVATE.chmod(0o700)
    (ROOT / 'captures').mkdir(mode=0o700, exist_ok=True)
    cfgpath = PRIVATE / 'native-remote.json'
    old = load('native-remote.json') if cfgpath.exists() else {}
    host = lan_ip(host or input('Mac Wi-Fi IPv4 位址：').strip())
    vita = lan_ip(vita or input('PS Vita Wi-Fi IPv4 位址：').strip())
    if host == vita:
        raise ValueError('Mac 與 PSV 必須有不同的 IP')
    private_json('native-remote.json', {'token': old.get('token') or token(),
         'bind_host': host, 'vita_ip': vita, 'endpoint': host, 'endpoint_port': 18767})
    if not (PRIVATE/'manager-admin.json').exists():
        private_json('manager-admin.json', {'token': token()})
    cert = PRIVATE/'psv-tls-cert.pem'; key = PRIVATE/'psv-tls-key.pem'
    if cert.exists() != key.exists():
        raise ValueError('憑證檔案不完整；請先還原缺少的檔案，勿單獨重建')
    if not cert.exists():
        subprocess.run(['openssl','req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:prime256v1',
                        '-nodes','-days','3650','-subj','/CN=VitaTranslate-local',
                        '-keyout',str(key),'-out',str(cert)],check=True,capture_output=True)
        key.chmod(0o600); cert.chmod(0o600)
    if not (PRIVATE/'translation.json').exists():
        value=getpass.getpass('Groq API Key（輸入不顯示）：').strip()
        if not groq_admin.KEY_RE.fullmatch(value):
            raise ValueError('API Key 格式不符，未寫入')
        private_json('translation.json',{'provider':'groq','base_url':'https://api.groq.com/openai/v1',
          'model':'qwen/qwen3.8-27b','api_key':value,'api_keys':[value],'timeout_seconds':45})
    print('設定已儲存。IP 或憑證變更後，請重新編譯兩個 PSV 檔案。')

def headers():
    cfg=load('native-remote.json')
    host=cfg['endpoint']
    # Public quick start is a fixed private IPv4 endpoint.
    host=lan_ip(host)
    port=int(cfg['endpoint_port'])
    if not 1<=port<=65535:raise ValueError('invalid port')
    address='{'+','.join(host.split('.'))+'}'
    for value in (cfg['token'],load('manager-admin.json')['token']):
        if len(value)!=64 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('invalid local token')
    pub=subprocess.check_output(['openssl','x509','-in',str(PRIVATE/'psv-tls-cert.pem'),'-pubkey','-noout'])
    der=subprocess.check_output(['openssl','pkey','-pubin','-outform','DER'],input=pub)
    prefix=bytes.fromhex('3059301306072a8648ce3d020106082a8648ce3d030107034200')
    if not der.startswith(prefix) or len(der)!=len(prefix)+65:raise ValueError('certificate must use P-256')
    point=','.join(map(str,der[len(prefix):]))
    native=ROOT/'translation-plugin/native-capture/build'
    manager=ROOT/'translation-plugin/manager/build'
    for p in (native,manager):p.mkdir(mode=0o700,exist_ok=True)
    entries={
        native/'private_config.h':f'#define VTC_HOST "{host}"\n#define VTC_HOST_BYTES {address}\n#define VTC_PORT {port}\n#define VTC_TOKEN "{cfg["token"]}"\n',
        native/'remote_config.h':f'#define REMOTE_HOST "{host}"\n#define REMOTE_IPV4_BYTES {address}\n#define REMOTE_PORT {port}\nstatic const unsigned char remote_point[]={{{point}}};\n',
        manager/'admin_config.h':f'#define ADMIN_HOST "{host}"\n#define ADMIN_IPV4_BYTES {address}\n#define ADMIN_PORT {port}\n#define ADMIN_TOKEN "{load("manager-admin.json")["token"]}"\nstatic const unsigned char admin_point[]={{{point}}};\n'
    }
    for p,s in entries.items():
        p.write_text(s);p.chmod(0o600)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['setup','headers','add-key','list-keys'])
    parser.add_argument('--host');parser.add_argument('--vita')
    args=parser.parse_args()
    if args.action=='setup':setup(args.host,args.vita)
    elif args.action=='headers':headers()
    elif args.action=='add-key':
        groq_admin.pool_change(b'A',getpass.getpass('New Groq API Key: ').strip())
        print('已新增')
    else:
        for i,k in enumerate(groq_admin.key_list(load('translation.json')),1):print(f'Key {i} · 尾碼 {k[-4:]}')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:
        print('設定失敗：'+type(exc).__name__,file=sys.stderr)
        sys.exit(1)
