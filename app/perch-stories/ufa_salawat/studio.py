"""Play and edit this level on your own computer. Only this computer can reach it.
Run: python studio.py     then open http://127.0.0.1:8702/"""
import json,os,re,secrets,shutil,sys,tempfile,threading,time,webbrowser
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
HERE=os.path.dirname(os.path.abspath(__file__));PORT=int(os.environ.get('STUDIO_PORT','8702'));TOKEN=secrets.token_urlsafe(18);LOCK=threading.Lock()
MUSIC=('letter-home','four-birds','palace','none')
NARRATORS=('andrew','ava','christopher') # matches make.VOICES; validate without importing its filesystem-writing code
# Only the editor/builder's mutable outputs; never snapshot the repository, source words or music.
MUTABLE=('level.json','level.json.part','takes.json','story.js','story.js.part','audio','voices/en','versions')
READERS=threading.Condition();ACTIVE_READERS=0;RECOVERY_REQUIRED=None
def begin_read():
    """Admit concurrent ordinary reads; once a writer owns LOCK, no new reads begin."""
    global ACTIVE_READERS
    with READERS:
        if LOCK.locked() or RECOVERY_REQUIRED:return False
        ACTIVE_READERS+=1
        return True
def end_read():
    global ACTIVE_READERS
    with READERS:
        ACTIVE_READERS-=1
        READERS.notify_all()
def wait_for_readers():
    with READERS:READERS.wait_for(lambda:ACTIVE_READERS==0)
def busy_message():
    if RECOVERY_REQUIRED:return 'Recovery required; do not continue editing. Previous outputs are retained at '+RECOVERY_REQUIRED
    return 'Still rebuilding the story. Try again shortly.'
def builder(rooms):
    os.chdir(HERE);sys.path.insert(0,HERE);import make;return make.build(rooms)
BUILD=builder
path=lambda *p:os.path.join(HERE,*p)
def read():
    with open(_target('level.json'),encoding='utf-8') as f:return json.load(f)
def write(L):
    part=_target('level.json.part');target=_target('level.json')
    with open(part,'w',encoding='utf-8') as f:json.dump(L,f,ensure_ascii=False,indent=1)
    os.replace(part,target)
def versions():
    p=_target('versions')
    if not os.path.isdir(p):return []
    return sorted(f for f in os.listdir(p) if re.fullmatch(r'level-\d+\.json',f))
class Bad(Exception):pass
def clean(s):
    s=' '.join(s.split()) if isinstance(s,str) else ''
    if not 3<=len(s)<=300:raise Bad('Each line needs 3 to 300 characters.')
    return s
def change(body):
    """Returns (new level, rooms to build again). Only the narrator's words, the narrator and the music can change."""
    L=read();todo=[]
    if 'narrator' in body:
        if body['narrator'] not in NARRATORS:raise Bad('I do not know that narrator.')
        L['narrator']=body['narrator']
    if 'music' in body:
        if body['music'] not in MUSIC:raise Bad('I do not know that music.')
        L['music']=body['music']
    if 'room' in body:
        r=next((r for r in L['rooms'] if r['id']==body['room']),None)
        if not r:raise Bad('I do not know that room.')
        for i,t in (body.get('lines') or {}).items():
            if not str(i).isdigit() or int(i)>=len(r['lines']) or 'say' not in r['lines'][int(i)]:raise Bad('Only the narrator lines can change here.')
            r['lines'][int(i)]['say']=clean(t)
        if 'ask' in body:r['ask']=clean(body['ask'])
        todo=[r['id']]
    return L,todo
def _inside(root,p):
    try:return os.path.commonpath((root,p))==root
    except ValueError:return False # different Windows drives
def _linked(p):
    return os.path.islink(p) or getattr(os.path,'isjunction',lambda _:False)(p)
def _target(rel):
    root=os.path.realpath(HERE);p=path(*rel.split('/'))
    expected=os.path.join(root,*rel.split('/'))
    if (rel not in MUTABLE or not _inside(root,os.path.realpath(p)) or
        os.path.normcase(os.path.realpath(p))!=os.path.normcase(expected) or _linked(p)):
        raise RuntimeError('Unexpected redirected editor output; editing stopped.')
    return p
def _copy_output(src,dst):
    os.makedirs(os.path.dirname(dst),exist_ok=True)
    if os.path.isdir(src):shutil.copytree(src,dst,symlinks=True)
    else:shutil.copy2(src,dst,follow_symlinks=False)
def _snapshot():
    """Make a byte-preserving recovery copy outside the served/Git directory, before any writes."""
    backup=tempfile.mkdtemp(prefix='rider-studio-rollback-')
    try:
        if _inside(os.path.realpath(HERE),os.path.realpath(backup)):
            raise RuntimeError('Recovery folder must be outside the story directory.')
        for rel in MUTABLE:
            p=_target(rel)
            if not os.path.lexists(p):continue
            if os.path.isdir(p):
                for parent,dirs,files in os.walk(p,followlinks=False):
                    if any(_linked(os.path.join(parent,n)) for n in dirs+files):
                        raise RuntimeError('Linked editor output cannot be safely backed up; editing stopped.')
            _copy_output(p,os.path.join(backup,*rel.split('/')))
    except BaseException:
        shutil.rmtree(backup,ignore_errors=True)
        raise
    return backup
