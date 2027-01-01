// Photographs every room. node tests/look.mjs <folder> [room numbers]
import {serve,open,sleep} from './browser.mjs';import path from 'node:path';import {fileURLToPath} from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url)),out=process.argv[2],only=process.argv[3]?process.argv[3].split(',').map(Number):[0,1,2,3,4,5,6],port=9520+Math.floor(Math.random()*400);
const sv=await serve(path.join(here,'..'),port),b=await open(path.join(out,'vr-look-profile'),`http://127.0.0.1:${port}/vr.html`,{w:1280,h:800});
try{let t0=Date.now();while(!(await b.ev('!!(window.LEVEL&&LEVEL.ready&&LEVEL.bench)'))&&Date.now()-t0<14000)await sleep(300);console.log('ready',await b.ev('!!LEVEL.ready'),(Date.now()-t0)/1000,'s',b.logs.slice(0,4),await b.ev('window.LEVEL_ERROR||""'));
for(const i of only){await b.ev(`LEVEL.open(${i})`);await sleep(1100);await b.shot(path.join(out,`vr_${i}.jpg`),88);console.log(i,JSON.stringify(await b.ev('(()=>{const r=document.querySelector("a-scene").renderer.info.render;return[r.calls,r.triangles]})()')))}
console.log(JSON.stringify(await b.ev('({bench:LEVEL.benchSize,quray:LEVEL.qurayIn,people:LEVEL.people.length})')),b.logs.slice(0,6))}catch(e){console.log('FAIL',e.message,b.logs.slice(0,5))}finally{await b.close();sv.close();process.exit()}
