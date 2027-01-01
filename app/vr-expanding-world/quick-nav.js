
'use strict';
window.SpeechShelf=(()=>{
 const $=id=>document.getElementById(id), langCity={ufa:'ba',kazan:'tt',tahanan:'tl'}, data=PALACE_SPEECH;
 const langNames={ba:'Bashkort',tt:'Tatar',tr:'Turkish',ru:'Russian',tl:'Tagalog'};
 const norm=s=>String(s||'').normalize('NFC').trim().replace(/\s+/g,' ').toLocaleLowerCase();
 let now=null,seq=0,selection=null,searchTicket=0,practice=[];
 try{practice=JSON.parse(localStorage.getItem('palace-v42-practice')||'[]');if(!Array.isArray(practice))practice=[]}catch{}
 const exact=(l,w)=>data.clips[l]?.[norm(w)]||null;
 // A character's own recording (cast-speech.js) when there is one, else the ordinary clip.
 const spoken=(l,w,who)=>window.CAST_SPEECH?.[who]?.[l]?.[norm(w)]||exact(l,w);
 function report(s){$('speechStatus').textContent=s}
 async function find(l,w){
  const term=String(w||'').trim();if(!term||!langNames[l])return null;
  let local=exact(l,term);if(local)return local;
  return null; // This public static edition has no private pronunciation lookup server.
 }
 function stop(){window.PalaceNarrator?.stop();window.StoryWalks?.stop();seq++;if(now){now.pause();now.removeAttribute('src');now=null;} }
 function playOne(clip,ticket){
  return new Promise(resolve=>{
   if(ticket!==seq){resolve(false);return}
   const a=new Audio(clip.url);now=a;a.volume=Number($('speechVolume').value)/100;
   a.playbackRate=Number($('speechPace').value);a.preload='auto';
   let done=false;const finish=ok=>{if(done)return;done=true;if(now===a)now=null;resolve(ok)};
   a.onended=()=>finish(true);a.onerror=()=>finish(false);a.onpause=()=>{if(!a.ended)finish(Number.isFinite(a.duration)&&a.currentTime>=a.duration-.03)}; // the browser also pauses a clip when it ends
   a.play().catch(()=>finish(false));
  })
 }
 async function playClips(clips){window.LivingDialogue?.stopAudio();window.PeaceCommons?.stopSpeech();stop();let ticket=seq;
  if(!clips.length){report('No matching recording. Use word lookup or add it to your practice list.');return false}
  for(const c of clips){if(ticket!==seq)return false;report('Playing '+c.word+' • '+c.voice);if(!await playOne(c,ticket)){if(ticket===seq)report('Playback did not start. Select Play again.');return false}}
  if(ticket===seq)report('Finished • '+clips.map(c=>c.word).join(' / '));return true
 }
 function playWords(words,language=langCity[StreetWalk.city],who=null){
  const clips=words.map(w=>spoken(language,typeof w==='string'?w:w.word,who)).filter(Boolean);
  return playClips(clips)
 }
 function playStop(){return playWords(StreetWalk.data.landmarks[StreetWalk.target].words)}
 function autoWords(words,language,who){if($('speechOnReveal').checked)return playWords(words,language,who)}
 function autoPhrase(phrase,fallback,who){
  if(!$('speechOnReveal').checked)return;
  const l=langCity[StreetWalk.city],c=exact(l,phrase)?spoken(l,phrase,who):spoken(l,fallback,who);
  if(c)playClips([c])
 }
 function renderStop(){
  const a=window.StreetWalk;if(!a?.data)return;const st=a.data.landmarks[a.target],l=langCity[a.city],el=$('stopSpeech');const signature=a.city+':'+a.target;
  if(el.dataset.signature===signature)return;el.dataset.signature=signature;el.replaceChildren();
  for(const w of st.words){const b=document.createElement('button');b.textContent='Hear '+w.word;b.title=w.gloss;b.disabled=!exact(l,w.word);b.onclick=()=>playWords([w],l);el.append(b)}
 }
 function renderPractice(){const el=$('savedWords');el.replaceChildren();
  for(const row of practice.slice(-50).reverse()){const b=document.createElement('button');b.textContent=(row.available?'✓ ':'Gap: ')+langNames[row.lang]+' · '+row.word;b.onclick=()=>{$('lookupLang').value=row.lang;$('lookupWord').value=row.word;lookup()};el.append(b)}
 }
 async function lookup(){let ticket=++searchTicket,l=$('lookupLang').value,w=$('lookupWord').value.trim();selection=null;$('lookupPlay').disabled=true;$('lookupSave').disabled=!w;
  if(!w){report('Enter the exact word or phrase.');return}
  report('Searching the included public vocabulary…');let c=await find(l,w);if(ticket!==searchTicket)return;selection=c;
  if(c){report('Recording found: '+c.word+' • '+c.voice+(c.gloss?' • '+c.gloss:'')+(c.external?' • laptop source':' • bundled offline'));$('lookupPlay').disabled=false}
  else report('No bundled recording for '+w+' ('+langNames[l]+'). Save as a recording gap, or check spelling.');
  $('lookupSave').disabled=false;
 }
 function save(){const l=$('lookupLang').value,w=$('lookupWord').value.trim();if(!w)return;let r={lang:l,word:w,available:!!selection};practice=practice.filter(x=>!(x.lang===l&&norm(x.word)===norm(w)));practice.push(r);try{localStorage.setItem('palace-v42-practice',JSON.stringify(practice))}catch{}renderPractice();report((selection?'Saved for practice: ':'Saved as a recording gap: ')+w)}
 function renderBank(){
  const l=$('bankLang').value,q=norm($('bankSearch').value),el=$('bankResults');el.replaceChildren();let rows=data.bank.filter(r=>r.words[l]&&(!q||norm(r.gloss).includes(q)||norm(r.words[l]).includes(q)));
  $('bankCount').textContent=rows.length+' vocabulary concepts; select one to hear it';
  for(const r of rows.slice(0,24)){const b=document.createElement('button');b.textContent=r.words[l]+' · '+r.gloss;b.onclick=()=>playWords([r.words[l]],l);el.append(b)}
 }
 $('speechStop').onclick=stop;$('speechReplay').onclick=playStop;$('lookupGo').onclick=lookup;$('lookupWord').onkeydown=e=>{if(e.key==='Enter')lookup()};
 $('lookupWord').oninput=$('lookupLang').onchange=()=>{searchTicket++;selection=null;$('lookupPlay').disabled=true;$('lookupSave').disabled=true;};
 $('lookupPlay').onclick=()=>selection&&playClips([selection]);$('lookupSave').onclick=save;$('bankLang').onchange=$('bankSearch').oninput=renderBank;
 $('speechVolume').oninput=()=>{if(now)now.volume=Number($('speechVolume').value)/100};$('speechPace').onchange=()=>{if(now)now.playbackRate=Number($('speechPace').value)};
 renderBank();renderPractice();$('speechCoverage').textContent=Object.entries(data.summary.available).map(([k,n])=>langNames[k]+': '+n).join(' · ')+' bundled clips. Public checkpoint: every word shown here is included; add authorized local audio for more.';
 return {find,exact,playStop,playWords,autoWords,autoPhrase,renderStop,stop,get active(){return !!now},get summary(){return data.summary}};
})();
window.QuickNav=(()=>{
 const $=id=>document.getElementById(id),T=THREE;
 const pane=$('quickNav'), panel=$('quickPanel'), world=$('world'), scene=document.querySelector('a-scene'),rig=$('rig');
 let items=[],open=false,hoverSince=0,until=0,vrCity='',vrSignature='',junction=0,lastDom='',lastMap=0,side='right',disposed=0;
 function close(){open=false;until=0;hoverSince=0;panel.dataset.open='false';$('quickToggle').setAttribute('aria-expanded','false')}
 function toggle(){open=!open;until=open?performance.now()+7000:0;panel.dataset.open=String(open);$('quickToggle').setAttribute('aria-expanded',String(open));return open}
 function bubble(){if(!open)toggle();until=performance.now()+2200}
 function safe(fn){try{if(window.DistrictAtlas?.active)DistrictAtlas.exit(true);if(window.TourBus?.riding)TourBus.exit(true);if(window.CityBlock?.inside)CityBlock.leave();const ok=fn();if(ok===false){$('quickStatus').textContent='Destination unavailable in this region.';return false}close();return true}catch(e){$('quickStatus').textContent=e.message;return false}}
 function chooseCity(k){return safe(()=>StreetWalk.loadCity(k))}
 function visitBlock(){return safe(()=>CityBlock.visit())}
 function visitBus(){return safe(()=>$('visitBusStop').click())}
 function visitCafe(){return safe(()=>CityBlock.nearCafe())}
 function visitJunction(i){return safe(()=>RoadNetwork.goJunction(i))}
 function nextJunction(){return safe(()=>RoadNetwork.nextJunction())}
 function goStop(i){return safe(()=>StreetWalk.setTarget(i,true))}
 function sync(){
  const k=StreetWalk.city,opts=[...$('junctionSelect').options],sig=k+':'+opts.map(o=>o.textContent).join('|');
  if(lastDom!==sig){lastDom=sig;junction=0;$('quickCity').value=k;$('quickJunction').replaceChildren(...opts.map(o=>new Option(o.textContent,o.value)));$('quickStops').replaceChildren(...StreetWalk.data.landmarks.map((s,i)=>new Option((i+1)+' '+s.label,i)));$('quickBlock').disabled=$('quickBus').disabled=$('quickCafe').disabled=!CityBlock.info.available;$('quickGo').disabled=!opts.length}
  if($('quickStops').dataset.target!==k+':'+StreetWalk.target){$('quickStops').dataset.target=k+':'+StreetWalk.target;$('quickStops').value=String(StreetWalk.target)}SpeechShelf.renderStop()
 }
 function paintMap(){
  if(!open||scene.is('vr-mode'))return;const c=$('quickMap'),g=c.getContext('2d'),d=StreetWalk.data,p=rig.object3D.position;
  const [w,h]=d.extentMeters,scale=Math.min(284/w,130/h),cx=c.width/2,cy=c.height/2;
  const X=x=>cx+x*scale,Z=z=>cy+z*scale;
  g.fillStyle='#102b3c';g.fillRect(0,0,c.width,c.height);g.lineCap='round';
  for(const r of d.roadSegments){g.beginPath();r.points.forEach((q,i)=>i?g.lineTo(X(q[0]),Z(q[1])):g.moveTo(X(q[0]),Z(q[1])));g.strokeStyle=r.kind==='footway'?'#50695f':'#7f97a4';g.lineWidth=r.kind==='footway'?1:2;g.stroke()}
  g.beginPath();d.route.forEach((q,i)=>i?g.lineTo(X(q[0]),Z(q[1])):g.moveTo(X(q[0]),Z(q[1])));g.strokeStyle='#f5bd65';g.lineWidth=2;g.stroke();
  d.landmarks.forEach((lm,i)=>{g.fillStyle=i===StreetWalk.target?'#ffeabc':'#f5bd65';g.beginPath();g.arc(X(lm.point[0]),Z(lm.point[1]),3.2,0,Math.PI*2);g.fill();g.font='11px system-ui';g.fillText(i+1,X(lm.point[0])+4,Z(lm.point[1])-3)});
  g.fillStyle='#72edf0';g.beginPath();g.arc(X(p.x),Z(p.z),4,0,Math.PI*2);g.fill();
 }
 function disposeItems(){for(const a of items){a.e.remove();a.geo.dispose();a.mat.dispose();a.tex.dispose();}items=[];disposed++}
 function make(id,action){
  const c=document.createElement('canvas');c.width=640;c.height=220;const g=c.getContext('2d'),tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;
  const geo=new T.PlaneGeometry(.35,.12),mat=new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,depthTest:false,toneMapped:false}),mesh=new T.Mesh(geo,mat);mesh.renderOrder=100;
  const e=document.createElement('a-entity');e.id='quickVR-'+id;world.append(e);const mount=()=>e.setObject3D('mesh',mesh);if(e.hasLoaded)mount();else e.addEventListener('loaded',mount,{once:true});e.addEventListener('click',action);const draw=(title,subtitle)=>{g.fillStyle='#102b3c';g.fillRect(0,0,640,220);g.strokeStyle='#e6c17e';g.lineWidth=7;g.strokeRect(4,4,632,212);g.fillStyle='#ffe2a6';g.textAlign='center';g.font='bold 49px system-ui';g.fillText(title,320,88,604);g.fillStyle='#f4f6ef';g.font='34px system-ui';g.fillText(subtitle,320,158,604);tex.needsUpdate=true};return{e,geo,mat,tex,draw};
 }
 function buildVR(){
  disposeItems();vrCity=StreetWalk.city;vrSignature='';
  const choices=[['tab',()=>toggle()],['block',visitBlock],['bus',visitBus],['cafe',visitCafe],['junction',()=>{const n=$('junctionSelect').options.length;if(n)junction=(junction+1)%n;vrSignature='';bubble()}],['go',()=>visitJunction(junction)],['stop',()=>{const n=(StreetWalk.target+1)%7;goStop(n)}],['hear',()=>{if(ObjectLessons.active)ObjectLessons.hearPrompt();else SpeechShelf.playStop();bubble()}],['objects',()=>{ObjectLessons.start();close()}],['daily',()=>{DailyLife.cycle();vrSignature='';bubble()}],['season',()=>{SeasonWorld.cycle();vrSignature='';bubble()}],['earth',()=>{close();GeoJourney.start()}],['culture49',()=>{PhysicalCulture.visit();close()}],['grandHall',()=>{Venues.visitGrand();close()}],['city',()=>chooseCity(({ufa:'kazan',kazan:'tahanan',tahanan:'ufa'})[StreetWalk.city])],['close',close]];
  for(const [id,fn] of choices)items.push(make(id,fn));
 }
 function hover(el){if(!scene.is('vr-mode'))return;const id=el?.id||'',t=performance.now();if(id==='quickVR-tab'){if(!hoverSince)hoverSince=t;if(t-hoverSince>180){bubble()}}else{hoverSince=0;if(id.startsWith('quickVR-')&&open)until=t+2200}}
 function place(head,fwd){
  if(!window.StreetWalk?.data)return;sync();const t=performance.now();
  if(!scene.is('vr-mode')){if(items.length)disposeItems();if(open&&t-lastMap>180){lastMap=t;paintMap()}return}
  if(!items.length||vrCity!==StreetWalk.city||!items[0].e.isConnected)buildVR();
  if(open&&until&&t>until)close();
  const ops=$('junctionSelect').options,selected=ops[junction]?.textContent||'No junction';const available=CityBlock.info.available;
  const sig=[StreetWalk.city,junction,StreetWalk.target,open,available,DailyLife.info.phase,SeasonWorld.info.mode].join(':');
  if(sig!==vrSignature){vrSignature=sig;const labels=[['Streets',open?'Select to close':'Point here to open'],['Living block',available?'Visit street':'Not available'],['Bus stop',available?'Visit shelter':'Not available'],['Tea house',available?'Visit entrance':'Not available'],['Cross streets',selected],['Go to junction','Select to travel'],['Next memory stop','Stop '+((StreetWalk.target+1)%7+1)],['Hear words','Stop or challenge'],['Object challenge','Find nearby objects'],['Change time',DailyLife.info.phase],['Season',SeasonWorld.info.mode],['Explore Earth','Choose destination'],['Cultural gallery','Visit exhibits'],['Grand Heritage Hall',GrandHall.info.available?'Visit the hall':'Coming soon'],['Change region',({ufa:'Kazan',kazan:'Tahanan',tahanan:'Ufa'})[StreetWalk.city]],['Close','Return to world']];items.forEach((a,i)=>a.draw(...labels[i]))}
  const flat=new T.Vector3(fwd.x,0,fwd.z);if(flat.lengthSq()<.01)flat.set(0,0,-1);else flat.normalize();
  const right=new T.Vector3(-flat.z,0,flat.x),sgn=side==='right'?1:-1;
  items.forEach((a,i)=>{const show=i===0||open;const row=Math.floor((i-1)/2),col=(i-1)%2;const p=i===0?head.clone().addScaledVector(flat,1.15).addScaledVector(right,sgn*.48).add(new T.Vector3(0,.37,0)):head.clone().addScaledVector(flat,1.19).addScaledVector(right,sgn*(.25+col*.36)).add(new T.Vector3(0,.18-row*.14,0));a.e.object3D.position.copy(p);a.e.object3D.lookAt(head);a.e.object3D.visible=show;a.e.classList.toggle('interactable',show)})
 }
 $('quickToggle').onclick=toggle;pane.addEventListener('pointerenter',()=>{if(!scene.is('vr-mode'))bubble()});pane.addEventListener('pointerleave',()=>{if(!scene.is('vr-mode')&&!pane.contains(document.activeElement))close()});
 pane.addEventListener('focusout',()=>setTimeout(()=>{if(!pane.contains(document.activeElement)&&!pane.matches(':hover'))close()},30));
 $('quickClose').onclick=close;$('quickSide').onclick=()=>{side=side==='right'?'left':'right';pane.dataset.side=side;};
 $('quickCity').onchange=()=>chooseCity($('quickCity').value);$('quickBlock').onclick=visitBlock;$('quickBus').onclick=visitBus;$('quickCafe').onclick=visitCafe;
 $('quickGo').onclick=()=>visitJunction(Number($('quickJunction').value));$('quickNearest').onclick=nextJunction;$('quickStopGo').onclick=()=>goStop(Number($('quickStops').value));$('quickHear').onclick=()=>ObjectLessons.active?ObjectLessons.hearPrompt():SpeechShelf.playStop();$('quickObject').onclick=()=>{ObjectLessons.start();close()};$('quickDaily').onclick=()=>DailyLife.cycle();$('quickSeason').onclick=()=>SeasonWorld.cycle();$('quickEarth').onclick=()=>{close();GeoJourney.start()};$('quickCulture49').onclick=()=>{if(DistrictAtlas.active)DistrictAtlas.exit(true);if(TourBus.riding)TourBus.exit(true);PhysicalCulture.visit()};$('quickGrandHall').onclick=()=>{if(DistrictAtlas.active)DistrictAtlas.exit(true);if(TourBus.riding)TourBus.exit(true);Venues.visitGrand()};$('quickLookup').onclick=()=>{close();document.body.classList.remove('hidehud');$('lookupLang').value=({ufa:'ba',kazan:'tt',tahanan:'tl'})[StreetWalk.city];$('findWordHeading').scrollIntoView({block:'start'});$('lookupWord').focus({preventScroll:true})};
 scene.addEventListener('exit-vr',()=>{close();disposeItems()});scene.addEventListener('enter-vr',close);
 return {place,hover,close,toggle,sync,get info(){return{open,side,items:items.length,junction,disposed}}};
})();
