'use strict';
window.PhysicalCulture=(()=>{
 const T=THREE,$=id=>document.getElementById(id),langs={ufa:'ba',kazan:'tt',tahanan:'tl'},manifest=window.PALACE_PHYSICAL_MODELS;
 let outdoorRoot=null,museumRoot=null,rootEntries=[],museum=[],cards=[],choiceCards=[],region='',current=null,quiz=null,progress={},rig=null,venueKey='',last=-1,showOut=null,showMuseum=null;
 const PAGE_SIZE=3;let displayRoot=null,venue=null,legacyVenue=null,makeCard=null,navCards=[],group='All',page=0;
 const filtered=()=>entries().filter(d=>group==='All'||d.type===group),pageCount=()=>Math.max(1,Math.ceil(filtered().length/PAGE_SIZE)),pageEntries=()=>filtered().slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE);
 const meta=id=>manifest.find(m=>m.id===id),lang=()=>langs[region],entries=()=>PALACE_CULTURE[region]||[];
 function element(parent,tag,attrs={}){const e=document.createElement(tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);parent.appendChild(e);return e}
 function makeModel(parent,id,position,yaw=0){const m=meta(id);if(!m)return null;
  const e=element(parent,'a-entity',{position,rotation:{x:0,y:yaw*180/Math.PI,z:0}});
  const rec={id,e,x:position.x,z:position.z,r:m.radius,loaded:false,error:false,meta:m};
  e.addEventListener('model-loaded',()=>{if(e.isConnected){MapSynthMaterials.applyExhibit(e.getObject3D('mesh'));rec.loaded=true;rec.error=false;last=-1}});
  e.addEventListener('model-error',()=>{if(e.isConnected){rec.loaded=false;rec.error=true;last=-1}});
  e.setAttribute('gltf-model','url(physical/'+m.file+')');return rec
 }
 function release(){window.ExhibitInspection?.clear();for(const c of [...cards,...choiceCards,...navCards])c.release();cards=[];choiceCards=[];navCards=[];displayRoot=null;venue=null;legacyVenue=null;makeCard=null;page=0;group='All';outdoorRoot?.remove();museumRoot?.remove();outdoorRoot=museumRoot=null;rootEntries=[];museum=[];quiz=null;current=null;rig=null;venueKey='';last=-1;showOut=showMuseum=null;}
 function distance(p,a,b){let dx=b[0]-a[0],dz=b[1]-a[1],den=dx*dx+dz*dz,t=den?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/den)):0;return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)}
 function spot(data,fn,plot,radius){
  const net=ROAD_NETWORK[region]?.ways||[],route=data.route;const roads=net.filter(w=>RoadNetwork.motorKind(w.kind));const noRoad=(x,z)=>!roads.some(w=>w.points.slice(1).some((b,i)=>distance([x,z],w.points[i],b)<(w.width||5)/2+radius+.35));
  for(let r of [3.5,4.8,6.2,8.0])for(let i=0;i<16;i++){
    const angle=i*Math.PI/8+(plot.i||0)*.41,x=plot.x+r*Math.cos(angle),z=plot.z+r*Math.sin(angle);
    if(!fn(x,z)||rootEntries.some(p=>Math.hypot(p.x-x,p.z-z)<p.r+radius+.6)||data.landmarks.some(v=>Math.hypot(v.spawn[0]-x,v.spawn[1]-z)<radius+2.5)||route.slice(1).some((b,j)=>distance([x,z],route[j],b)<radius+1.0)||!noRoad(x,z))continue;
    if(!Array.from({length:8},(_,j)=>j*Math.PI/4).every(a=>fn(x+Math.cos(a)*radius,z+Math.sin(a)*radius)))continue;
    return {x,y:.04,z,yaw:Math.atan2(plot.x-x,plot.z-z)};
  }
  return null
 }
 function save(){try{localStorage.setItem('palace-v49-cultural-progress',JSON.stringify(progress))}catch(e){}}
 function readProgress(){try{progress=JSON.parse(localStorage.getItem('palace-v49-cultural-progress')||'{}');if(!progress||typeof progress!=='object'||Array.isArray(progress))progress={}}catch{progress={}}}
 function recording(d){return [d.word,...(d.alternates||[])].find(w=>SpeechShelf.exact(lang(),w))||null}
 function hear(){if(!current)return false;const w=recording(current);if(!w){$('culture49Status').textContent='No exact recording is bundled. Use the written word; the source index remains unchanged.';return false}SpeechShelf.playWords([w],lang());return true}
 function choose(d,play=false){if(!d||!entries().some(e=>e.id===d.id))return false;ensurePage(d);window.ExhibitInspection?.select(d.id);current=d;quiz=null;hideChoices();$('culture49Select').value=d.id;$('culture49Title').textContent=d.title;$('culture49Fact').textContent=d.fact;$('culture49Word').textContent=d.word+' = '+d.gloss+(recording(d)?' · recorded':' · text-only; recording not indexed');$('culture49Source').textContent=d.sourceName;$('culture49Source').href=d.source;$('culture49Scenario').textContent=d.scenario;$('culture49Hear').disabled=!recording(d);$('culture49Status').textContent='Explore the object, then try its language scenario.';$('culture49Quiz').textContent='Start language challenge';$('culture49Answers').replaceChildren();if(play)hear();return true}
 function startQuiz(){if(!current)return false;let a=current.choices.map((v,i)=>({v,correct:i===current.correct}));for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}
  quiz={entry:current.id,options:a,wrong:0};let w=recording(current);
  $('culture49Word').textContent=w?'Listen, then find the meaning.':current.word+' · text prompt';
  $('culture49Fact').textContent='';$('culture49Scenario').textContent='Identify the meaning of this local word.';$('culture49Status').textContent=w?'Listen and choose.':'Read the local word and choose.';$('culture49Quiz').textContent='Restart challenge';
  const div=$('culture49Answers');div.replaceChildren();a.forEach((v,i)=>{let b=document.createElement('button');b.textContent=v.v;b.onclick=()=>answer(i);div.appendChild(b)});if(w)hear();for(let i=0;i<choiceCards.length;i++)choiceCards[i].draw(i===0?'Listen / repeat':a[i-1].v,i===0?[w?'Hear the word':current.word]:['Select this answer']);return true
 }
 function answer(i){if(!quiz||!current||!quiz.options[i])return false;let p=progress[current.id]||{attempts:0,correct:0};p.attempts++;if(!quiz.options[i].correct){quiz.wrong++;progress[current.id]=p;save();$('culture49Status').textContent='Not quite. Listen or read again and retry.';if(recording(current))hear();return false}
  p.correct++;progress[current.id]=p;save();const wrong=quiz.wrong;choose(current);$('culture49Status').textContent='Correct! '+(wrong?'Completed after '+wrong+' retry.':'First try.');return true
 }
 function hideChoices(){for(const c of choiceCards){if(c.e.object3D)c.e.object3D.visible=false;c.e.classList.remove('interactable')}}
 function visit(){const key=legacyVenue?.key||venueKey;if(!key)return false;const e=$('venueSelect');if(![...e.options].some(o=>o.value===key))return false;e.value=key;$('venueFind').click();$('culture49Status').textContent='Approach the gallery door and select Enter nearby venue.';return true}
 function setGalleryVenue(v,initial=false){if(!v||!makeCard||!initial&&venueKey===v.key)return;for(const c of navCards)c.release();navCards=[];venue=v;venueKey=v.key;const grand=v.key.endsWith('-3'),navZ=grand?v.iz+1.0:venue.iz-venue.id*.26,spread=grand?2.1:1.05;for(const [dir,title,x] of [[-1,'Previous collection page',venue.ix-spread],[1,'Next collection page',venue.ix+spread]]){const c=makeCard({x,y:1.40,z:navZ},title,['Select to browse'],()=>changePage(dir),'wayMenuCulture50-nav-'+dir);c.e.setAttribute('scale',grand?'0.40 0.40 0.40':'0.30 0.30 0.30');navCards.push(c)}if(!initial){renderPage();if(current)choose(current);else if(pageEntries()[0])choose(pageEntries()[0]);}}
 function build({world,data,city,rig:player,canMove,card}){
  release();region=city;rig=player;readProgress();outdoorRoot=element(world,'a-entity',{id:'physical49-world'});museumRoot=element(world,'a-entity',{id:'physical49-gallery',visible:false});
  const plots=Neighborhood.info.plots.filter(p=>p.i>=0);const request=[['street_lamp_01',0],['painted_wooden_bench',4],['wooden_picnic_table',2]];
  for(const [id,index] of request){let m=meta(id),plot=plots.find(p=>p.i===index)||plots[index%Math.max(1,plots.length)];if(!m||!plot)continue;let p=spot(data,canMove,plot,m.radius+.14);if(!p)continue;const q=makeModel(outdoorRoot,id,p,p.yaw);if(q)rootEntries.push(q)}
  const v=Venues.info.venues.find(v=>v.key.endsWith('-1'));legacyVenue=v||null;makeCard=card;if(v)setGalleryVenue(v,true);
  renderPage(); 
  for(let i=0;i<4;i++){const c=card({x:0,y:0,z:0},'Cultural scenario',['Listen or select'],i===0?hear:()=>answer(i-1),'wayMenuCultureChoice49-'+i);c.e.setAttribute('scale','0.25 0.25 0.25');choiceCards.push(c)}
  hideChoices();
  refreshSelect();const select=$('culture49Select');const selectGroup=$('gallery50Group');selectGroup.replaceChildren();for(const g of ['All',...new Set(entries().map(d=>d.type))]){const o=document.createElement('option');o.value=g;o.textContent=g;selectGroup.append(o)}selectGroup.value=group;selectGroup.onchange=()=>setGroup(selectGroup.value);$('gallery50Prev').onclick=()=>changePage(-1);$('gallery50Next').onclick=()=>changePage(1);
  select.onchange=()=>choose(entries().find(d=>d.id===select.value));$('culture49Visit').onclick=visit;$('culture49Hear').onclick=hear;$('culture49Quiz').onclick=startQuiz;
  const inspect=$('culture49Inspect');if(inspect)inspect.onclick=()=>{window.ExhibitInspection?.togglePad();last=-1};
  $('physical49Enabled').onchange=()=>{last=-1};$('culture49Visit').disabled=!venueKey;choose(entries()[0]);update(player.object3D.position,new T.Vector3(0,0,-1),player.object3D.position)
 }
 function refreshSelect(){const select=$('culture49Select');select.replaceChildren();for(const d of filtered()){const o=document.createElement('option');o.value=d.id;o.textContent=d.type+' · '+d.title;select.append(o)}}
 function pageStatus(){const total=filtered().length;const text=(page+1)+' / '+pageCount()+' · '+total+' exhibits · '+group;$('gallery50Page').textContent=text;$('gallery50Prev').disabled=page===0;$('gallery50Next').disabled=page>=pageCount()-1;for(let i=0;i<navCards.length;i++){const c=navCards[i];c.draw(i===0?'Previous page':'Next page',[text,i===0?(page===0?'First page':'Select to browse'):(page>=pageCount()-1?'Last page':'Select to browse')])}}
 function renderPage(){window.ExhibitInspection?.clear();for(const c of cards)c.release();cards=[];museum=[];displayRoot?.remove();displayRoot=null;quiz=null;hideChoices();
  if(venue&&museumRoot&&makeCard){displayRoot=element(museumRoot,'a-entity',{id:'culture50-active-page'});const list=pageEntries();
   for(let i=0;i<list.length;i++){const d=list[i],m=meta(d.model),v=venue;
    const x=v.ix+(i-(list.length-1)/2)*Math.min(v.key.endsWith('-3')?3.6:2.3,v.iw*.29,(v.iw-1.8)/Math.max(1,list.length-1)),z=v.iz+(v.key.endsWith('-3')?-3.5:v.id*.17),y=m&&(m.meters.height<.6||m.id==='bashkir_quray')?.96:0;
    if(m){if(y)element(displayRoot,'a-box',{position:{x,y:.46,z},width:Math.max(.63,m.meters.width+.14),height:.92,depth:Math.max(.55,m.meters.depth+.12),material:'color:#715946;roughness:.84'});const rec=makeModel(displayRoot,m.id,{x,y,z},Math.PI);if(rec){rec.exhibit=d;museum.push(rec)}}
    const c=makeCard({x,y:m?Math.max(1.58,y+m.meters.height+.29):1.58,z:z-.45},d.title,[d.type,'Select to learn','Select again to practice'],()=>{if(current?.id===d.id&&!quiz)startQuiz();else choose(d,true)},'wayMenuCulture50-'+i);c.e.setAttribute('scale','0.36 0.36 0.36');cards.push(c);
   }
  }
  window.ExhibitInspection?.configure({scene:document.querySelector('a-scene'),rig,items:museum,onSelect:d=>choose(d,true),notify:msg=>{const status=$('culture49InspectStatus');if(status)status.textContent=msg}});last=-1;pageStatus()
 }
 function ensurePage(d){let ix=filtered().findIndex(x=>x.id===d.id),changed=false;if(ix<0){changed=true;group='All';$('gallery50Group').value=group;refreshSelect();ix=filtered().findIndex(x=>x.id===d.id)}const target=Math.floor(ix/PAGE_SIZE);if(changed||target!==page){page=target;renderPage()}}
 function changePage(delta){const n=Math.max(0,Math.min(pageCount()-1,page+Math.sign(delta)));if(n===page)return false;page=n;renderPage();if(pageEntries()[0])choose(pageEntries()[0]);return true}
 function setGroup(g){if(g!=='All'&&!entries().some(d=>d.type===g))return false;group=g;page=0;$('gallery50Group').value=g;refreshSelect();renderPage();if(pageEntries()[0])choose(pageEntries()[0]);return true}
 function blocks(x,z){if(!$('physical49Enabled').checked||$('detailMode').value==='classic'||Venues.inside||CityBlock.inside||!outdoorRoot)return false;
  return rootEntries.some(p=>p.loaded&&Math.hypot(p.x-x,p.z-z)<p.r+.20)}
 function galleryBlocks(x,z){
  if(Venues.inside!==venueKey||!$('venueDetail').checked)return false;
  const state=window.ExhibitInspection?.info;
  return museum.some(m=>m.loaded&&!state?.held.includes(m.id)&&!(state?.ps4Inspection&&state.selected===m.id)&&Math.abs(x-m.x)<Math.max(m.meta.meters.width/2,.315)+.26&&Math.abs(z-m.z)<Math.max(m.meta.meters.depth/2,.275)+.26)
 }
 function update(head,fwd,p){
  if(!rig||!outdoorRoot)return;const dest=Venues.inside?.endsWith('-3')?Venues.info.venues.find(v=>v.key===Venues.inside):legacyVenue;if(dest&&dest.key!==venueKey)setGalleryVenue(dest);const outdoor=$('physical49Enabled').checked&&$('detailMode').value!=='classic'&&!Venues.inside&&!CityBlock.inside;
  const gallery=!!venueKey&&Venues.inside===venueKey&&$('venueDetail').checked;
  const onGround=!(Venues.inside?.endsWith('-3')&&Venues.hallLevel===1);window.ExhibitInspection?.update({gallery:gallery&&onGround,quiz:!!quiz});
  const inspect=$('culture49Inspect');if(inspect&&window.ExhibitInspection){const i=window.ExhibitInspection.info;inspect.disabled=!i.active||!i.selected;const label=i.ps4Inspection?'Return exhibit':'Inspect selected object';if(inspect.textContent!==label)inspect.textContent=label}
  if(outdoor!==showOut){outdoorRoot.setAttribute('visible',outdoor);showOut=outdoor}
  if(gallery!==showMuseum){museumRoot.setAttribute('visible',gallery);showMuseum=gallery}
  for(const c of [...cards,...navCards]){let o=c.e.object3D;if(!o)continue;let show=gallery&&onGround&&Math.hypot(p.x-o.position.x,p.z-o.position.z)<9;o.visible=show;c.e.classList.toggle('interactable',show)}
  if(!gallery&&document.querySelector('a-scene').is('vr-mode')&&quiz){quiz=null;hideChoices()}
  if(quiz&&gallery&&onGround&&document.querySelector('a-scene').is('vr-mode')){let flat=fwd.clone().setY(0);if(flat.lengthSq()<.01)flat.set(0,0,-1);flat.normalize();let right=new T.Vector3(-flat.z,0,flat.x);for(let i=0;i<choiceCards.length;i++){const c=choiceCards[i],o=c.e.object3D;if(!o)continue;let x=i===0?0:(i-2)*.59,y=i===0?.24:-.12;o.position.copy(head.clone().addScaledVector(flat,1.65).addScaledVector(right,x).add(new T.Vector3(0,y,0)));o.lookAt(head);o.visible=true;c.e.classList.add('interactable')}}else hideChoices();
  let t=performance.now();if(t-last>500||last<0){last=t;const ready=[...rootEntries,...museum].filter(a=>a.loaded).length,failed=[...rootEntries,...museum].filter(a=>a.error).length;$('physical49Status').textContent=rootEntries.length+' placed street models · '+ready+' loaded across street/gallery'+(failed?' · '+failed+' failed (original scene retained)':'');$('culture49Progress').textContent=Object.values(progress).reduce((a,p)=>a+(Number(p.correct)||0),0)+' culture challenges completed in this browser';}
 }
 return {build,clear:release,update,blocks,galleryBlocks,visit,choose,hear,startQuiz,answer,changePage,setGroup,get info(){return{region,group,page,pageCount:pageCount(),visibleEntries:pageEntries().map(d=>d.id),street:rootEntries.map(p=>({id:p.id,x:p.x,z:p.z,loaded:p.loaded,error:p.error})),museum:museum.map(p=>({id:p.id,loaded:p.loaded,error:p.error})),venueKey,current:current?.id,quiz:quiz?{entry:quiz.entry,options:quiz.options.map(x=>x.v),wrong:quiz.wrong}:null,progress:{...progress}}}}
})();
