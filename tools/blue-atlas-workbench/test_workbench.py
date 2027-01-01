import coordinator as w, json, tempfile, subprocess, sys, time, socket, urllib.request, urllib.error, re
from pathlib import Path
checks={}
def check(k,v): checks[k]=bool(v); assert v,k
def blocked(f):
 try:f()
 except w.Reject:return True
 return False
with tempfile.TemporaryDirectory() as td:
 db=Path(td)/'test.sqlite'
 c=w.conn(db)
 s=w.state(c)
 check('six lanes and Qwen ready',len(s['lanes'])==6 and s['lanes'][0]['ready'])
 check('Claude blocked',blocked(lambda:w.handoff(c,'claude')))
 check('Sauna public research lane',w.handoff(c,'sauna')['transport'].startswith('manual existing Sauna WhatsApp'))
 check('Sauna chatbot preview',w.bot(c,'Sauna (WhatsApp)','/handoff')['lane']=='sauna')
 check('signed report URL blocked',blocked(lambda:w.update(c,'sauna','save',0,'https://example.invalid/result?token='+'x'*36,'')))
 check('Qwen handoff zero budget',w.handoff(c,'qwen')['spend_limit_usd']==0)
 check('bot queue points to Qwen', 'Qwen' in w.bot(c,'Memory Palace Bot','/next')['text'])
 check('unapproved audio bot blocked',blocked(lambda:w.bot(c,'Claude Bot','/handoff')))
 check('credential detection',blocked(lambda:w.update(c,'qwen','save',0,'sk-'+'x'*32,'')))
 w.update(c,'qwen','save',0,'Public example: Magandang umaga po.','Review sources pending')
 check('draft not forwarded',blocked(lambda:w.handoff(c,'claude')))
 check('cannot skip review',blocked(lambda:w.update(c,'qwen','approve',1)))
 check('stale edit denied',blocked(lambda:w.update(c,'qwen','save',0,'replacement','')))
 w.update(c,'qwen','review',1)
 w.update(c,'qwen','approve',2)
 check('approved text forwarded', 'Magandang umaga po' in w.handoff(c,'claude')['prompt'])
 w.update(c,'sauna','save',0,'Public transport research sample.','Source review note')
 check('unapproved Sauna research not forwarded','Public transport research sample' not in w.handoff(c,'claude')['prompt'])
 w.update(c,'sauna','review',1);w.update(c,'sauna','approve',2)
 check('approved Sauna research forwarded','Public transport research sample' in w.handoff(c,'claude',['sauna'])['prompt'])
 c.close();c=w.conn(db);check('restart persistence',w.rows(c)['qwen']['status']=='Approved')
 rev=w.rows(c)['claude']['rev'];w.update(c,'claude','save',rev,'Example dialogue.','Reviewed source');rev=w.rows(c)['claude']['rev'];w.update(c,'claude','review',rev);w.update(c,'claude','approve',rev+1)
 check('Codex now ready',w.ready('codex',w.rows(c)))
 rev=w.rows(c)['qwen']['rev'];w.update(c,'qwen','save',rev,'Edited draft','Recheck')
 check('edited upstream invalidates downstream',w.rows(c)['claude']['status']=='Draft' and not w.ready('codex',w.rows(c)))
 check('import will not overwrite active board',blocked(lambda:w.import_v2(c,w.export(c))))
 patch=w.export(c);c.close()
 c=w.conn(Path(td)/'import.sqlite');w.import_v2(c,patch)
 check('import only as drafts',w.rows(c)['qwen']['status']=='Draft' and w.rows(c)['claude']['status']=='Draft');c.close()
 old=dict(patch);old['lanes']=dict(patch['lanes']);old['lanes'].pop('sauna');c=w.conn(Path(td)/'old.sqlite');w.import_v2(c,old);check('old board imports with new empty lane',w.rows(c)['sauna']['status']=='Waiting');c.close()
 with socket.socket() as sk:sk.bind(('127.0.0.1',0));port=sk.getsockname()[1]
 proc=subprocess.Popen([sys.executable,'coordinator.py','--db',str(Path(td)/'http.sqlite'),'--port',str(port),'serve'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  base=f'http://127.0.0.1:{port}'
  for _ in range(50):
   try: page=urllib.request.urlopen(base,timeout=1).read().decode();break
   except OSError:time.sleep(.1)
  else:raise RuntimeError('server unavailable')
  check('HTTP page rendered','Unified Agent Workbench' in page)
  check('page text survives on every system',page.replace('\r\n','\n')==(w.ROOT/'index.html').read_bytes().decode('utf-8').replace('\r\n','\n').replace('__CSRF_TOKEN__',re.search(r'const token="([^"]+)"',page).group(1)))
  token=re.search(r'const token="([^"]+)"',page).group(1)
  def post(path,data,auth=True):
   hdr={'Content-Type':'application/json'}
   if auth:hdr.update({'Origin':base,'X-Workbench-Token':token})
   req=urllib.request.Request(base+path,data=json.dumps(data).encode(),headers=hdr)
   try:
    with urllib.request.urlopen(req) as resp:return resp.status,json.loads(resp.read())
   except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
  check('HTTP state endpoint',json.loads(urllib.request.urlopen(base+'/api/state').read())['task']==w.TASK)
  check('unauthorized POST blocked',post('/api/handoff',{'lane':'qwen'},False)[0]==403)
  check('authorized HTTP handoff',post('/api/handoff',{'lane':'qwen'})[1]['lane']=='qwen')
  check('local chatbot endpoint',post('/api/bot',{'bot':'Memory Palace Bot','command':'/next'})[1]['mode']=='local command preview only')
 finally:proc.terminate();proc.wait(5)
print(json.dumps({'checks':checks,'passed':sum(checks.values()),'total':len(checks),'provider_calls':0,'telegram_sends':0},indent=2))
