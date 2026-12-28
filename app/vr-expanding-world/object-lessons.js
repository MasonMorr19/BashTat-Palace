
'use strict';
window.ObjectLessons=(()=>{
 const T=THREE,$=id=>document.getElementById(id),langs={ufa:'ba',kazan:'tt',tahanan:'tl'};
 let cards=[],zones=new Map(),prompt=null,city='',rig=null,headRef=null,enabled=true,challenge=null,seen=new Set(),scores={},lastStatus='',lastTick=0;
 try{const s=JSON.parse(localStorage.getItem('palace-v43-object-learning')||'{}');seen=new Set(s.seen||[]);scores=s.scores||{}}catch{}
 const concept=key=>PALACE_SPEECH.bank.find(x=>x.gloss===key);
 const persist=()=>{try{localStorage.setItem('palace-v43-object-learning',JSON.stringify({seen:[...seen],scores}))}catch{}};
 const status=s=>{$('objectStatus').textContent=s};
 function setVis(e,yes){if(!e?.object3D)return;e.object3D.visible=yes;e.classList.toggle('interactable',yes)}
 function clear(){for(const a of cards)a.panel.release();prompt?.release();cards=[];zones=new Map();prompt=null;challenge=null;rig=null;headRef=null;lastStatus='';}
 function pos(x,y,z){return new T.Vector3(x,y,z)}
 function local(p,x,y,z){return pos(p.x+p.fz*x+p.fx*z,y,p.z-p.fx*x+p.fz*z)}
 function cafe(p,x,y,z){let a=p.cafeYaw;return pos(p.cafe[0]+Math.cos(a)*x+Math.sin(a)*z,y,p.cafe[1]-Math.sin(a)*x+Math.cos(a)*z)}
 function build({card,city:k,rig:player}){
  clear();city=k;rig=player;enabled=$('objectEnabled').checked;
  const l=langs[city];
  function add(zone,title,word,p,condition=()=>true,dynamic=null){
   const entry=concept(word),term=entry?.words?.[l];if(!term)return;
   let a={id:city+':'+zone+':'+word,zone,title,word,term,p,condition,dynamic,panel:null,revealUntil:0,lastDraw:''};const area=zones.get(zone)||{title,items:[]};zones.set(zone,area);area.items.push(a);
   a.panel=card({x:p.x,y:p.y,z:p.z},'Study',[word,'Select to study'],()=>select(a),'wayMenuObject-'+cards.length);a.panel.e.setAttribute('scale','0.21 0.21 0.21');cards.push(a);setVis(a.panel.e,false);
  }
  for(const p of Neighborhood.info.plots){
   if(p.i<0)continue;let z='kiosk-'+p.i,name=['Tea stall','Book kiosk','Market stall','Waiting shelter','Flower garden','Water pavilion','Neighborhood porch'][p.i];
   const cond=()=>!Venues.inside&&!CityBlock.inside&&Neighborhood.info.visible;
   const addAt=(w,x,y,b)=>add(z,name,w,local(p,x,y,b),cond);
   if(p.i===0){addAt('tea',-.54,1.83,.22);addAt('spoon',.60,1.65,.40);addAt('roof',0,2.82,.30)}
   if(p.i===1){addAt('book',-.54,1.95,.08);addAt('paper',.85,1.76,.38);addAt('roof',0,2.82,.40)}
   if(p.i===2){if(city==='tahanan'){addAt('onion',-1.08,1.88,.14);addAt('banana',-.54,1.88,.14);addAt('lemon',0,1.88,.14)}else{addAt('carrot',-1.08,1.90,.14);addAt('cabbage',-.54,1.90,.14);addAt('cucumber',0,1.90,.14)}}
   if(p.i===3){addAt('roof',0,2.87,0);addAt('bench',0,.94,-.55)}
   if(p.i===4){addAt('leaf',.6,1.15,.12);addAt('flower',-1.08,1.22,.80);addAt('lamp',-1.12,2.87,-.91);addAt('stone',0,.55,.72)}
   if(p.i===5){addAt('water',0,1.42,-.2);addAt('roof',0,2.94,0);addAt('leaf',1,1.18,.62)}
   if(p.i===6){addAt('door',0,1.77,-.90);addAt('window',1,1.78,-.90);addAt('lamp',-1,2.67,.85)}
  }
  const b=CityBlock.info;
  if(b.available){
   const cond=()=>!Venues.inside&&!CityBlock.inside;
   let [x,z]=b.shelter,[ux,uz]=b.direction;
   const sp=(a,y,c)=>pos(x+uz*a+ux*c,y,z-ux*a+uz*c);
   add('bus','City bus stop','bus',sp(0,2.86,-.9),()=>cond()&&CityBlock.info.dwell>0,()=>{const q=CityBlock.info.bus;return q?pos(q[0],2.8,q[1]):null});
   add('bus','City bus stop','roof',sp(.50,2.42,.9),cond);
   add('bus','City bus stop','bench',sp(-.50,.97,.2),cond);
   add('bus','City bus stop','map',sp(-.77,1.64,1.45),()=>cond()&&$('blockDetailMode').checked);
   const inCafe=()=>CityBlock.inside&&!Venues.inside;
   const ca=(w,x,y,z,extra=()=>true)=>add('cafe','Tea house',w,cafe(b,x,y,z),()=>inCafe()&&extra());
   ca('tea',-2.1,1.68,-1.42);ca('bread',-1.5,1.57,-1.42,()=>$('blockDetailMode').checked);
   ca('window',2.02,1.85,2.61);ca('lamp',1.6,2.45,-.4);ca('cup',1.87,1.35,.9);ca('sugar',-1.62,1.79,-.92);
  }
  for(const v of Venues.info.venues){
   const i=Number(v.key.split('-').at(-1)),cond=()=>Venues.inside===v.key&&$('venueDetail').checked;
   const at=(w,x,y,z)=>add('venue-'+i,v.title,w,pos(v.ix+x,y,v.iz+z),cond);
   if(i===0){at('ball',10.75,1.82,-v.id/2+.9);at('lamp',0,4.95,0);at('ticket',-7.3,2.6,v.id/2-.5)}
   if(i===1){at('vase',-5.2,2.95,-3.3);at('book',2.6,2.88,-3.3);at('art',0,2.86,-3.3)}
   if(i===2){at('book',-.63,1.49,-4.2);at('pencil',-3,1.22,-.75);at('paper',.95,1.22,.90);at('chalk',-1.5,1.18,-v.id/2+.36);at('lamp',v.iw*.32,4.2,0)}
  }
  prompt=card({x:0,y:1.4,z:0},'Object challenge',['Choose an object'],()=>hearPrompt(),'wayMenuObjectPrompt');prompt.e.setAttribute('scale','0.24 0.24 0.24');setVis(prompt.e,false);
  $('objectEnabled').onchange=()=>{enabled=$('objectEnabled').checked;if(!enabled)cancel()};
  status('Approach a marked object to study its name. The corner menu opens a challenge.');
  lastStatus='';updateHud();
 }
 function areaNear(){
  if(!rig)return null;const p=rig.object3D.position;
  let best=null;
  for(const [key,z] of zones){const live=z.items.filter(a=>a.condition()&&!a.dynamic);if(live.length<2)continue;let d=Math.min(...live.map(a=>Math.hypot(a.p.x-p.x,a.p.z-p.z)));if(d<=8&&(!best||d<best.d))best={key,z,live,d}}
  return best;
 }
 function current(){return challenge?.queue[challenge.index]||null}
 function challengeText(){
  const q=current();if(!q)return '';
  return (($('objectTextHint').checked||!SpeechShelf.exact(langs[city],q.term))?'Find: '+q.term:'Listen and choose')+' · '+(challenge.index+1)+'/'+challenge.queue.length+' · '+challenge.correct+' correct';
 }
 function updateHud(){
  const a=areaNear(),q=current(),key=[a?.key,seen.size,challenge?.index,challenge?.correct,challenge?.wrong,enabled,challenge?.zone].join('|');
  if(key===lastStatus)return;lastStatus=key;$('objectCount').textContent=cards.length+' interactive objects in '+city+' · '+seen.size+' objects studied across regions · '+Object.values(scores).reduce((a,b)=>a+b,0)+' challenges completed';
  $('objectNearby').textContent=a?'Nearby: '+a.z.title:'Walk near a kiosk, tea house, bus shelter or venue.';
  $('objectChallenge').textContent=challenge?'Cancel challenge':'Start nearby challenge';$('objectPrompt').textContent=q?challengeText():'';
  $('objectHear').disabled=!q;
 }
 function drawPrompt(){
  if(!prompt)return;
  let q=current();if(q)prompt.draw(($('objectTextHint').checked||!SpeechShelf.exact(langs[city],q.term))?q.term:'Listen and choose',['Find the matching object',(challenge.index+1)+' / '+challenge.queue.length+' · '+challenge.correct+' correct','Select for the word']);
 }
 function hearPrompt(){const q=current();if(!q)return false;if(SpeechShelf.exact(langs[city],q.term))SpeechShelf.playWords([q.term],langs[city]);else{drawPrompt();$('objectPrompt').textContent=challengeText()}return true}
 function cancel(){challenge=null;status('Explore and select objects freely.');updateHud();return true}
 function start(){
  if(challenge)return cancel(); if(!enabled){status('Enable object learning first.');return false}
  const a=areaNear();if(!a){status('Move closer to a scene with at least two learning objects.');return false}
  const pool=[...a.live];for(let i=pool.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[pool[i],pool[j]]=[pool[j],pool[i]]}
  challenge={zone:a.key,title:a.z.title,queue:pool.slice(0,Math.min(3,pool.length)),index:0,correct:0,wrong:0};
  status('Challenge: '+challenge.title+'. Study the word and select the physical object.');drawPrompt();updateHud();hearPrompt();return true;
 }
 function select(a){
  if(!enabled||!a.condition()||!rig)return false;const p=rig.object3D.position;
  if(Math.hypot(p.x-a.p.x,p.z-a.p.z)>7){status('Walk closer to the object.');return false}
  if(challenge){
   const q=current();if(a.zone!==challenge.zone){status('Stay in the current learning station.');return false}
   if(a!==q){challenge.wrong++;status('Not that object. Review the word and try another.');hearPrompt();updateHud();return false}
   challenge.correct++;seen.add(a.id);a.revealUntil=performance.now()+2200;challenge.index++;
   if(challenge.index>=challenge.queue.length){const c=challenge;scores[city+':'+c.zone]=(scores[city+':'+c.zone]||0)+1;persist();challenge=null;status('Challenge complete: '+c.correct+'/'+c.queue.length+' objects found · '+c.wrong+' retry'+(c.wrong===1?'':'s')+'.');SpeechShelf.playWords([a.term],langs[city]);}
   else{persist();status('Correct! Now find the next object.');drawPrompt();hearPrompt()}
  }else{seen.add(a.id);a.revealUntil=performance.now()+5500;persist();status(a.word+' = '+a.term+' · vocabulary caption');SpeechShelf.playWords([a.term],langs[city]);}
  updateHud();return true
 }
 function tick(head,fwd){
  if(!rig)return;headRef=head;
  const t=performance.now();const p=rig.object3D.position;
  // Do not keep a previous room's quiz when the learner leaves its scene.
  if(challenge&&!zones.get(challenge.zone)?.items.some(a=>a.condition()&&Math.hypot(p.x-a.p.x,p.z-a.p.z)<13)){challenge=null;status('Challenge ended because you left the station.')}
  for(const a of cards){if(a.dynamic){const q=a.dynamic();if(q){a.p.copy(q);a.panel.e.object3D.position.copy(q)}}const d=Math.hypot(p.x-a.p.x,p.z-a.p.z),show=enabled&&a.condition()&&d<7.1&&(!challenge||a.zone===challenge.zone&&!a.dynamic);setVis(a.panel.e,show);if(!show)continue;
   const revealed=t<a.revealUntil&&!challenge,mode=challenge?'quiz':revealed?'shown':'study';if(a.lastDraw!==mode){a.lastDraw=mode;a.panel.draw(mode==='quiz'?'?':revealed?a.term:'Study',[mode==='quiz'?'Select object':a.word,mode==='quiz'?'':revealed?'Select to review':'Select to study']);}
  }
  if(prompt){let show=enabled&&!!current();setVis(prompt.e,show);if(show){let flat=new T.Vector3(fwd.x,0,fwd.z);if(flat.lengthSq()<.01)flat.set(0,0,-1);else flat.normalize();const r=new T.Vector3(-flat.z,0,flat.x);prompt.e.object3D.position.copy(head.clone().addScaledVector(flat,1.3).addScaledVector(r,-.46).add(new T.Vector3(0,.25,0)));prompt.e.object3D.lookAt(head)}}
  if(t-lastTick>250){lastTick=t;updateHud()}
 }
 $('objectChallenge').onclick=start;$('objectHear').onclick=hearPrompt;
 $('objectTextHint').onchange=()=>{lastStatus='';drawPrompt();updateHud()};
 const report=msg=>{$('objectTransferStatus').textContent=msg};
 $('objectExport').onclick=()=>{
   const data={format:'palace-object-learning',version:1,exportedAt:new Date().toISOString(),seen:[...seen],scores:{...scores}};
   const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='palace-object-progress.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);report('Saved a portable progress file. Keep it for your next version or device.');
 };
 $('objectImport').onchange=async e=>{
   const f=e.target.files?.[0];if(!f)return;
   try{
    if(f.size>262144)throw Error('Progress file is too large');
    const d=JSON.parse(await f.text());
    const id=/^(ufa|kazan|tahanan):(kiosk-[0-6]|venue-[0-2]|bus|cafe):[a-z][a-z -]{0,48}$/;
    const zone=/^(ufa|kazan|tahanan):(kiosk-[0-6]|venue-[0-2]|bus|cafe)$/;
    if(d.format!=='palace-object-learning'||d.version!==1||!Array.isArray(d.seen)||d.seen.length>5000||!d.seen.every(x=>typeof x==='string'&&id.test(x))||!d.scores||typeof d.scores!=='object'||Array.isArray(d.scores)||!Object.entries(d.scores).every(([k,v])=>zone.test(k)&&Number.isSafeInteger(v)&&v>=0&&v<=1000000))throw Error('Not a compatible Palace object progress file');
    for(const x of d.seen)seen.add(x);for(const [k,v] of Object.entries(d.scores))scores[k]=Math.max(scores[k]||0,v);
    persist();lastStatus='';updateHud();report('Progress merged; existing records kept.');
   }catch(err){report('Import skipped: '+err.message)}finally{e.target.value=''}
 };
 return {build,clear,tick,start,cancel,hearPrompt,get active(){return !!challenge},get info(){return{city,count:cards.length,zones:[...zones].map(([key,z])=>({key,title:z.title,count:z.items.length})),objects:cards.map(a=>({id:a.id,elementId:a.panel.e.id,zone:a.zone,word:a.word,term:a.term,x:a.p.x,y:a.p.y,z:a.p.z,visible:a.panel.e.object3D?.visible||false})),challenge:challenge?{zone:challenge.zone,term:current()?.term,word:current()?.word,index:challenge.index,correct:challenge.correct,wrong:challenge.wrong}:null,seen:seen.size,scores:{...scores}}}};
})();
