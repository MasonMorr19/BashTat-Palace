import {spawn} from 'node:child_process';import http from 'node:http';import fs from 'node:fs';import path from 'node:path';
const TY={'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css','.glb':'model/gltf-binary','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.wav':'audio/wav','.mp3':'audio/mpeg','.ogg':'audio/ogg'};
export function serve(root,port){return new Promise(r=>{const s=http.createServer((q,a)=>{const f=path.join(root,decodeURIComponent(new URL(q.url,'http://x').pathname).replace(/\/$/,'/index.html'));if(!path.resolve(f).startsWith(path.resolve(root))||!fs.existsSync(f)||fs.statSync(f).isDirectory()){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':TY[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(a)}).listen(port,'127.0.0.1',()=>r(s))})}
export async function open(prof,url,{w=1920,h=1080,init}={}){
 const br=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0',`--user-data-dir=${prof}`,'--no-first-run','--mute-audio','--enable-gpu','--ignore-gpu-blocklist','--use-angle=d3d11','--hide-scrollbars',`--window-size=${w},${h}`,'about:blank'],{stdio:['ignore','ignore','pipe']});
 const port=await new Promise((ok,no)=>{let s='';br.stderr.on('data',d=>{s+=d;const m=s.match(/ws:\/\/[^:]+:(\d+)/);if(m)ok(m[1])});br.on('exit',()=>no(Error(s)))});
 const tab=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t=>t.type==='page');
 const ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let n=0;const m=new Map(),logs=[];
 ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id)m.get(d.id)?.(d);else if(d.method==='Runtime.exceptionThrown')logs.push(d.params.exceptionDetails.exception?.description?.slice(0,300))};
 const send=(method,params={})=>new Promise(r=>{m.set(++n,r);ws.send(JSON.stringify({id:n,method,params}))});
 const ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});if(r.error||r.result.exceptionDetails)throw Error(JSON.stringify(r.error||r.result.exceptionDetails).slice(0,900));return r.result.result.value};
 await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile:false});
 if(init)await send('Page.addScriptToEvaluateOnNewDocument',{source:init});await send('Page.navigate',{url});
 return{send,ev,logs,shot:async(f,q=92)=>{const r=await send('Page.captureScreenshot',{format:'jpeg',quality:q});const b=Buffer.from(r.result.data,'base64');if(f)fs.writeFileSync(f,b);return b},close:async()=>{await Promise.race([send('Browser.close'),new Promise(r=>setTimeout(r,1500))]);br.kill()}}}
export const sleep=t=>new Promise(r=>setTimeout(r,t));
