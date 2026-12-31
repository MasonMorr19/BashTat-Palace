import json,os,re,socket,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
checks={}
def check(k,v):checks[k]=bool(v);assert v,k
def port():
 with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
def eventually(fn,seconds=15):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:
   r=fn()
   if r:return r
  except (OSError,RuntimeError):pass
  time.sleep(.15)
 raise RuntimeError('Timed out waiting for browser condition')
with tempfile.TemporaryDirectory() as td:
 root=Path(td);http,mp=port(),port();profile=root/'profile';profile.mkdir()
 (profile/'user.js').write_text('user_pref("marionette.port", '+str(mp)+');\nuser_pref("app.update.enabled", false);\nuser_pref("browser.startup.page", 0);\n')
 server=subprocess.Popen([sys.executable,'coordinator.py','--db',str(root/'test.sqlite'),'--port',str(http),'serve'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 firefox=subprocess.Popen(['firefox','--headless','--no-remote','--profile',str(profile),'--marionette','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  base='http://127.0.0.1:'+str(http)
  eventually(lambda:urllib.request.urlopen(base+'/api/state',timeout=1).status==200)
  sock=eventually(lambda:socket.create_connection(('127.0.0.1',mp),timeout=2),30);sock.settimeout(20)
  f=sock.makefile('rb')
  def recv():
   n=b''
   while True:
    b=f.read(1)
    if not b:raise RuntimeError('Connection closed')
    if b==b':':break
    n+=b
   return json.loads(f.read(int(n)))
  recv();counter=0
  def cmd(name,args=None):
   global counter
   counter+=1;payload=json.dumps([0,counter,name,args or {}]).encode();sock.sendall(str(len(payload)).encode()+b':'+payload)
   r=recv()
   if r[2]: raise RuntimeError(str(r[2]))
   return r[3]
  cmd('WebDriver:NewSession',{'capabilities':{'alwaysMatch':{'acceptInsecureCerts':False},'firstMatch':[{}]}})
  cmd('WebDriver:Navigate',{'url':base})
  def js(code,args=None):return cmd('WebDriver:ExecuteScript',{'script':code,'args':args or [],'newSandbox':False,'sandbox':'default','scriptTimeout':10000})['value']
  eventually(lambda:js('return document.querySelectorAll("#lanes article").length===6'))
  check('actual Firefox six lane cards',js('return document.querySelectorAll("#lanes article").length===6'))
  check('staging title',js('return document.title.includes("v3.3 STAGING")'))
  check('physical gates visible',js('return document.body.innerText.includes("Recording, spending and release locked")'))
  check('progress generated from state',js('return document.querySelector("#gate").textContent.includes("0 / 6")'))
  check('six evidence selectors',js('return Array.from(document.querySelectorAll("#lanes input[type=file]")).every(x=>x.accept.includes(".pdf")) && document.querySelectorAll("#lanes input[type=file]").length===6'))
  check('Experiment Desk offers three modes',js('return document.querySelectorAll("#ideaMode option").length===3 && document.querySelector("#experimentDesk").innerText.includes("Not every idea needs all six agents")'))
  js('document.querySelector("#ideaProject").value="Diwa";document.querySelector("#ideaTitle").value="Test legacy";document.querySelector("#ideaGoal").value="Explore a fictional study scene";document.querySelector("#ideaNotes").value="PRIVATE TEST NOTE";document.querySelector("#saveIdea").click()')
  eventually(lambda:js('return document.querySelector("#ideaList").innerText.includes("Test legacy")'))
  check('browser standalone idea saved',js('return document.querySelector("#ideaCounts").textContent.includes("1 standalone") && document.querySelector("#ideaPreview").disabled'))
  js('const m=document.querySelector("#ideaMode");m.value="individual";m.dispatchEvent(new Event("change"));document.querySelector("#ideaAgent").value="kimi";document.querySelector("#saveIdea").click()')
  eventually(lambda:js('return document.querySelector("#ideaHeading").textContent.includes("revision 2")'))
  check('browser choose individual specialist',js('return !document.querySelector("#ideaAgentWrap").hidden && document.querySelector("#ideaAgent").value==="kimi"'))
  js('document.querySelector("#ideaPreview").click()')
  eventually(lambda:js('return document.querySelector("#ideaOutput").textContent.includes("Kimi")'))
  check('manual brief omits private note',js('return !document.querySelector("#ideaOutput").textContent.includes("PRIVATE TEST NOTE")'))
  js('const m=document.querySelector("#ideaMode");m.value="coordinated";m.dispatchEvent(new Event("change"));document.querySelector("#ideaStatus").value="Review candidate";document.querySelector("#saveIdea").click()')
  eventually(lambda:js('return document.querySelector("#ideaCounts").textContent.includes("1 queued review candidates")'))
  check('coordinated queue independent of pilot',js('return document.querySelector("#gate").textContent.includes("0 / 6") && document.querySelector("#ideaHeading").textContent.includes("revision 3")'))
  js('document.querySelector("#ideaHistory").click()')
  eventually(lambda:js('return document.querySelector("#ideaOutput").textContent.includes("Revision 1")'))
  check('idea history across modes',js('return document.querySelector("#ideaOutput").textContent.includes("Revision 1") && document.querySelector("#ideaOutput").textContent.includes("Revision 3")'))
  js('const m=document.querySelector("#ideaFilter");m.value="legacy";m.dispatchEvent(new Event("change"))')
  check('mode filter hides unrelated candidate',js('return document.querySelector("#ideaList").innerText.includes("No matching ideas")'))
  # Navigate and trigger real file control, using synthetic evidence in test DB.
  path=root/'private-review.txt';path.write_text('<script>window.BAD=true</script>\nPlain text preview only.')
  js('document.querySelectorAll("#lanes article")[4].querySelectorAll("details")[1].open=true')
  el=cmd('WebDriver:FindElement',{'using':'css selector','value':'#lanes article:nth-child(5) input[type=file]'})
  try: cmd('WebDriver:ElementSendKeys',{'id':next(iter(el['value'].values())),'text':str(path)})
  except RuntimeError as e:
   if 'unexpected alert open' not in str(e).lower():raise
  cmd('WebDriver:AcceptAlert')
  eventually(lambda:js('return document.querySelectorAll("#lanes article")[4].textContent.includes("private-review.txt")'))
  check('browser real upload displayed',js('return document.querySelectorAll("#lanes article")[4].textContent.includes("private-review.txt")'))
  js('const x=document.querySelectorAll("#lanes article")[4];x.querySelectorAll("details")[1].open=true;Array.from(x.querySelectorAll("button")).find(b=>b.textContent==="Preview text").click()')
  eventually(lambda:js('return document.querySelectorAll("#lanes article")[4].innerText.includes("Plain text preview only.")'))
  check('browser preview text literal, no script',js('return document.querySelectorAll("#lanes article")[4].innerText.includes("<script>window.BAD=true</script>") && !window.BAD'))
  check('upload does not change review status',js('return document.querySelectorAll("#lanes article")[4].querySelector(".status").textContent.startsWith("Waiting")'))
  check('no production enable control',js('return !Array.from(document.querySelectorAll("button")).some(x=>/publish|generate audio|release world/i.test(x.textContent))'))
  js('const a=document.querySelector("#lanes article");a.querySelectorAll("details")[2].open=true;a.querySelector("textarea").value="Proposed caption";Array.from(a.querySelectorAll("button")).find(b=>b.textContent==="Compare proposed edits").click()')
  eventually(lambda:js('return document.querySelector("#lanes article").innerText.includes("+Proposed caption")'))
  check('browser diff shows proposed addition',js('return document.querySelector("#lanes article").innerText.includes("+Proposed caption")'))
  check('browser diff did not save',json.loads(urllib.request.urlopen(base+'/api/state').read())['lanes'][0]['result']=='')
  js('const a=document.querySelector("#lanes article");Array.from(a.querySelectorAll("button")).find(b=>b.textContent==="Load history").click()')
  eventually(lambda:js('return document.querySelector("#lanes article select option")!==null'))
  check('browser history initial snapshot visible',js('return document.querySelector("#lanes article select option").textContent.includes("initial snapshot")'))
  cmd('WebDriver:DeleteSession')
 finally:
  firefox.terminate();server.terminate()
  for p in (firefox,server):
   try:p.wait(5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
print(json.dumps({'passed':sum(checks.values()),'total':len(checks),'checks':checks},indent=2))
