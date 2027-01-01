'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),vm=require('node:vm'),assert=require('node:assert/strict'),{spawn}=require('node:child_process'),{pathToFileURL}=require('node:url');
const root=__dirname,pilot=path.join(root,'BLUE ATLAS - Pulse of Knowledge.html'),source=fs.readFileSync(pilot,'utf8'),checks=[],errors=[],requests=[];
function check(name,ok){assert.ok(ok,name);checks.push(name);console.log('PASS '+name)}
const m=source.match(/<script id="pulse-model">([\s\S]*?)<\/script>/);assert.ok(m);
const c=vm.createContext({});vm.runInContext(m[1]+';globalThis.p=Pulse;',c);const P=c.p;
const raw={schema:'pulse-v1',events:JSON.parse(JSON.stringify(P.demo))};const ev=P.validate(raw);
check('7 existing station IDs, 12 synthetic events',P.anchors.length===7&&ev.length===12);
check('full snapshot 7 anchors, 5 threads',P.snapshot(ev,12).active.size===7&&P.snapshot(ev,12).links.length===5);
check('empty snapshot no events/anchors/threads',P.snapshot(ev,0).visible.length===0&&P.snapshot(ev,0).active.size===0&&P.snapshot(ev,0).links.length===0);
check('third event connects first two approved stations',P.snapshot(ev,3).active.size===2&&P.snapshot(ev,3).links.length===1);
function rejected(name,mutate){const x=JSON.parse(JSON.stringify(raw));mutate(x);try{P.validate(x)}catch(e){check(name,true);return}throw Error('Unexpected accepted input '+name)}
rejected('reject unapproved events',x=>x.events[0].approved=false);
rejected('reject private text fields',x=>x.events[0].personal_note='synthetic private field');
rejected('reject duplicate IDs',x=>x.events[1].event_id=x.events[0].event_id);
rejected('reject invalid date',x=>x.events[0].timestamp='2027-02-31T10:00:00.000Z');
rejected('reject unknown anchor',x=>x.events[0].anchor_id='fake');
rejected('reject thread before endpoints',x=>x.events[2].timestamp='2026-12-31T00:00:00.000Z');
rejected('reject duplicate edge',x=>x.events.push({...x.events[2],event_id:'evt-extra',timestamp:'2027-01-02T00:00:00.000Z'}));
const sample=JSON.parse(fs.readFileSync(path.join(root,'pulse-approved-example.json'),'utf8'));check('approved fixture parsed',P.validate(sample).length===3);
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'pulse-qa-')),chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--disable-background-networking','--no-first-run','--mute-audio','--remote-debugging-port=0','--user-data-dir='+profile,'--window-size=1280,900','about:blank'],{windowsHide:true,stdio:'ignore'});
let ws,seq=0,pending=new Map();const wait=ms=>new Promise(r=>setTimeout(r,ms));async function until(fn,ms=20000){const end=Date.now()+ms;while(Date.now()<end){try{const v=await fn();if(v)return v}catch{}await wait(100)}throw Error('Timed out')}
function call(method,params={}){const id=++seq;return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP timeout: '+method))},10000);pending.set(id,{resolve:v=>{clearTimeout(timer);resolve(v)},reject:e=>{clearTimeout(timer);reject(e)}});ws.send(JSON.stringify({id,method,params}))})}
async function e(expression){const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true,userGesture:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value}
(async()=>{try{
const port=await until(()=>Number(fs.readFileSync(path.join(profile,'DevToolsActivePort'),'utf8').split('\n')[0]));const tab=await until(async()=> (await fetch('http://127.0.0.1:'+port+'/json/list').then(r=>r.json())).find(x=>x.type==='page'));ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const p=pending.get(d.id);if(p){pending.delete(d.id);d.error?p.reject(Error(JSON.stringify(d.error))):p.resolve(d.result)}}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);else if(d.method==='Network.requestWillBeSent'&&/^https?:/i.test(d.params.request.url))requests.push(d.params.request.url)};
await call('Runtime.enable');await call('Page.enable');await call('Network.enable');await call('Page.navigate',{url:pathToFileURL(pilot).href});
await until(()=>e("document.querySelectorAll('#nodes .node').length===7"));
check('Chrome full demo actually renders 7 lit nodes and 5 connections',await e("document.getElementById('anchors').textContent==='7/7' && document.querySelectorAll('#edges line').length===5 && document.getElementById('shown').textContent==='12'"));
await e("document.getElementById('timeline').value='0';document.getElementById('timeline').dispatchEvent(new Event('input'));true");check('timeline can return to blank palace',await e("document.querySelectorAll('#nodes .active').length===0&&document.getElementById('shown').textContent==='0'"));
await e("document.getElementById('step').click();document.getElementById('step').click();document.getElementById('step').click();true");check('step three lights two anchors and one connection',await e("document.querySelectorAll('#nodes .active').length===2&&document.querySelectorAll('#edges line').length===1"));
await e("document.getElementById('filter').value='thread';document.getElementById('filter').dispatchEvent(new Event('change'));true");check('thread filter shows only five thread events',await e("document.querySelectorAll('#events .entry').length===5"));
await e("document.querySelectorAll('#stations button')[6].click();true");check('anchor selection updates details',await e("document.getElementById('detail').textContent.startsWith('View')"));
await e("document.getElementById('replay').click();true");await until(()=>e("Number(document.getElementById('shown').textContent)>=1"),6000);check('replay advances from zero',true);await e("document.getElementById('replay').click();true");const before=await e("document.getElementById('shown').textContent");await wait(1800);check('pause stops replay',await e("document.getElementById('shown').textContent")==before);
await call('DOM.enable');const doc=await call('DOM.getDocument');const id=(await call('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'#import'})).nodeId;await call('DOM.setFileInputFiles',{nodeId:id,files:[path.join(root,'pulse-approved-example.json')]});
await until(()=>e("document.getElementById('msg').textContent.includes('Loaded 3 approved')"));
check('metadata import lights 2 anchors and one thread',await e("document.getElementById('badge').textContent.includes('Imported')&&document.getElementById('shown').textContent==='3'&&document.getElementById('anchors').textContent==='2/7'"));
await e("(()=>{const x=new DataTransfer();x.items.add(new File(['{\"schema\":\"pulse-v1\",\"events\":[{\"kind\":\"anchor\",\"personal_note\":\"not allowed\"}]}'],'synthetic-bad.json',{type:'application/json'}));let f=document.getElementById('import');f.files=x.files;f.dispatchEvent(new Event('change'));return true})()");
await until(()=>e("document.getElementById('msg').textContent.startsWith('Rejected:')"));
check('invalid file rejected and prior state unchanged',await e("document.getElementById('shown').textContent==='3'"));
await e("document.getElementById('reset').click();true");check('reset restores synthetic demo',await e("document.getElementById('badge').textContent.includes('Synthetic')&&document.getElementById('shown').textContent==='12'"));
await call('Emulation.setDeviceMetricsOverride',{width:1280,height:1100,deviceScaleFactor:1,mobile:false});await call('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});await wait(300);const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true});fs.writeFileSync(path.join(root,'Pulse Desktop QA.png'),Buffer.from(shot.data,'base64'));
await call('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:true});await wait(150);
check('mobile width fits viewport',await e("document.documentElement.scrollWidth===document.documentElement.clientWidth"));
check('no external page requests or JS exceptions',!requests.length&&!errors.length);
const receipt={status:'PASS',checks,requests,errors,limits:'Synthetic/fixture data only; no real vault, Quest, audio, or public deployment.'};fs.writeFileSync(path.join(root,'Pulse QA.json'),JSON.stringify(receipt,null,2)+'\n');console.log('PASS '+checks.length+'/'+checks.length);
}catch(err){console.error(err);fs.writeFileSync(path.join(root,'Pulse QA.json'),JSON.stringify({status:'FAIL',checks,errors,requests,error:String(err)},null,2));process.exitCode=1}finally{if(ws)ws.close();chrome.kill();await wait(600);try{if(path.dirname(profile)===os.tmpdir()&&path.basename(profile).startsWith('pulse-qa-'))fs.rmSync(profile,{recursive:true,force:true,maxRetries:2,retryDelay:100})}catch{}}})();