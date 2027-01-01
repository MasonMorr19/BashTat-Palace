import coordinator as w, base64, hashlib, json, sqlite3, tempfile, subprocess, sys, time, socket, urllib.request, urllib.error, re
from pathlib import Path
checks={}
def check(k,v): checks[k]=bool(v);assert v,k
def blocked(f):
 try:f()
 except w.Reject:return True
 return False
def enc(b):return base64.b64encode(b).decode()
def pdf_fixture():
 stream=b'BT /F1 16 Tf 50 700 Td (BLUE ATLAS public sample) Tj ET'
 objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream']
 out=b'%PDF-1.4\n';off=[0]
 for i,o in enumerate(objs,1):
  off.append(len(out));out+=str(i).encode()+b' 0 obj\n'+o+b'\nendobj\n'
 xref=len(out);out+=b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{x:010d} 00000 n \n'.encode() for x in off[1:])+b'trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref).encode()+b'\n%%EOF\n'
 return out
with tempfile.TemporaryDirectory() as td:
 db=Path(td)/'test.sqlite';c=w.conn(db)
 initial=w.rows(c)
 raw=b'<script>alert("not executable")</script>\nPrivate-only SAMPLE'
 s=w.attach_evidence(c,'sauna','review.md',enc(raw))
 e=next(l for l in s['lanes'] if l['id']=='sauna')['evidence'][0];eid=e['id']
 check('attach preserves lane revision and status',initial==w.rows(c))
 check('checksum exact',e['sha256']==hashlib.sha256(raw).hexdigest())
 check('private preview remains text',w.read_evidence(c,'sauna',eid)['preview']==raw.decode())
 check('download bytes exact',base64.b64decode(w.read_evidence(c,'sauna',eid,True)['base64'])==raw)
 check('cross lane read denied',blocked(lambda:w.read_evidence(c,'qwen',eid)))
 check('duplicate rejected',blocked(lambda:w.attach_evidence(c,'sauna','other.md',enc(raw))))
 check('traversal rejected',blocked(lambda:w.attach_evidence(c,'sauna','../escape.md',enc(raw))))
 check('Windows traversal rejected',blocked(lambda:w.attach_evidence(c,'sauna','..\\escape.md',enc(raw))))
 check('HTML rejected',blocked(lambda:w.attach_evidence(c,'sauna','bad.html',enc(raw))))
 check('bad PDF magic rejected',blocked(lambda:w.attach_evidence(c,'sauna','bad.pdf',enc(raw))))
 check('invalid base64 rejected',blocked(lambda:w.attach_evidence(c,'sauna','bad.txt','not base64')))
 check('binary text rejected',blocked(lambda:w.attach_evidence(c,'sauna','bad.txt',enc(b'\x00'))))
 check('invalid JSON rejected',blocked(lambda:w.attach_evidence(c,'sauna','bad.json',enc(b'{broken'))))
 for name,data in [('review.txt',b'example'),('data.csv',b'line,status\nL01,pending'),('data.json',b'{"draft":true}'),('sample.pdf',pdf_fixture())]:
  s=w.attach_evidence(c,'sauna',name,enc(data))
  e=next(l for l in s['lanes'] if l['id']=='sauna')['evidence'][-1]
  check('valid '+name,e['size']==len(data) and base64.b64decode(w.read_evidence(c,'sauna',e['id'],True)['base64'])==data)
  if name.endswith('.pdf'):check('local PDF extraction','BLUE ATLAS public sample' in w.read_evidence(c,'sauna',e['id'])['preview'])
 check('text-only board export excludes evidence','Private-only SAMPLE' not in json.dumps(w.export(c)) and 'review.md' not in json.dumps(w.export(c)))
 check('import refuses evidence-bearing board',blocked(lambda:w.import_v2(c,w.export(c))))
 for k in ('qwen','claude','codex','peace'):
  rev=w.rows(c)[k]['rev'];w.update(c,k,'save',rev,'Public result https://example.org/source','Public review')
  w.update(c,k,'review',rev+1);w.update(c,k,'approve',rev+2)
 core={k:w.rows(c)[k] for k in ('qwen','claude','codex','peace')}
 for k in ('sauna','kimi'):
  rev=w.rows(c)[k]['rev'];w.update(c,k,'save',rev,'Public '+k+' optional research','Pending fluent review')
  w.update(c,k,'review',rev+1);w.update(c,k,'approve',rev+2)
 check('optional reviews preserve core approvals',core=={k:w.rows(c)[k] for k in core})
 check('six approved but release locked',w.state(c)['approved_count']==6 and not w.state(c)['release_allowed'] and not w.state(c)['recording_allowed'])
 h=w.handoff(c,'codex')
 check('optional references excluded by default','Public sauna optional research' not in h['prompt'] and 'Public kimi optional research' not in h['prompt'])
 h=w.handoff(c,'codex',['sauna','kimi'])
 check('explicit optional research included','Public sauna optional research' in h['prompt'] and 'Public kimi optional research' in h['prompt'])
 check('notes and exact revisions carried','Pending fluent review' in h['prompt'] and len(h['upstream_provenance'])==4)
 q=h['upstream_provenance'][0];r=w.rows(c)['qwen'];digest=hashlib.sha256(json.dumps({'result':r['result'],'note':r['note']},ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 check('canonical hash matches',q['sha256']==digest and q['revision']==r['rev'])
 check('link candidates and audit history',q['public_source_link_candidates']==['https://example.org/source'] and len(q['recorded_actions'])==3)
 check('private original and filename excluded','Private-only SAMPLE' not in json.dumps(h) and 'review.md' not in json.dumps(h))
 check('Sauna final handoff can select core references',len(w.handoff(c,'sauna',['qwen','claude','codex','peace','kimi'])['upstream_provenance'])==5)
 check('comparison is read-only','+Proposed wording' in w.compare(c,'qwen',r['rev'],'Proposed wording','Recheck')['diff'] and w.rows(c)['qwen']==r)
 check('revision history exact approved text',w.revision(c,'qwen',r['rev'])['result']==r['result'] and w.revision(c,'qwen',r['rev'])['status']=='Approved')
 check('revision history captures initial, save, review, approve',len(w.revisions(c,'qwen'))==4)
 check('stale comparison blocked',blocked(lambda:w.compare(c,'qwen',0,'new','note')))
 check('required re-edit invalidation remains',w.update(c,'qwen','save',r['rev'],'Revision 2','Recheck')['approved_count']==2)
 check('required revision history remains after edit',w.revision(c,'qwen',r['rev'])['status']=='Approved' and w.revisions(c,'qwen')[0]['status']=='Draft')
 check('invalidated downstream recorded',w.revisions(c,'claude')[0]['reason']=='upstream changed')
 c.close()
 backup=Path(td)/'backup.sqlite';w.backup(db,backup)
 c=w.conn(backup);check('full private backup retains evidence',base64.b64decode(w.read_evidence(c,'sauna',eid,True)['base64'])==raw);c.close()
 check('backup refuses overwrite',blocked(lambda:w.backup(db,backup)))
 with socket.socket() as sk:sk.bind(('127.0.0.1',0));port=sk.getsockname()[1]
 proc=subprocess.Popen([sys.executable,'coordinator.py','--db',str(Path(td)/'http.sqlite'),'--port',str(port),'serve'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  base=f'http://127.0.0.1:{port}'
  for _ in range(50):
   try: page=urllib.request.urlopen(base,timeout=1).read().decode();break
   except OSError:time.sleep(.1)
  else:raise RuntimeError('server unavailable')
  token=re.search(r'const token="([^"]+)"',page).group(1)
  def post(path,data,auth=True):
   hdr={'Content-Type':'application/json'}
   if auth:hdr.update({'Origin':base,'X-Workbench-Token':token})
   req=urllib.request.Request(base+path,data=json.dumps(data).encode(),headers=hdr)
   try:
    with urllib.request.urlopen(req) as resp:return resp.status,json.loads(resp.read())
   except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
  data={'lane':'sauna','filename':'example.pdf','base64':enc(pdf_fixture())}
  check('unauthorized upload rejected',post('/api/evidence/attach',data,False)[0]==403)
  code,state=post('/api/evidence/attach',data);check('authorized PDF upload via HTTP',code==200)
  eid=next(l for l in state['lanes'] if l['id']=='sauna')['evidence'][0]['id']
  check('HTTP private preview', 'BLUE ATLAS public sample' in post('/api/evidence/preview',{'lane':'sauna','id':eid})[1]['preview'])
  check('HTTP original download byte match',base64.b64decode(post('/api/evidence/original',{'lane':'sauna','id':eid})[1]['base64'])==pdf_fixture())
  check('HTTP original unauthorized denied',post('/api/evidence/original',{'lane':'sauna','id':eid},False)[0]==403)
 finally:proc.terminate();proc.wait(5)
print(json.dumps({'passed':sum(checks.values()),'total':len(checks),'checks':checks},indent=2))
