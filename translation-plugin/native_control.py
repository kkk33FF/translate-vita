"""Local, expiring one-shot command mailbox shared by the API and LAN receiver."""
import json
import os
import secrets
import tempfile
import time
from pathlib import Path

PRIVATE=Path(os.environ.get('VITATRANSLATE_DATA',str(Path(__file__).resolve().parent.parent)))/'.private'
REQUEST_TTL=10
ONLINE_TTL=4

STAGES={0:'starting',1:'worker started',2:'net module load',3:'unresolved net imports',4:'socket creation',5:'net memory reserve',6:'net allocation',7:'net block base',8:'net init',9:'socket mode',10:'connect',11:'connect wait',12:'connect error',13:'control exchange',14:'ready',15:'thread creation',20:'display framebuffer',21:'frame geometry',22:'capture memory reserve',23:'capture allocation',24:'capture block base',25:'post-allocation reserve',26:'frame mapping',27:'frame bounds',28:'copy',29:'upload',30:'capture sent',40:'no clean display frame',41:'subtitle ready',42:'subtitle result failed',43:'UI hook installation failed',44:'UI hook installed'}

def read(name):
    try:return json.loads((PRIVATE/name).read_text())
    except (OSError,ValueError):return {}

def write(name,data):
    PRIVATE.mkdir(mode=0o700,exist_ok=True)
    fd,path=tempfile.mkstemp(dir=PRIVATE,prefix='.native-')
    try:
        with os.fdopen(fd,'w') as f:json.dump(data,f)
        os.replace(path,PRIVATE/name)
    finally:
        if os.path.exists(path):os.unlink(path)

def status():
    s=read('native-control-status.json')
    s['online']=bool(s) and 0<=time.time()-s.get('seen',0)<ONLINE_TTL
    s['stage_name']=STAGES.get(s.get('stage'),'unknown')
    return s

def request_capture():
    if not status()['online']:raise RuntimeError('原生插件尚未連線')
    prev=read('native-control-request.json')
    if prev.get('expires',0)>time.time():raise RuntimeError('已有擷取指令，請稍候')
    job=secrets.randbelow(0xffffffff)+1
    write('native-control-request.json',{'job':job,'expires':time.time()+REQUEST_TTL})
    return job

def poll(stage,rc,last_job):
    """Called by the authenticated receiver only; no command without explicit request."""
    prev=read('native-control-status.json')
    sent=prev.get('dispatched',0)
    req=read('native-control-request.json')
    job=req.get('job',0)
    command=0
    if (isinstance(job,int) and 0<job<=0xffffffff and req.get('expires',0)>time.time()
        and job!=sent and job!=last_job):
        sent=command=job
    write('native-control-status.json',{'seen':time.time(),'stage':stage,'rc':rc,'last_job':last_job,'dispatched':sent})
    return command
