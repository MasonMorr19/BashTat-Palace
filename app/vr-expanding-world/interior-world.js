'use strict';
window.InteriorWorld=(()=>{
 const $=id=>document.getElementById(id);let rooms=[],region='',rig=null,inside=null,nearest=null,entered=new Set(),interactions=new Set(),dirty=true,ctx=null,master=null,panner=null,roomSource=null,roomGain=null,envSource=null,envGain=null,envPan=null,envFilter=null,noise=null,soundOn=false,previous=null,stepDistance=0,lastHead=null,lastRoom=null;
 try{let s=JSON.parse(localStorage.getItem('sensory-rooms-v28')||'{}');entered=new Set(s.entered||[]);interactions=new Set(s.interactions||[]);}catch(e){}
 function save(){try{localStorage.setItem('sensory-rooms-v28',JSON.stringify({entered:[...entered],interactions:[...interactions]}))}catch(e){}}
 function local(r,x,z){let dx=x-r.x,dz=z-r.z;return {x:Math.cos(r.yaw)*dx-Math.sin(r.yaw)*dz,z:Math.sin(r.yaw)*dx+Math.cos(r.yaw)*dz}}
 function worldPoint(r,x,z,y=0){return {x:r.x+Math.cos(r.yaw)*x+Math.sin(r.yaw)*z,y,z:r.z-Math.sin(r.yaw)*x+Math.cos(r.yaw)*z}}
 function blocks(x,z){for(const r of rooms){let p=local(r,x,z);for(const b of r.colliders)if(Math.abs(p.x-b.x)<b.w/2+.24&&Math.abs(p.z-b.z)<b.d/2+.24)return true;}return false;}
 function roomType(e,city){const x=e.title.toLowerCase();if(x.includes('gallery')||x.includes('museum')||x.includes('square'))return 'gallery';if(x.includes('café')||x.includes('cafe')||x.includes('kitchen')||x.includes('courtyard'))return 'cafe';if(x.includes('apartment')||x.includes('lookout')||x.includes('hearth')||x.includes('retreat'))return 'home';return null;}
 function build({entity,card,canMove,built,world,data,city,experiences,rig:rg}){
  region=city;rig=rg;
  const types=city==='tahanan'?[[0,'home'],[3,'gallery'],[4,'cafe']]:city==='ufa'?[[1,'cafe'],[2,'gallery'],[6,'home']]:[[1,'cafe'],[2,'gallery'],[6,'home']];
  const T=THREE,loader=new T.TextureLoader(),mats=new Map(),geo={box:new T.BoxGeometry(),sphere:new T.SphereGeometry(1,12,9),cone:new T.ConeGeometry(.5,1,12),cyl:new T.CylinderGeometry(.5,.5,1,12),plane:new T.PlaneGeometry(1,1)};
  built.push(...Object.values(geo));
  function mat(key,color,path=null,repeat=1,emissive=null){
   if(mats.has(key))return mats.get(key);
   let tex=null;if(path){tex=loader.load(path);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(repeat,repeat);built.push(tex);}
   const m=new T.MeshStandardMaterial({color,map:tex,roughness:key==='metal'?.42:.85,metalness:key==='metal'?.23:0,emissive:emissive||'#000000',emissiveIntensity:emissive?.4:0});mats.set(key,m);built.push(m);return m;
  }
  const oak=mat('oak','#ffffff','materials/oak.jpg',3),walnut=mat('walnut','#ffffff','materials/walnut.jpg',2),plaster=mat('plaster','#eee7d7','materials/plaster.jpg',2),fabric=mat('fabric','#9b5c48','materials/fabric.jpg',1),creamFabric=mat('creamFabric','#c4af86','materials/fabric.jpg',2),metal=mat('metal','#9d9d99','materials/metal.jpg',1),dark=mat('dark','#453e38'),cream=mat('cream','#f1e7ca'),blue=mat('glass','#729eba',null,1,'#3b5f83'),tea=mat('tea','#a96537'),green=mat('green','#507e54'),gold=mat('lamp','#f3d28b',null,1,'#ffb54e'),frame=mat('frame','#775740');
  const artPath='materials/'+(city==='ufa'?'ufa-landscape.jpg':city==='kazan'?'kazan-landscape.jpg':'earth.jpg');
  const art=mat('art','#ffffff',artPath);
  // Textile design is authored procedurally, layered over the existing photographic fabric.
  const rugCanvas=document.createElement('canvas');rugCanvas.width=512;rugCanvas.height=384;const g2=rugCanvas.getContext('2d');g2.fillStyle='#7a493b';g2.fillRect(0,0,512,384);
  for(let j=0;j<3;j++){g2.strokeStyle=['#d9b181','#405b56','#e3c794'][j];g2.lineWidth=10;g2.strokeRect(12+j*15,12+j*15,488-j*30,360-j*30)}
  for(let x=92;x<470;x+=82)for(let y=82;y<330;y+=75){g2.save();g2.translate(x,y);g2.rotate(Math.PI/4);g2.fillStyle=(x+y)%3===0?'#d1ae70':'#446259';g2.fillRect(-19,-19,38,38);g2.fillStyle='#e2c999';g2.fillRect(-6,-6,12,12);g2.restore();}
  const rugTex=new T.CanvasTexture(rugCanvas);rugTex.colorSpace=T.SRGBColorSpace;built.push(rugTex);const rugMat=MapSynthMaterials.enabled&&city!=='tahanan'?MapSynthMaterials.make(city==='ufa'?'carpet_star':'carpet_medallion',{strength:.35}):new T.MeshStandardMaterial({map:rugTex,roughness:1});if(MapSynthMaterials.enabled&&city==='tahanan'){const weave=MapSynthMaterials.maps('herringbone',[12,9]);rugMat.normalMap=weave.normal;rugMat.roughnessMap=weave.roughness;rugMat.normalScale.set(.30,.30);rugMat.userData.mapsynth='herringbone';}built.push(rugMat);
  function msh(parent,type,m,x,y,z,w,h,d){const v=new T.Mesh(geo[type],m);v.position.set(x,y,z);v.scale.set(w,h,d);parent.add(v);return v;}
  const box=(g,m,x,y,z,w,h,d)=>msh(g,'box',m,x,y,z,w,h,d),orb=(g,m,x,y,z,w,h,d)=>msh(g,'sphere',m,x,y,z,w,h,d),cyl=(g,m,x,y,z,w,h,d)=>msh(g,'cyl',m,x,y,z,w,h,d),cone=(g,m,x,y,z,w,h,d)=>msh(g,'cone',m,x,y,z,w,h,d);
  function bounds(r,x,z,w,d){r.colliders.push({x,z,w,d})}
  function safe(r){for(const x of [-3.9,-2,0,2,3.9])for(const z of [-3.65,-1.8,0,1.8,3.65,4.8]){const p=worldPoint(r,x,z);if(!canMove(p.x,p.z))return false;}
   const routeD=Math.min(...data.route.map(q=>Math.hypot(r.x-q[0],r.z-q[1])));if(routeD<10||experiences.some(e=>Math.hypot(r.x-e.pos.x,r.z-e.pos.z)<7.3)||rooms.some(v=>Math.hypot(r.x-v.x,r.z-v.z)<11))return false;return true;
  }
  function find(i,type){const lm=data.landmarks[i],p=lm.point,e=experiences.find(e=>e.landmark===i),dx=lm.look[0]-lm.spawn[0],dz=lm.look[1]-lm.spawn[1],l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l,nx=-uz,nz=ux;
   let order=[1,-1];if(e&&(e.pos.x-p[0])*nx+(e.pos.z-p[1])*nz<0)order=[-1,1];
   for(let radius of [14,18,22,27,32,40])for(let side of order)for(let forward of [1,6,-6,12,-12]){
    const x=p[0]+nx*radius*side+ux*forward,z=p[1]+nz*radius*side+uz*forward,yaw=Math.atan2(p[0]-x,p[1]-z);
    let r={id:city+'-'+i+'-'+type,type,i,x,z,yaw,colliders:[],title:(city==='tahanan'&&type==='home'?'Tahanan hearth':type==='home'?'Furnished home':type==='cafe'?'Walk-in tea café':'Walk-in gallery'),lamp:null,entry:null,exit:null,action:null};if(safe(r))return r;
   }return null;
  }
  function frameArt(g,x,y,z,w,h){box(g,frame,x,y,z-.025,w+.18,h+.18,.12);const o=msh(g,'plane',art,x,y,z+.044,w,h,1);return o;}
  function table(g,r,x,z,w=.95,d=.72){box(g,walnut,x,.74,z,w,.12,d);for(let a of [-1,1])for(let b of [-1,1])box(g,dark,x+a*(w/2-.1),.36,z+b*(d/2-.1),.09,.72,.09);bounds(r,x,z,w,d);}
  function cup(g,x,y,z){cyl(g,cream,x,y,z,.17,.19,.17);cyl(g,tea,x,y+.1,z,.139,.013,.139);orb(g,cream,x+.1,y,z,.06,.055,.04);}
  function chair(g,r,x,z){box(g,walnut,x,.43,z,.46,.09,.45);box(g,creamFabric,x,.5,z,.44,.065,.43);box(g,walnut,x,.71,z-.19,.46,.47,.06);for(let a of [-.17,.17])for(let b of [-.16,.16])box(g,dark,x+a,.21,z+b,.055,.43,.055);bounds(r,x,z,.48,.48);}
  function plant(g,x,z){cyl(g,walnut,x,.24,z,.48,.48,.48);cyl(g,dark,x,.53,z,.37,.09,.37);for(let i=0;i<7;i++){let a=i*Math.PI*2/7;orb(g,green,x+Math.cos(a)*.18,.71+((i%3)*.09),z+Math.sin(a)*.18,.19,.27,.09);}}
  for(const [i,type] of types){
   const r=find(i,type);if(!r)continue;rooms.push(r);
   const holder=entity('a-entity',{id:'room-'+i,position:{x:r.x,y:0,z:r.z},rotation:{x:0,y:r.yaw*180/Math.PI,z:0}});const group=new T.Group();holder.setObject3D('mesh',group);
   // The exterior shell has a real open doorway, with ordinary walls and furniture collision.
   box(group,oak,0,.035,0,7.2,.07,6.4);box(group,plaster,0,1.55,-3.18,7.2,3.1,.16);bounds(r,0,-3.18,7.2,.16);
   for(let side of [-1,1]){box(group,plaster,side*3.53,1.55,0,.16,3.1,6.4);bounds(r,side*3.53,0,.16,6.4);box(group,plaster,side*2.37,1.55,3.18,2.39,3.1,.16);bounds(r,side*2.37,3.18,2.39,.16);box(group,walnut,side*.93,1.13,3.23,.14,2.26,.22);}
   box(group,plaster,0,2.76,3.18,1.86,.68,.16);box(group,walnut,0,2.26,3.23,2.02,.12,.22);box(group,walnut,0,3.14,0,7.5,.15,6.72);box(group,cream,0,3.05,0,7.2,.10,6.42);
   // Trim, real floor materials, sconces and a photographic sky window.
   for(const x of [-3.42,3.42]){box(group,walnut,x,.13,0,.09,.22,6.22);box(group,walnut,x,2.9,0,.10,.15,6.2);}
   box(group,walnut,0,.13,-3.04,7.1,.22,.11);
   box(group,blue,0,1.8,-3.06,2.1,1.13,.05);for(let x of [-1.08,0,1.08])box(group,walnut,x,1.8,-3.0,.065,1.2,.08);for(let y of [1.2,1.8,2.4])box(group,walnut,0,y,-3,2.23,.065,.08);
   for(let x of [-1.32,1.32]){for(let k=0;k<5;k++)box(group,creamFabric,x+k*.045-.1,1.8,-2.93,.052,1.42,.10);}
   frameArt(group,2.06,1.78,-2.99,1.27,.91);
   let rug=msh(group,'plane',rugMat,0,.081,.05,2.55,1.92,1);rug.rotation.x=-Math.PI/2;
   r.lamp=orb(group,gold,0,2.77,0,.27,.15,.27);cyl(group,metal,0,2.96,0,.05,.23,.05);
   plant(group,2.9,-2.46);
   // Leave a central 2m aisle and doorway clear.
   if(type==='cafe'){
    box(group,walnut,-2.45,.63,-1.85,1.5,1.15,1.62);bounds(r,-2.45,-1.85,1.5,1.62);
    box(group,cream,-2.45,1.26,-1.85,1.58,.12,1.72);for(let k=0;k<3;k++)cup(group,-2.68+k*.24,1.42,-1.95);
    cyl(group,metal,-2.16,1.61,-1.45,.29,.53,.29);cone(group,metal,-2.16,1.89,-1.45,.34,.17,.34);
    for(let z of [-1.38,1.28]){table(group,r,2.06,z,1.1,.86);cup(group,2.05,.92,z);cyl(group,cream,2.35,.825,z,.33,.035,.33);chair(group,r,2.06,z-.82);}
    box(group,frame,-3.39,1.91,0,.14,.62,1.25);
   }else if(type==='home'){
    box(group,walnut,-2.1,.42,-1.45,1.8,.78,1.75);box(group,creamFabric,-2.1,.85,-1.45,1.82,.18,1.77);box(group,fabric,-2.1,1.09,-2.26,1.86,.6,.23);for(let x of [-2.65,-1.65])box(group,creamFabric,x,.99,-1.95,.54,.19,.54);bounds(r,-2.1,-1.45,1.8,1.75);
    table(group,r,2.17,-1.8,1.65,.83);box(group,metal,2.17,.83,-1.85,1.4,.09,.67);for(let i=0;i<12;i++)box(group,i%3===0?dark:cream,1.55+i*.107,.894,-1.85,.086,.045,.41);chair(group,r,2.16,-.86);
    box(group,walnut,2.8,.62,1.4,.65,1.23,1.1);bounds(r,2.8,1.4,.65,1.1);orb(group,gold,2.8,1.52,1.4,.15,.23,.15);SensoryTrail.addScreen(group,built);
   }else{
    for(let z of [-1.75,.75]){box(group,walnut,-2.18,.56,z,1.24,1.12,1.02);bounds(r,-2.18,z,1.24,1.02);box(group,cream,-2.18,1.13,z,1.28,.07,1.06);cyl(group,tea,-2.18,1.4,z,.31,.48,.31);cyl(group,gold,-2.18,1.66,z,.34,.10,.34);}
    box(group,walnut,2.33,.45,-.9,1.3,.12,.56);for(const x of [1.88,2.78])box(group,dark,x,.23,-.9,.09,.44,.48);bounds(r,2.33,-.9,1.3,.56);
    frameArt(group,-2.07,1.78,-2.98,1.27,.91);
   }
   StaticMerge.bake(group,{keep:[r.lamp],built});
   const entryPos=worldPoint(r,1.38,4.1,1.62),exitPos=worldPoint(r,-1.32,2.4,1.58),actionPos=worldPoint(r,0,-1.75,1.42),soundPos=worldPoint(r,1.6,-.65,1.72);
   r.entry=card(entryPos,r.title,['Open doorway','Select to step inside','Or walk through'],()=>enter(r),'interiorDoor'+i);
   r.exit=card(exitPos,'Return outside',['Same city and VR session','Select to step out'],()=>leave(r),'interiorExit'+i);
   r.action=card(actionPos,type==='cafe'?'Prepare tea':type==='home'?'Room lamp':'Gallery exhibit',[type==='gallery'?'View original study art':'Select to interact','Local room passport'],()=>action(r),'interiorAction'+i);
   r.sound=card(soundPos,'Spatial sound',[soundOn?'Enabled':'Enable local sounds','Independent of music'],toggleSound,'interiorSound'+i);
   if(type==='home'){const tvPos=worldPoint(r,2.35,0,1.45);r.videoCard=card(tvPos,'Personal cinema',['Choose local video before VR','Select to play/pause'],()=>SensoryTrail.toggleVideo(),'videoScreen'+i);r.videoCard.e.setAttribute('scale','0.56 0.56 0.56');}for(const c of [r.entry,r.exit,r.action,r.sound])c.e.setAttribute('scale','0.6 0.6 0.6');
  }
  dirty=true;update();
 }
 function enter(r){if(!r||!rig)return false;let p=rig.object3D.position;if(Math.hypot(p.x-r.x,p.z-r.z)>9){$('interiorStatus').textContent='Walk closer to the doorway first.';return false;}const v=worldPoint(r,0,2.45,rig.object3D.position.y);if(blocks(v.x,v.z))return false;rig.setAttribute('position',v);rig.setAttribute('rotation',{x:0,y:r.yaw*180/Math.PI,z:0});entered.add(r.id);inside=r;SensoryTrail.pulse('door');save();dirty=true;update();return true;}
 function leave(r=inside){if(!r||!rig)return false;const v=worldPoint(r,0,4.7,rig.object3D.position.y);if(blocks(v.x,v.z))return false;rig.setAttribute('position',v);rig.setAttribute('rotation',{x:0,y:(r.yaw+Math.PI)*180/Math.PI,z:0});inside=null;dirty=true;update();return true;}
 function action(r){if(!r||inside!==r){$('interiorStatus').textContent='Step into the room to interact.';return false;}interactions.add(r.id);SensoryTrail.pulse('action');save();if(r.type==='home'){r.lamp.visible=!r.lamp.visible;r.action.draw('Room lamp',[r.lamp.visible?'Light on':'Light off','Select again']);}else r.action.draw(r.type==='cafe'?'Tea is ready':'Gallery exhibit',['Memory added to room passport','Select again anytime']);if(soundOn)sfx('clink',worldPoint(r,0,-.8,1));SceneSound.cue(r.type);dirty=true;update();return true;}
 function update(){if(!dirty)return;dirty=false;$('interiorStatus').textContent=inside?'Inside '+inside.title:nearest?nearest.title+' nearby. Walk through the doorway or select Enter.':'Walk toward a room doorway on the route.';$('enterRoom').disabled=!nearest||!!inside;$('exitRoom').disabled=!inside;$('roomAction').disabled=!inside;$('roomCount').textContent=entered.size+' / 9 rooms visited • '+interactions.size+' / 9 room interactions';}
 $('enterRoom').onclick=()=>enter(nearest);$('exitRoom').onclick=()=>leave();$('roomAction').onclick=()=>action(inside);
 function position(node,p){if(node.positionX){node.positionX.value=p.x;node.positionY.value=p.y;node.positionZ.value=p.z;}else node.setPosition(p.x,p.y,p.z);}
 function initAudio(){
  if(ctx)return;ctx=new (window.AudioContext||window.webkitAudioContext)();master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);
  const len=ctx.sampleRate*2;noise=ctx.createBuffer(1,len,ctx.sampleRate);const a=noise.getChannelData(0);let seed=28461;for(let i=0;i<len;i++){seed=(seed*16807)%2147483647;a[i]=(seed/2147483647*2-1)*.55;}
  panner=ctx.createPanner();panner.panningModel='HRTF';panner.distanceModel='inverse';panner.refDistance=1.4;panner.maxDistance=17;panner.rolloffFactor=1.8;
  roomSource=ctx.createBufferSource();roomSource.buffer=noise;roomSource.loop=true;const f=ctx.createBiquadFilter();f.type='bandpass';f.frequency.value=330;f.Q.value=.5;roomGain=ctx.createGain();roomGain.gain.value=0;roomSource.connect(f).connect(roomGain).connect(panner).connect(master);roomSource.start();envPan=ctx.createPanner();envPan.panningModel='HRTF';envPan.distanceModel='inverse';envPan.refDistance=2;envPan.maxDistance=28;envPan.rolloffFactor=1.3;envSource=ctx.createBufferSource();envSource.buffer=noise;envSource.loop=true;envFilter=ctx.createBiquadFilter();envFilter.type='bandpass';envFilter.frequency.value=780;envFilter.Q.value=.45;envGain=ctx.createGain();envGain.gain.value=0;envSource.connect(envFilter).connect(envGain).connect(envPan).connect(master);envSource.start();
 }
 async function toggleSound(){try{initAudio();soundOn=!soundOn;if(soundOn)await ctx.resume();master.gain.setTargetAtTime(soundOn?Number($('spatialVolume').value)/100*.48:0,ctx.currentTime,.1);$('spatialSound').textContent=soundOn?'Mute spatial sound':'Enable spatial sound';for(const r of rooms)r.sound?.draw('Spatial sound',[soundOn?'Enabled':'Enable local sounds','Independent of music']);}catch(e){soundOn=false;$('spatialSound').textContent='Sound unavailable';}}
 $('spatialSound').onclick=toggleSound;$('spatialVolume').oninput=()=>{if(ctx&&soundOn)master.gain.setTargetAtTime(Number($('spatialVolume').value)/100*.48,ctx.currentTime,.1);};
 function sfx(kind,p){
  if(!ctx||!soundOn||ctx.state!=='running')return;const now=ctx.currentTime,g=ctx.createGain(),pn=ctx.createPanner();pn.panningModel='equalpower';pn.distanceModel='inverse';pn.refDistance=1.3;pn.maxDistance=13;pn.rolloffFactor=1.2;position(pn,p);g.connect(pn).connect(master);
  if(kind==='clink'){const o=ctx.createOscillator();o.type='sine';o.frequency.setValueAtTime(1230,now);o.frequency.exponentialRampToValueAtTime(810,now+.1);g.gain.setValueAtTime(.09,now);g.gain.exponentialRampToValueAtTime(.001,now+.22);o.connect(g);o.start();o.stop(now+.23);o.onended=()=>{try{pn.disconnect();g.disconnect()}catch{}};}
  else{let b=ctx.createBufferSource(),f=ctx.createBiquadFilter();b.buffer=noise;f.type='lowpass';f.frequency.value=inside?750:520;g.gain.setValueAtTime(.001,now);g.gain.linearRampToValueAtTime(.16,now+.02);g.gain.exponentialRampToValueAtTime(.002,now+.13);b.connect(f).connect(g);b.start(now,Math.random(),.15);b.onended=()=>{try{pn.disconnect();g.disconnect()}catch{}};}
 }
 function tick(p,head,fwd,dt){
  lastHead=head;let was=inside,next=null,best=null,d=9;for(const r of rooms){const a=local(r,p.x,p.z);if(Math.abs(a.x)<3.45&&Math.abs(a.z)<3.1)next=r;let dist=Math.hypot(a.x,a.z-3.25);if(dist<d){d=dist;best=r;}}
  if(next!==was){inside=next;if(inside){entered.add(inside.id);save();}dirty=true;}if(best!==nearest){nearest=best;dirty=true;}update();
  if(!soundOn||!ctx)return;
  const listener=ctx.listener;if(listener.positionX){listener.positionX.value=head.x;listener.positionY.value=head.y;listener.positionZ.value=head.z;listener.forwardX.value=fwd.x;listener.forwardY.value=fwd.y;listener.forwardZ.value=fwd.z;listener.upX.value=0;listener.upY.value=1;listener.upZ.value=0;}else{listener.setPosition(head.x,head.y,head.z);listener.setOrientation(fwd.x,fwd.y,fwd.z,0,1,0);}
  const target=inside||nearest;if(target){position(panner,worldPoint(target,0,-1.9,1.25));roomGain.gain.setTargetAtTime(inside?.23:.07,ctx.currentTime,.14);}else roomGain.gain.setTargetAtTime(0,ctx.currentTime,.14);
  if(previous){let len=Math.hypot(p.x-previous.x,p.z-previous.z);if(len<1.4){stepDistance+=len;if(stepDistance>.71){stepDistance=0;sfx('step',{x:head.x,y:0.1,z:head.z});}}else stepDistance=0;}previous={x:p.x,z:p.z};
 }
 function environment(target){if(!ctx||!soundOn||!envGain)return;const gain=target?target.kind==='water'?.32:target.kind==='rain'?.19:.12:0;if(target){position(envPan,target);envFilter.frequency.setTargetAtTime(target.kind==='water'?1250:target.kind==='rain'?1650:580,ctx.currentTime,.2);}envGain.gain.setTargetAtTime(gain,ctx.currentTime,.13);}
 function clear(){rooms=[];inside=nearest=null;rig=null;previous=null;stepDistance=0;dirty=true;update();if(ctx&&roomGain)roomGain.gain.setTargetAtTime(0,ctx.currentTime,.1);if(ctx&&envGain)envGain.gain.setTargetAtTime(0,ctx.currentTime,.1);}
 function stop(){soundOn=false;if(ctx){ctx.close().catch(()=>{});ctx=null;}}
 return {build,blocks,tick,clear,stop,environment,get info(){return {region,rooms:rooms.map(r=>({id:r.id,title:r.title,type:r.type,x:r.x,z:r.z,yaw:r.yaw,door:worldPoint(r,0,4.7),entry:worldPoint(r,0,2.45)})),inside:inside?.id||null,entered:entered.size,interactions:interactions.size,sound:soundOn,audioState:ctx?.state||'off'};}};
})();
