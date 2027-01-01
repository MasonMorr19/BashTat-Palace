"""Play and edit this level on your own computer. Only this computer can reach it.
Run: python studio.py     then open http://127.0.0.1:8702/"""
import json,os,re,secrets,shutil,sys,threading,time,webbrowser
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
HERE=os.path.dirname(os.path.abspath(__file__));PORT=int(os.environ.get('STUDIO_PORT','8702'));TOKEN=secrets.token_urlsafe(18);LOCK=threading.Lock()
MUSIC=('letter-home','four-birds','palace','none')
def builder(rooms):
    os.chdir(HERE);sys.path.insert(0,HERE);import make;return make.build(rooms)
BUILD=builder
path=lambda *p:os.path.join(HERE,*p)
def read():return json.load(open(path('level.json'),encoding='utf-8'))
def write(L):
    with open(path('level.json.part'),'w',encoding='utf-8') as f:json.dump(L,f,ensure_ascii=False,indent=1)
    os.replace(path('level.json.part'),path('level.json'))
def versions():os.makedirs(path('versions'),exist_ok=True);return sorted(f for f in os.listdir(path('versions')) if re.fullmatch(r'level-\d+\.json',f))
class Bad(Exception):pass
def clean(s):
    s=' '.join(s.split()) if isinstance(s,str) else ''
    if not 3<=len(s)<=300:raise Bad('Each line needs 3 to 300 characters.')
    return s
def change(body):
    """Returns (new level, rooms to build again). Only the narrator's words, the narrator and the music can change."""
    L=read();todo=[]
    if 'narrator' in body:
        sys.path.insert(0,HERE);import make
        if body['narrator'] not in make.VOICES:raise Bad('I do not know that narrator.')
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
def apply(L,todo,keep=True):
    """Keep the old version, build, and put the old version back if anything fails."""
    old=read();stamp=path('versions',f'level-{time.time_ns()}.json')
    if keep:
        os.makedirs(path('versions'),exist_ok=True)
        with open(stamp,'w',encoding='utf-8') as f:json.dump(old,f,ensure_ascii=False,indent=1)
    write(L)
    try:return BUILD(todo or ['-'])
    except BaseException:
        write(old)
        if keep:os.remove(stamp)
        raise
def undo():
    V=versions()
    if not V:raise Bad('There is nothing to undo.')
    L=json.load(open(path('versions',V[-1]),encoding='utf-8'));now=read();A={r['id']:r for r in now['rooms']}
    out=apply(L,[r['id'] for r in L['rooms'] if r!=A.get(r['id'])],keep=False);os.remove(path('versions',V[-1]));return out
class H(SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=HERE,**k)
    def log_message(s,*a):pass
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def local(s):return s.headers.get('Host','') in (f'127.0.0.1:{PORT}',f'localhost:{PORT}')
    def reply(s,code,d):
        b=json.dumps(d,ensure_ascii=False).encode();s.send_response(code);s.send_header('Content-Type','application/json; charset=utf-8');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
    def do_GET(s):
        if not s.local():return s.reply(403,{'error':'This studio only answers this computer.'})
        if s.path.split('?')[0]=='/api/level':
            L=read();return s.reply(200,dict(token=TOKEN,undo=len(versions()),narrator=L['narrator'],music=L['music'],rooms=[dict(id=r['id'],name=r['name'],lines=r['lines'],ask=r['ask']) for r in L['rooms']]))
        super().do_GET()
    def do_POST(s):
        # A page on another website cannot know the token, and cannot send this header without asking first.
        if not s.local() or not secrets.compare_digest(s.headers.get('X-Studio',''),TOKEN):return s.reply(403,{'error':'Not allowed.'})
        try:
            n=int(s.headers.get('Content-Length','0'))
            if not 0<n<20000:raise Bad('That is too much text.')
            body=json.loads(s.rfile.read(n))
            if not isinstance(body,dict):raise Bad('I could not read that.')
        except (ValueError,Bad) as e:return s.reply(400,{'error':str(e) if isinstance(e,Bad) else 'I could not read that.'})
        if not LOCK.acquire(blocking=False):return s.reply(409,{'error':'Still working on your last change.'})
        try:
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
