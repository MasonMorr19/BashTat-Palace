'use strict';
/* Narrator: opens each place, reads A Village Evening and speaks the visitor's lines in Peace Commons.
   Everything comes from narrator/lines.json and narrator/clips/. A local copy can serve other files at those two
   addresses to change the voice; this code stays the same. A clip plays only with its exact line, and a line
   without a clip shows as "not recorded yet". */
(async()=>{
 const LINES={};
 try{const q=await fetch('narrator/lines.json',{cache:'no-store'});if(!q.ok)throw 0;for(const l of (await q.json()).lines)LINES[l.id]={...l,url:l.ready?'narrator/clips/'+l.file:null}}catch{return}
 const $=id=>document.getElementById(id);
 let audio=null,run=0,wait=null,on=true,greeted=new Set();
 try{on=localStorage.getItem('palace-narrator')!=='off'}catch{}
 const box=document.createElement('div');
 box.id='palaceNarrator';box.setAttribute('role','status');
 box.style.cssText='pointer-events:none;position:fixed;left:50%;bottom:16px;transform:translateX(-50%);max-width:min(620px,92vw);padding:10px 16px;background:#132b39ee;color:#fff4dd;border:1px solid #dfbd7f;border-radius:10px;font:16px/1.4 system-ui,sans-serif;z-index:9999;display:none';
 document.body.append(box);
 let sign=null;
 function board(text){ // the same caption inside the headset: above the room picture, or in Peace Commons
  if(sign){
   const mesh=sign.getObject3D('mesh');
   mesh?.material.map.dispose();mesh?.material.dispose();mesh?.geometry.dispose();
   sign.remove();sign=null;
  }
  const room=(window.PeaceCommons?.info.state!=='idle'&&$('peaceCaption'))||$('palaceRoom');
  if(!room||!text||!window.THREE)return;
  const c=document.createElement('canvas');c.width=1400;c.height=260;const g=c.getContext('2d');
  g.fillStyle='#132b39';g.fillRect(0,0,1400,260);g.fillStyle='#fff4dd';g.font='44px sans-serif';g.textAlign='center';g.textBaseline='middle';
  const rows=[''];for(const w of text.split(' ')){const t=(rows.at(-1)+' '+w).trim();if(g.measureText(t).width<1320)rows[rows.length-1]=t;else rows.push(w)}
  rows.slice(0,5).forEach((r,i)=>g.fillText(r,700,130+(i-(Math.min(rows.length,5)-1)/2)*50));
  const e=document.createElement('a-entity');e.setAttribute('position',room.dataset.board||'0 6.5 -5.8');room.append(e);sign=e;
  const add=()=>{if(sign!==e)return;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;e.setObject3D('mesh',new THREE.Mesh(new THREE.PlaneGeometry(6,1.12),new THREE.MeshBasicMaterial({map:t,toneMapped:false})))};
  if(e.hasLoaded)add();else e.addEventListener('loaded',add,{once:true});
 }
 function caption(text){box.textContent=text;box.style.display=text?'block':'none';board(text)}
 function stop(){run++;clearTimeout(wait);if(audio){audio.onended=audio.onerror=null;audio.pause();audio=null}caption('')}
 function one(id,ticket){return new Promise(done=>{
  const l=LINES[id];if(!l||ticket!==run)return done(false);
  if(!l.url){caption(l.text+'  (not recorded yet)');wait=setTimeout(()=>done(ticket===run),Math.max(3500,l.text.length*55));return}
  caption(l.text);const a=audio=new Audio(l.url);a.volume=.9;
  const end=ok=>{if(audio===a)audio=null;done(ok&&ticket===run)};
  a.onended=()=>end(true);a.onerror=()=>{caption(l.text+'  (clip did not play)');wait=setTimeout(()=>end(true),2500)};
  a.play().catch(()=>a.onerror?.());
 })}
 function say(ids,hold){ // hold keeps the headset caption up until the next line or stop()
  stop();
  const t=run;
  ids=ids.filter(id=>Object.hasOwn(LINES,id));
  if(!on||!ids.length)return;
  wait=setTimeout(async()=>{
   for(const id of ids){
    if(id.startsWith('hello_'))greeted.add(id);
    if(!await one(id,t))return;
   }
   if(t===run){if(hold)box.style.display='none';else caption('')}
  },700);
 }
 function room(){
  const r=window.PalaceRooms;
  if(!r?.active)return;
  const {stage,station,language}=r.info;
  const zoom=['eagle','gate','path','heart','close','listen','lookout'][stage];
  const ids=greeted.has('hello_en')?[]:['hello_en'];
  ids.push('room_'+station+'_'+zoom);
  const lang={bashkir:'ba',tatar:'tt'}[language]||{'istanbul-waterfront':'tr','pasig-garden':'tl'}[station];
  if(lang&&!greeted.has('hello_'+lang))ids.push('hello_'+lang);
  if(stage===6)ids.push('letterhome_lookout_5_'+(lang||'en'));
  say(ids);
 }
 addEventListener('keydown',e=>{
  if(!e.altKey||e.code!=='KeyN'||e.repeat)return;
  on=!on;
  try{localStorage.setItem('palace-narrator',on?'on':'off')}catch{}
  stop();caption('Narrator '+(on?'on':'off'));wait=setTimeout(()=>caption(''),1500);
 });
 addEventListener('pagehide',stop);
 window.PalaceNarrator={stop,say,room,get info(){
  const v=Object.values(LINES);
  return {on,lines:v.length,recorded:v.filter(l=>l.url).length,playing:audio?.getAttribute('src')||null,caption:box.textContent};
 }};
 room();
})();
