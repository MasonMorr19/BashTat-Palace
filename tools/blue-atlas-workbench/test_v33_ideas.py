import coordinator as w, json, tempfile, sqlite3, sys, socket, subprocess, time, re, urllib.request, urllib.error
from pathlib import Path
checks={}
def check(k,v):checks[k]=bool(v);assert v,k
def blocked(fn):
 try:fn()
 except w.Reject:return True
 return False
def sample(**kw):
 a=dict(project='Diwa',title='Market experiment',mode='legacy',status='Idea',priority='Next',agent='',goal='Explore a fictional market',acceptance='Local preview opens',notes='PRIVATE RESEARCH NOTE')
 a.update(kw);return a
with tempfile.TemporaryDirectory() as td:
 db=Path(td)/'test.sqlite';c=w.conn(db)
 core=w.rows(c);audit=c.execute('select * from audit').fetchall()
 check('three workflow modes',len(w.state(c)['idea_modes'])==3)
 check('new desk empty',w.state(c)['ideas']==[])
 st=w.idea_save(c,sample());r=st['ideas'][0];k=r['id']
 check('standalone new idea stable ID',k=='BA-IDEA-0001' and r['mode']=='legacy' and r['rev']==1)
 check('standalone requires no prompt',blocked(lambda:w.idea_brief(c,k)))
 check('core untouched by idea creation',w.rows(c)==core and c.execute('select * from audit').fetchall()==audit)
 check('standalone can prototype',w.idea_save(c,sample(id=k,rev=1,status='Prototype ready'))['ideas'][0]['rev']==2)
 check('stale revision refused',blocked(lambda:w.idea_save(c,sample(id=k,rev=1))))
 check('cannot silently queue in legacy mode',blocked(lambda:w.idea_save(c,sample(id=k,rev=2,status='Review candidate'))))
 check('invalid specialist refused',blocked(lambda:w.idea_save(c,sample(id=k,rev=2,mode='individual',agent='unknown'))))
 r=w.idea_save(c,sample(id=k,rev=2,mode='individual',agent='qwen',status='Exploring'))['ideas'][0];h=w.idea_brief(c,k)
 check('individual role brief',h['mode']=='individual' and 'Qwen' in h['worker'] and r['agent']=='qwen')
 check('private notes excluded', 'PRIVATE RESEARCH NOTE' not in json.dumps(h) and h['private_notes_included'] is False)
 check('manual only, no prior approvals', 'no lane approvals transferred' in h['transport'])
 r=w.idea_save(c,sample(id=k,rev=3,mode='coordinated',status='Review candidate'))['ideas'][0];h=w.idea_brief(c,k)
 check('explicit full review candidate',r['status']=='Review candidate' and r['mode']=='coordinated' and 'new task scope' in h['worker'])
 check('queue does not alter pilot approvals',w.rows(c)==core and c.execute('select * from audit').fetchall()==audit)
 r=w.idea_save(c,sample(id=k,rev=4,mode='legacy',status='Exploring'))['ideas'][0]
 check('return to standalone reversible',r['mode']=='legacy' and r['rev']==5)
 check('all mode changes retained',len(w.idea_history(c,k))==5 and w.idea_history(c,k)[0]['snapshot']['mode']=='legacy')
 check('no-op no revision churn',w.idea_save(c,sample(id=k,rev=5,status='Exploring'))['ideas'][0]['rev']==5)
 check('credential detection before save',blocked(lambda:w.idea_save(c,sample(goal='sk-'+'x'*32))))
 check('pilot text export excludes local ideas', 'PRIVATE RESEARCH NOTE' not in json.dumps(w.export(c)) and k not in json.dumps(w.export(c)))
 c.close();c=w.conn(db);check('persist restart',w.state(c)['ideas'][0]['rev']==5);c.close()
 b=Path(td)/'backup.sqlite';w.backup(db,b);c=w.conn(b);check('full backup contains idea history',len(w.idea_history(c,k))==5);c.close()
 c=w.conn(Path(td)/'seed.sqlite');data=json.loads(Path('idea-seeds.json').read_text(encoding='utf-8'));check('seeded curated 14 ideas',w.seed_ideas(c,data)==14);check('legacy H1 not review-approved',any(r['id']=='BA-PILOT-001-H1' and r['mode']=='legacy' and r['status']=='Prototype ready' for r in w.idea_rows(c)));check('seed refuses overwrite',blocked(lambda:w.seed_ideas(c,data)));c.close()
 with socket.socket() as sk:sk.bind(('127.0.0.1',0));port=sk.getsockname()[1]
 p=subprocess.Popen([sys.executable,'coordinator.py','--db',str(Path(td)/'http.sqlite'),'--port',str(port),'serve'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  base=f'http://127.0.0.1:{port}'
  for _ in range(50):
   try: page=urllib.request.urlopen(base,timeout=1).read().decode();break
   except OSError:time.sleep(.1)
  token=re.search(r'const token="([^"]+)"',page).group(1)
  def post(path,data,auth=True):
   hdr={'Content-Type':'application/json'}
   if auth:hdr.update({'Origin':base,'X-Workbench-Token':token})
   req=urllib.request.Request(base+path,data=json.dumps(data).encode(),headers=hdr)
   try:
    with urllib.request.urlopen(req) as r:return r.status,json.loads(r.read())
   except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
  check('unauthenticated idea write rejected',post('/api/idea/save',sample(),False)[0]==403)
  code,state=post('/api/idea/save',sample(mode='individual',agent='sauna'));check('authenticated idea creation',code==200)
  k=state['ideas'][0]['id']
  check('HTTP brief role and exclusions',post('/api/idea/brief',{'id':k})[1]['worker'].startswith('Sauna') and not post('/api/idea/brief',{'id':k})[1]['private_notes_included'])
  check('HTTP history protected',post('/api/idea/history',{'id':k},False)[0]==403)
 finally:p.terminate();p.wait(5)
print(json.dumps({'passed':sum(checks.values()),'total':len(checks),'checks':checks},indent=2))