def _restore(backup):
    """Restore exactly the known outputs, removing products that did not exist before the transaction."""
    targets=[(rel,_target(rel)) for rel in MUTABLE] # validate every target before removing anything
    for rel,p in targets:
        p=_target(rel) # confirm again immediately before touching a local path
        old=os.path.join(backup,*rel.split('/'))
        if os.path.lexists(p):
            if os.path.isdir(p) and not _linked(p):shutil.rmtree(p)
            else:os.unlink(p)
        if os.path.lexists(old):_copy_output(old,p)
def apply(L,todo,keep=True,consume=None):
    """Keep the previous revision and all derived outputs if any part of the build fails."""
    global RECOVERY_REQUIRED
    if RECOVERY_REQUIRED:raise RuntimeError(busy_message())
    if consume is not None and not re.fullmatch(r'level-\d+\.json',consume):raise Bad('Invalid version.')
    old=read();backup=_snapshot()
    try:
        if keep:
            stamp=path('versions',f'level-{time.time_ns()}.json')
            os.makedirs(path('versions'),exist_ok=True)
            with open(stamp,'w',encoding='utf-8') as f:json.dump(old,f,ensure_ascii=False,indent=1)
        write(L)
        out=BUILD(todo or ['-'])
        if consume is not None:os.remove(os.path.join(_target('versions'),consume))
    except BaseException:
        try:_restore(backup)
        except BaseException as e:
            RECOVERY_REQUIRED=backup # do not serve or edit a potentially inconsistent revision
            raise RuntimeError(busy_message()) from e
        shutil.rmtree(backup,ignore_errors=True)
        raise
    shutil.rmtree(backup,ignore_errors=True)
    return out
def undo():
    V=versions()
    if not V:raise Bad('There is nothing to undo.')
    with open(os.path.join(_target('versions'),V[-1]),encoding='utf-8') as f:L=json.load(f)
    now=read();A={r['id']:r for r in now['rooms']}
    return apply(L,[r['id'] for r in L['rooms'] if r!=A.get(r['id'])],keep=False,consume=V[-1])
class H(SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=HERE,**k)
    def log_message(s,*a):pass
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def local(s):return s.headers.get('Host','') in (f'127.0.0.1:{PORT}',f'localhost:{PORT}')
    def reply(s,code,d):
        b=json.dumps(d,ensure_ascii=False).encode();s.send_response(code);s.send_header('Content-Type','application/json; charset=utf-8');s.send_header('Content-Length',str(len(b)))
        if code==503:s.send_header('Retry-After','1')
        s.end_headers()
        if s.command!='HEAD':s.wfile.write(b)
    def do_GET(s):
        if not s.local():return s.reply(403,{'error':'This studio only answers this computer.'})
        if not begin_read():return s.reply(503,{'error':busy_message()})
        try:
            if s.path.split('?')[0]=='/api/level':
                L=read();return s.reply(200,dict(token=TOKEN,undo=len(versions()),narrator=L['narrator'],music=L['music'],rooms=[dict(id=r['id'],name=r['name'],lines=r['lines'],ask=r['ask']) for r in L['rooms']]))
            super().do_GET()
        except RuntimeError as e:return s.reply(500,{'error':str(e)})
        finally:end_read()
    def do_HEAD(s):
        if not s.local():return s.reply(403,{'error':'This studio only answers this computer.'})
        if not begin_read():return s.reply(503,{'error':busy_message()})
        try:super().do_HEAD()
        finally:end_read()
    def do_POST(s):
        # A page on another website cannot know the token, and cannot send this header without asking first.
        if not s.local() or not secrets.compare_digest(s.headers.get('X-Studio',''),TOKEN):return s.reply(403,{'error':'Not allowed.'})
        try:
            n=int(s.headers.get('Content-Length','0'))
            if not 0<n<20000:raise Bad('That is too much text.')
            body=json.loads(s.rfile.read(n))
            if not isinstance(body,dict):raise Bad('I could not read that.')
        except (ValueError,Bad) as e:return s.reply(400,{'error':str(e) if isinstance(e,Bad) else 'I could not read that.'})
        if RECOVERY_REQUIRED:return s.reply(503,{'error':busy_message()})
        if not LOCK.acquire(blocking=False):return s.reply(409,{'error':'Still working on your last change.'})
        try:
            if RECOVERY_REQUIRED:return s.reply(503,{'error':busy_message()})
            wait_for_readers()
            if s.path=='/api/save':out=apply(*change(body))
            elif s.path=='/api/undo':out=undo()
            else:return s.reply(404,{'error':'Not found.'})
            s.reply(200,dict(ok=True,**out))
        except Bad as e:s.reply(400,{'error':str(e)})
        except BaseException as e:s.reply(500,{'error':(str(e) if isinstance(e,RuntimeError) else 'Something went wrong. Your old version is safe.')})
        finally:LOCK.release()
if __name__=='__main__':
    srv=ThreadingHTTPServer(('127.0.0.1',PORT),H);print(f'Open http://127.0.0.1:{PORT}/   (close this window to stop)')
    if '--no-browser' not in sys.argv:webbrowser.open(f'http://127.0.0.1:{PORT}/')
    srv.serve_forever()
