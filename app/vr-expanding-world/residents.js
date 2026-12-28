'use strict';
window.Residents=(()=>{
 const T=THREE,$=id=>document.getElementById(id);let group=null,people=[],rig=null,currentCity='',seen=new Set(),cards=[],stats={};
 const names={
  ufa:['Айгөл','Ринат','Ләйсән','Илдар','Гөлназ','Рамил','Миләүшә','Азат','Гүзәл','Салауат','Зөлфиә','Айнур','Динара','Руслан'],
  kazan:['Алсу','Рөстәм','Гөлнара','Илнур','Лилия','Марат','Резеда','Булат','Айсылу','Искәндәр','Гөлшат','Тимур','Фәридә','Радик'],
  tahanan:['Maria','Gabriel','Isabel','Miguel','Teresa','Rafael','Luz','Andres','Rosa','Jose','Elena','Paolo','Ana','Marco']
 };
 const roles=[
  ['Café owner','woman','apron','Imagine the scent of tea. Name an item at this stop.'],
  ['Baker','man','apron','Picture a warm loaf. Recall the word at this stop.'],
  ['Female teacher','woman','book','Welcome to class. Read the word, then say it aloud.'],
  ['Male teacher','man','book','Let us practice recall. Can you remember the meaning?'],
  ['Market vendor','woman','basket','You are shopping. Practice identifying what you see.'],
  ['Craftsperson','man','tool','Imagine making something by hand; attach the word to it.'],
  ['Transit attendant','woman','badge','Picture asking for directions in the local language.'],
  ['Bus driver','man','badge','Imagine the next stop; remember its words.'],
  ['Gardener','woman','garden','Picture a plant here, and recall the vocabulary.'],
  ['Botanist','man','book','Observe your surroundings and associate the word with a detail.'],
  ['Nurse','woman','badge','Picture a helpful conversation; rehearse the word.'],
  ['Doctor','man','badge','Speak slowly and clearly; repeat the two words.'],
  ['Librarian','woman','book','Imagine this word written on the first page of a book.'],
  ['Musician','man','music','Think of a rhythm of speech; say the word from memory.']
 ];
 const greetings={ufa:'Һаумыһығыҙ!',kazan:'Исәнмесез!',tahanan:'Kumusta po!'};
 const clothes=['#7e4c50','#577a6d','#456a7a','#534e76','#b1824c','#6b705c','#ab7466','#3f586f','#657e4d','#8a7868','#8ba6a0','#c8c6b6','#8a5872','#636e7a'];
 const skins=['#bd8a66','#d1a485','#a87952','#e0b396','#b6815e','#dbad83'];const hairs=['#46332c','#382c28','#684d3c','#302b2a','#5e4939','#493c36'];
 function clear(){group?.removeFromParent();group=null;people=[];cards=[];stats={};}
 function blocks(x,z){if(!group?.visible)return false;return people.some(p=>Math.hypot(x-p.x,z-p.z)<.36);}
 function refresh(){const all=people.filter(p=>seen.has(p.key)).length;$('peopleCount').textContent=all+' / '+people.length+' residents met here. All characters are fictional adults.';}
 function talk(p){if(!$('peopleMode').checked)return false;const pos=rig.object3D.position,d=Math.hypot(pos.x-p.x,pos.z-p.z);
  if(d>5.5){$('peopleStatus').textContent='Walk closer to '+p.name+' (within 5 m).';p.panel.draw(p.name,[p.role,'Walk a little closer']);return false;}
  const role=/teacher|librarian/i.test(p.role)?'teacher':/market/i.test(p.role)?'shopkeeper':/caf|baker/i.test(p.role)?'host':/transit|bus/i.test(p.role)?'driver':'guide';
  if(p.step===0){p.step=1;seen.add(p.key);try{localStorage.setItem('v31-resident-meetings',JSON.stringify([...seen]));}catch(e){}const take=LivingDialogue.resident(currentCity,'guide','welcome',castVoice(p.role,p.gender));p.panel.draw(p.name,[take?.line||greetings[currentCity],take?.english||p.role,'Select for conversation']);$('peopleStatus').textContent=p.name+': '+(take?.line||greetings[currentCity]);SensoryTrail.pulse('action');refresh();}
  else if(p.step===1){p.step=2;const intent=({teacher:'repeat_word',shopkeeper:'shop_help',host:'offer_tea',driver:'board',guide:'culture'})[role];const take=LivingDialogue.resident(currentCity,role,intent,castVoice(p.role,p.gender));p.panel.draw(p.name,[take?.line||p.prompt,take?.english||'', 'Select to practice words']);$('peopleStatus').textContent=p.name+': '+(take?.line||p.prompt);}
  else if(p.step===2){p.step=3;LivingDialogue.close();const w=p.words.slice(0,2).map(x=>x.word+' = '+x.gloss);p.panel.draw(p.name,w);
   SpeechShelf.autoWords(p.words.slice(0,2),undefined,castVoice(p.role,p.gender));
   $('peopleStatus').textContent=p.name+': '+p.prompt+' '+w.join(' | ');}
  else{p.step=0;LivingDialogue.close();p.panel.draw(p.name,[SignLanguage.role(currentCity,p.role),p.role,'Select to greet']);$('peopleStatus').textContent='Practice complete. Meet another resident!';}
  return true;
 }
 function viewAngle(x,z,base,fn){
  for(const offset of [0,.52,-.52,1.05,-1.05,Math.PI/2,-Math.PI/2,Math.PI]){
   const a=base+offset;if([.65,1.15,1.75,2.3,2.75].every(t=>fn(x+Math.sin(a)*t,z+Math.cos(a)*t)))return a
  }return base
 }
 function visitOutfit(key){
  const p=people.find(v=>v.key===key);if(!p||!rig||!$('peopleMode').checked)return false;
  if(Venues.inside)Venues.leave(false);if(CityBlock.inside)CityBlock.leave();
  for(const delta of [0,.35,-.35,.70,-.70,1.1,-1.1,Math.PI])for(const dist of [2.5,2.1,2.9,1.6]){
   const a=p.yaw+delta,x=p.x+Math.sin(a)*dist,z=p.z+Math.cos(a)*dist;
   if(![.65,1.1,dist].every(t=>StreetWalk.canMove(p.x+Math.sin(a)*t,p.z+Math.cos(a)*t)))continue;
   StreetWalk.setTarget(p.locus,false);rig.setAttribute('position',{x,y:rig.object3D.position.y,z});rig.setAttribute('rotation',{x:0,y:a*180/Math.PI,z:0});$('peopleStatus').textContent=p.name+' | '+p.wardrobe.label+'. Select the resident card to greet and learn.';return true
  }
  $('peopleStatus').textContent='Use Go to their locus and approach from the sidewalk.';return false
 }
 function build({world,data,built,canMove,city,card,rig:player}){
  clear();rig=player;currentCity=city;try{seen=new Set(JSON.parse(localStorage.getItem('v31-resident-meetings')||'[]'));}catch(e){seen=new Set()}
  group=new T.Group();group.name='Fictional adult neighborhood residents';world.object3D.add(group);stats={instances:0,batches:0};
  const geos={box:new T.BoxGeometry(),sphere:new T.SphereGeometry(.5,10,8),cyl:new T.CylinderGeometry(.48,.5,1,9),skirt:new T.CylinderGeometry(.29,.5,1,12)};
  built.push(...Object.values(geos));const mat=new T.MeshBasicMaterial({color:'#ffffff',toneMapped:false});built.push(mat);const fabric=MapSynthMaterials.enabled?MapSynthMaterials.make('cloth_neutral',{repeat:[4,4],strength:.23}):null;if(fabric)built.push(fabric);const hide=fabric?MapSynthMaterials.make('leather_neutral',{repeat:[3,3],strength:.23}):null,velvet=fabric?MapSynthMaterials.make('velvet_neutral',{repeat:[3,3],strength:.18}):null;if(hide)built.push(hide,velvet);
  const bin=new Map();
  function piece(type,col,p,x,y,z,w,h,d,rz=0){const kind=MapSynthMaterials.garment(p.wardrobe,col,y),key=type+'|'+(kind||'flat');let b=bin.get(key);if(!b){b=[];bin.set(key,b)}const c=Math.cos(p.yaw),s=Math.sin(p.yaw),o=new T.Object3D();o.position.set(p.x+c*x+s*z,y,p.z-s*x+c*z);o.rotation.order='YXZ';o.rotation.y=p.yaw;o.rotation.z=rz;o.scale.set(w,h,d);o.updateMatrix();b.push({m:o.matrix.clone(),c:new T.Color(col)});stats.instances++;}
  function model(p,i){
   const S=(...a)=>piece('sphere',...a),B=(...a)=>piece('box',...a),C=(...a)=>piece('cyl',...a);const skin=skins[i%skins.length],hair=hairs[(i+2)%hairs.length],shirt=p.wardrobe.color,pants=p.wardrobe.leg,shoe=p.wardrobe.shoe,h=1.68+(i%4)*.035;
   for(const a of [-1,1]){C(pants,p,a*.105,.43,0,.13,.77,.14);B(shoe,p,a*.105,.07,.055,.18,.14,.31);}
   C(shirt,p,0,1.01,0,.38,.56,.29);S(shirt,p,0,1.23,0,.43,.25,.30);B(pants,p,0,.77,0,.34,.21,.25);
   for(const a of [-1,1]){C(shirt,p,a*.245,1.12,0,.125,.37,.135,-a*.18);C(skin,p,a*.28,.86,.04,.105,.28,.115,-a*.09);S(skin,p,a*.29,.70,.05,.12,.14,.10);}
   C(skin,p,0,1.36,0,.14,.14,.14);S(skin,p,0,h-.18,.012,.24,.31,.25);S(hair,p,0,h-.065,-.028,.255,.17,.26);
   if(p.gender==='woman'){S(hair,p,0,h-.24,-.091,.25,.32,.13);if(i%2===0)S(hair,p,0,h-.075,-.16,.15,.15,.15);}
   for(const a of [-1,1]){S('#292b2c',p,a*.051,h-.15,.129,.023,.024,.016);S(skin,p,a*.122,h-.19,.005,.045,.072,.052);}
   S(skin,p,0,h-.20,.146,.036,.043,.037);B('#8a584e',p,0,h-.255,.127,.068,.014,.013);
   // Occupational accessories, all original, simplified and readable.
   if(p.accessory==='apron'){}
   else if(p.accessory==='book'){B('#c9a06c',p,.27,.93,.154,.24,.29,.085);B('#e8d7b4',p,.27,.93,.205,.19,.25,.022);}
   else if(p.accessory==='basket'){B('#a78952',p,.36,.67,.09,.26,.24,.20);B('#e7c28b',p,.36,.81,.09,.21,.04,.14);}
   else if(p.accessory==='tool'){B('#b1b7b9',p,.33,.74,.08,.07,.28,.06);B('#896e4d',p,.33,.64,.08,.09,.15,.08);}
   else if(p.accessory==='badge'){B('#e0d7ba',p,-.11,1.20,.171,.10,.075,.025);}
   else if(p.accessory==='garden'){B('#7c5b3d',p,.32,.86,.09,.08,.35,.09);S('#739b62',p,.32,1.06,.09,.30,.26,.30);}
   else if(p.accessory==='music'){B('#b2844f',p,.32,.85,.13,.27,.36,.14);B('#e9d7bd',p,.32,.85,.212,.19,.24,.025);}
   // A small contrasting role badge on shoulder, not a decal touching another surface.
   NPCWardrobe.decorate((t,c,x,y,z,w,h,d,rz=0)=>piece(t,c,p,x,y,z,w,h,d,rz),p.wardrobe,h-.02);
  }
  const plots=Neighborhood.info.plots.filter(p=>p.i>=0);
  for(let i=0;i<14;i++){
   const locus=Math.floor(i/2),lm=data.landmarks[locus],plot=plots.find(p=>p.i===locus)||{x:lm.point[0]+6,z:lm.point[1]+6};const f=roles[i];let candidate;
   outer:for(const r of ([4,5,13].includes(i)?[5.5,7,8.5,4.5,3.3,2.3]:[2.3,3.3,4.5,5.5,7]))for(let a=0;a<12;a++){const angle=(a+i*5)*Math.PI/6;const x=plot.x+Math.cos(angle)*r,z=plot.z+Math.sin(angle)*r;if(canMove(x,z)&&!people.some(p=>Math.hypot(x-p.x,z-p.z)<1.9)&&!data.landmarks.some(v=>Math.hypot(x-v.spawn[0],z-v.spawn[1])<1.8||Math.hypot(x-v.point[0],z-v.point[1])<1.3)){candidate={x,z};break outer;}}
   if(!candidate)continue;const {x,z}=candidate,yaw=viewAngle(x,z,[4,5,13].includes(i)?Math.atan2(x-plot.x,z-plot.z):Math.atan2(lm.point[0]-x,lm.point[1]-z),canMove);
   const p={key:city+'-'+i,name:names[city][i],role:f[0],gender:f[1],accessory:f[2],prompt:f[3],locus,x,z,yaw,words:lm.words,step:0};p.wardrobe=NPCWardrobe.record(p.key,NPCWardrobe.profile(city,p.role,i,p.gender));people.push(p);model(p,i);
   p.panel=card({x,y:2.20,z},p.name,[SignLanguage.role(city,p.role),p.wardrobe.label,'Select to greet'],()=>talk(p),'resident-'+i);p.panel.e.setAttribute('scale','0.53 0.53 0.53');cards.push(p.panel);
  }
  for(const [key,items] of bin){const [type,kind]=key.split('|');const mesh=new T.InstancedMesh(geos[type],kind==='cloth_neutral'?fabric:kind==='leather_neutral'?hide:kind==='velvet_neutral'?velvet:mat,items.length);items.forEach((v,i)=>{mesh.setMatrixAt(i,v.m);mesh.setColorAt(i,v.c)});mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();group.add(mesh);stats.batches++;}
  const s=$('peopleSelect');s.replaceChildren();for(const p of people){const o=document.createElement('option');o.value=p.key;o.textContent=p.name+' · '+p.role+' · '+p.wardrobe.label;s.appendChild(o);}
  $('peopleVisit').onclick=()=>{const p=people.find(p=>p.key===s.value);if(p){StreetWalk.setTarget(p.locus,true);$('peopleStatus').textContent='Look for '+p.name+' near the neighborhood exhibit. Outfit: '+p.wardrobe.label+'.';}};
  $('peopleOutfit').onclick=()=>visitOutfit(s.value);
  $('peopleTalk').onclick=()=>{const pos=rig.object3D.position,p=[...people].sort((a,b)=>Math.hypot(a.x-pos.x,a.z-pos.z)-Math.hypot(b.x-pos.x,b.z-pos.z))[0];if(p)talk(p);};
  refresh();tick(rig.object3D.position);
 }
 function tick(head){if(!group)return;const show=$('peopleMode').checked;group.visible=show;const scenic=SensoryTrail.info.scenic;for(const p of people){const e=p.panel.e;if(e?.object3D)e.object3D.visible=show&&!scenic&&Math.hypot(head.x-p.x,head.z-p.z)<28;}}
 return {build,clear,tick,blocks,visitOutfit,talkByKey:key=>{const p=people.find(p=>p.key===key);return p?talk(p):false;},get info(){return {...stats,count:people.length,met:people.filter(p=>seen.has(p.key)).length,people:people.map(p=>({key:p.key,name:p.name,role:p.role,locus:p.locus,x:p.x,z:p.z,step:p.step,words:p.words,wardrobe:p.wardrobe,yaw:p.yaw}))}}};
})();
