"""Validated, per-game layout settings on the existing authenticated LAN receiver."""
import hmac
import json
import os
import re
import struct
import tempfile
from pathlib import Path

PRIVATE=Path(os.environ.get('VITATRANSLATE_DATA',str(Path(__file__).resolve().parents[2])))/'.private'
DEFAULT=(880,16,0,0,0,0)
LAYOUT=struct.Struct('!6I')
PREF_DEFAULT=(48,380,864,144,26,100,0)
PREF_STRUCT=struct.Struct('!13I')

def valid(v):
    if len(v)!=6 or not all(type(n) is int and n>=0 for n in v):return False
    bx,by,x,y,w,h=v
    return bx<=896 and by<=432 and ((x,y,w,h)==(0,0,0,0) or (w>=16 and h>=16 and x+w<=960 and y+h<=544))

def path_for(title):
    if not re.fullmatch(r'[A-Z0-9]{9}',title):raise ValueError('invalid title')
    return PRIVATE/f'layout-{title}.json'

def load(title):
    p=path_for(title)
    try:
        v=json.loads(p.read_text())
        return tuple(v) if valid(v) else DEFAULT
    except (OSError,ValueError,TypeError):return DEFAULT

def save(title,v):
    p=path_for(title)
    if not valid(v):raise ValueError('invalid layout')
    PRIVATE.mkdir(mode=0o700,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.layout-',dir=PRIVATE)
    try:
        with os.fdopen(fd,'w') as f:json.dump(list(v),f)
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def exchange(s,token,read_exact):
    auth,title,op,*v=struct.unpack('!64s12sc6I',read_exact(s,101))
    if not hmac.compare_digest(auth,token.encode()):raise ValueError('authentication failed')
    title=title.rstrip(b'\x00').decode('ascii')
    if op==b'G':v=load(title)
    elif op==b'S':save(title,v)
    else:raise ValueError('invalid layout op')
    s.sendall(b'K'+LAYOUT.pack(*v))

def valid_prefs(p):
    if len(p)!=7 or not all(type(n) is int and n>=0 for n in p):return False
    x,y,w,h,font,opacity,light=p
    return 256<=w<=896 and w%8==0 and 96<=h<=256 and x+w<=960 and y+h<=544 and 16<=font<=36 and 40<=opacity<=100 and light in (0,1)

def exchange_v2(s,token,read_exact):
    auth,title,op,*v=struct.unpack('!64s12sc13I',read_exact(s,129))
    if not hmac.compare_digest(auth,token.encode()):raise ValueError('authentication failed')
    title=title.rstrip(b'\x00').decode('ascii')
    p=path_for(title).with_name(f'layout-v2-{title}.json')
    if op==b'G':
        try:
            stored=json.loads(p.read_text())
            if not valid(stored[:6]) or not valid_prefs(stored[6:]):raise ValueError('invalid settings')
            v=stored
        except (OSError,ValueError,TypeError):v=(*load(title),*PREF_DEFAULT)
    elif op==b'S':
        if not valid(v[:6]) or not valid_prefs(v[6:]):raise ValueError('invalid settings')
        PRIVATE.mkdir(mode=0o700,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix='.layout-v2-',dir=PRIVATE)
        try:
            with os.fdopen(fd,'w') as f:json.dump(v,f)
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    else:raise ValueError('invalid layout op')
    s.sendall(b'K'+PREF_STRUCT.pack(*v))

def valid_v3(v):
    return len(v)==15 and valid(v[:6]) and valid_prefs(v[6:13]) and all(type(n) is int for n in v[13:]) and v[13] in (0,1) and v[14] in (0,1,2,3)

def exchange_v3(s,token,read_exact):
    auth,title,op,*v=struct.unpack('!64s12sc15I',read_exact(s,137))
    if not hmac.compare_digest(auth,token.encode()):raise ValueError('authentication failed')
    title=title.rstrip(b'\x00').decode('ascii')
    p=path_for(title).with_name(f'layout-v3-{title}.json')
    if op==b'G':
        try:
            v=json.loads(p.read_text())
            if not valid_v3(v):raise ValueError('invalid settings')
        except (OSError,ValueError,TypeError):
            try:
                old=json.loads(p.with_name(f'layout-v2-{title}.json').read_text())
                if not valid(old[:6]) or not valid_prefs(old[6:]):raise ValueError('invalid v2')
            except (OSError,ValueError,TypeError):old=(*load(title),*PREF_DEFAULT)
            v=(*old,1,1)
    elif op==b'S':
        if not valid_v3(v):raise ValueError('invalid settings')
        v[11]=100  # Legacy opacity slot; this release uses only solid backgrounds.
        PRIVATE.mkdir(mode=0o700,exist_ok=True)
        fd,tmp=tempfile.mkstemp(prefix='.layout-v3-',dir=PRIVATE)
        try:
            with os.fdopen(fd,'w') as f:
                json.dump(v,f);f.flush();os.fsync(f.fileno())
            os.replace(tmp,p)
        finally:
            if os.path.exists(tmp):os.unlink(tmp)
    else:raise ValueError('invalid layout op')
    v=list(v)
    v[11]=100  # Old saved settings must not re-enable translucency.
    s.sendall(b'K'+struct.pack('!15I',*v))
