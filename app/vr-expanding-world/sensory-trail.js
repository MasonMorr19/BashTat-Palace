'use strict';
window.SensoryTrail=(()=>{
 const $=id=>document.getElementById(id),video=$('personalVideo');let sceneRef=null,group=null,scenic=false,weather=0,panel=null,weatherPanel=null,solids=[],water=null,steam=[],birds=[],rain=null,raySources=[],stats={houses:0,trees:0,props:0},videoUrl=null,videoTexture=null,screenRoom=false,videoReady=false,pulseCount=0;
 const weatherNames=['Clear','Breeze','Rain'];
 function lines(){return [scenic?'Scenic view':'Learning controls','Select to switch','Keep memory markers'];}
 function weatherLines(){return [weatherNames[weather],'Select to cycle','Optional local climate'];}
 function applyScenery(){const ids=['recallPanel','nextPanel','walkPanel','soundPanel','cityPanel','teleportNext','musicPanel','localPlaylistPanel','qualityPanel','lightPanel','weatherPanel','floorDownPanel','floorUpPanel'];for(const id of ids){const e=$(id);if(!e)continue;e.object3D.visible=!scenic;}
  for(const e of document.querySelectorAll('[id^="stopCard"]'))e.object3D.visible=!scenic;
  $('scenicMode').textContent=scenic?'Show learning controls':'Scenery mode';if(panel?.e?.isConnected)panel.draw('Scenery / controls',lines());}
 function toggleScenery(){scenic=!scenic;applyScenery();}
 function cycleWeather(){weather=(weather+1)%3;$('weatherMode').textContent='Weather: '+weatherNames[weather];if(rain)rain.visible=weather===2;if(weatherPanel?.e?.isConnected)weatherPanel.draw('Weather',weatherLines());}
 $('scenicMode').onclick=toggleScenery;$('weatherMode').onclick=cycleWeather;
 function pulse(kind){if(!$('haptics').checked)return false;const session=sceneRef?.renderer?.xr?.getSession();if(!session)return false;for(const s of session.inputSources){const a=s.gamepad?.hapticActuators?.[0];if(a&&typeof a.pulse==='function'){try{Promise.resolve(a.pulse(kind==='action'?.28:.18,kind==='door'?55:40)).catch(()=>{});pulseCount++;}catch{}}}return true;}
 function blocks(x,z){return solids.some(b=>Math.abs(x-b.x)<b.w/2+.26&&Math.abs(z-b.z)<b.d/2+.26);}
 function build({world,data,built,canMove,city,experiences,rooms,rig,scene}){
  sceneRef=scene;group=new THREE.Group();group.name='Living sensory trail';world.object3D.add(group);solids=[];steam=[];birds=[];raySources=[];stats={houses:0,trees:0,props:0};
  const T=THREE,geom={box:new T.BoxGeometry(),leaf:new T.SphereGeometry(.5,10,7),cone:new T.ConeGeometry(.5,1,10),cyl:new T.CylinderGeometry(.5,.5,1,9)},mats=new Map(),bins=new Map();
  built.push(...Object.values(geom));
  function mat(c){if(!mats.has(c)){let m=new T.MeshStandardMaterial({color:c,roughness:.83});mats.set(c,m);built.push(m);}return mats.get(c);}
  function item(type,c,x,y,z,w,h,d,ry=0){let m=mat(c),key=type+c,bin=bins.get(key);if(!bin){bin={m,g:geom[type],a:[]};bins.set(key,bin);}const obj=new T.Object3D();obj.position.set(x,y,z);obj.scale.set(w,h,d);obj.rotation.y=ry;obj.updateMatrix();bin.a.push(obj.matrix.clone());}
  const box=(...a)=>item('box',...a),leaf=(...a)=>item('leaf',...a),cyl=(...a)=>item('cyl',...a),cone=(...a)=>item('cone',...a);
  const wood='#75583e',cream='#e1d2b8',roof='#864a3f',green='#4d7f59',leafy='#709b5b',glass='#4d7990',orange='#c98755';
  const crowd=[];const ok=(x,z,r=1)=>canMove(x,z)&&!experiences.some(e=>Math.hypot(x-e.pos.x,z-e.pos.z)<3.9+r)&&!rooms.some(v=>Math.hypot(x-v.x,z-v.z)<5.8+r)&&!crowd.some(p=>Math.hypot(x-p[0],z-p[1])<r+1.7);
  function palm(x,z){cyl(wood,x,1.48,z,.2,2.96,.2);for(let j=0;j<7;j++){const a=j*Math.PI*2/7;leaf(j%2?green:leafy,x+Math.sin(a)*.7,2.95,z+Math.cos(a)*.7,.29,.16,1.5,a);}stats.trees++;}
  function pine(x,z){cyl(wood,x,.92,z,.19,1.84,.19);for(let j=0;j<3;j++)cone(j%2?leafy:green,x,1.45+j*.65,z,1.73-j*.4,1.25,1.73-j*.4);stats.trees++;}
  let total=0,next=6,cnt=0;
  for(let i=1;i<data.route.length&&cnt<30;i++){const a=data.route[i-1],b=data.route[i],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.05)continue;const ux=dx/l,uz=dz/l,nx=-uz,nz=ux;while(next<=total+l&&cnt<30){const t=(next-total)/l,x=a[0]+dx*t,z=a[1]+dz*t;
    for(const side of [1,-1]){let X=x+nx*side*5.2,Z=z+nz*side*5.2;if(ok(X,Z,.8)){crowd.push([X,Z]);if(city==='tahanan')palm(X,Z);else pine(X,Z);
     for(let j=0;j<3;j++){let p=X+ux*(j-1)*.64,q=Z+uz*(j-1)*.64;cyl('#a58a68',p,.21,q,.43,.42,.43);leaf(green,p,.51,q,.65,.55,.65);leaf(j%2?'#d89b81':'#c38f9d',p,.75,q,.23,.2,.23);}stats.props++;break;}}
    next+=11;cnt++;
   }total+=l;}
  if(city==='tahanan'){
   // Original street-scale neighborhood facades, explicitly not surveyed geography.
   for(let k=0;k<12;k++){const z= -6-k*11.4,side=k%2?1:-1,x=side*8.2;let w=3.9,d=3.3;
    if(!ok(x,z,1.9)||![-w/2,w/2].every(a=>[-d/2,d/2].every(b=>ok(x+a,z+b,.1))))continue;
    solids.push({x,z,w,d});crowd.push([x,z]);const h=3.1+(k%3)*.27,c=[cream,'#a3bbaa','#ccb99a','#bd8d71'][k%4];box(c,x,h/2,z,w,h,d);box(roof,x,h+.1,z,w+.24,.20,d+.24);for(const a of [-1,1]){let panel=new T.Mesh(geom.box,mat(roof));panel.position.set(x+a*1.02,h+.45,z);panel.scale.set(2.3,.13,d+.38);panel.rotation.z=-a*.32;group.add(panel);}
    const fx=x-side*(w/2+.03);
    for(const dz of [-.95,.95]){box(cream,fx,1.85,z+dz,.12,1.16,.93);box(glass,fx-side*.066,1.85,z+dz,.035,.94,.74);box(cream,fx-side*.09,1.85,z+dz,.04,.94,.04);box(cream,fx-side*.09,1.85,z+dz,.04,.045,.74);}
    box(wood,fx,.98,z,.13,1.9,.8);box(cream,fx-side*.35,2.18,z,.73,.13,1.07);
    for(const dz of [-1.22,1.22]){cyl(wood,fx-side*.65,.98,z+dz,.08,1.96,.08);box(k%2?orange:green,fx-side*.35,2.01,z+dz,.73,.12,.56);}
    box('#b5b3a0',fx-side*.63,.10,z,.92,.17,3.4);
    stats.houses++;
   }
  }
  // Existing water stop keeps its original geometry; an animated surface adds a visual cue.
  const wet=experiences.find(v=>v.title.toLowerCase().includes('riverside'));if(wet){const lm=data.landmarks[wet.landmark],dx=lm.point[0]-wet.pos.x,dz=lm.point[1]-wet.pos.z,l=Math.hypot(dx,dz)||1,yaw=Math.atan2(dx,dz);
   const c=document.createElement('canvas');c.width=c.height=128;const ctx=c.getContext('2d'),tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;built.push(tex);
   const m=new T.MeshStandardMaterial({map:tex,color:'#dbeefa',roughness:.32,metalness:.12});built.push(m);const g=new T.PlaneGeometry(3.6,2.1);built.push(g);const mesh=new T.Mesh(g,m);mesh.rotation.order='YXZ';mesh.rotation.y=yaw;mesh.rotation.x=-Math.PI/2;mesh.position.set(wet.pos.x-dx/l*.36,.154,wet.pos.z-dz/l*.36);group.add(mesh);water={ctx,tex,last:-1};
   raySources.push({kind:'water',x:wet.pos.x,y:.2,z:wet.pos.z});
  }
  for(const e of experiences){if(/garden|park/.test(e.title.toLowerCase()))raySources.push({kind:'garden',x:e.pos.x,y:1.2,z:e.pos.z});if(/market|café|cafe/.test(e.title.toLowerCase()))raySources.push({kind:'market',x:e.pos.x,y:1.2,z:e.pos.z});}
  // Steam wisps rising from the existing cafe's kettle, not additional rooms.
  let sc=document.createElement('canvas');sc.width=sc.height=64;let sg=sc.getContext('2d'),rad=sg.createRadialGradient(32,32,3,32,32,31);rad.addColorStop(0,'rgba(235,243,240,.45)');rad.addColorStop(1,'rgba(235,243,240,0)');sg.fillStyle=rad;sg.fillRect(0,0,64,64);const st=new T.CanvasTexture(sc);built.push(st);
  for(const r of rooms.filter(r=>r.type==='cafe'))for(let j=0;j<4;j++){const m=new T.SpriteMaterial({map:st,transparent:true,opacity:.55,depthWrite:false});built.push(m);const sp=new T.Sprite(m);let lx=-2.16,lz=-1.45,x=r.x+Math.cos(r.yaw)*lx+Math.sin(r.yaw)*lz,z=r.z-Math.sin(r.yaw)*lx+Math.cos(r.yaw)*lz;sp.position.set(x,1.99,z);sp.scale.set(.27,.27,1);group.add(sp);steam.push({sp,x,z,i:j});}
  // Five light bird silhouettes across the sky; movement is optional.
  const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute([-.45,0,0,0,.12,.1,0,0,0,0,0,0,0,.12,.1,.45,0,0],3));built.push(bg);const bm=new T.MeshBasicMaterial({color:'#405260',side:T.DoubleSide});built.push(bm);
  for(let i=0;i<5;i++){let m=new T.Mesh(bg,bm);group.add(m);birds.push(m);}
  const rr=new T.BufferGeometry(),positions=new Float32Array(600*3);for(let i=0;i<positions.length;i+=3){positions[i]=Math.random()*20-10;positions[i+1]=Math.random()*8;positions[i+2]=Math.random()*20-10;}rr.setAttribute('position',new T.BufferAttribute(positions,3));built.push(rr);const rm=new T.PointsMaterial({color:'#cfe2ec',transparent:true,opacity:.48,size:.044});built.push(rm);rain=new T.Points(rr,rm);rain.visible=weather===2;group.add(rain);
  for(const {m,g,a} of bins.values()){const im=new T.InstancedMesh(g,m,a.length);a.forEach((v,i)=>im.setMatrixAt(i,v));im.instanceMatrix.needsUpdate=true;im.computeBoundingSphere();group.add(im);}
  StaticMerge.bake(group,{keep:[...birds,rain,...group.children.filter(o=>o.material?.map===water?.tex)],built});
  $('sensoryStatus').textContent=(stats.houses?stats.houses+' additional illustrated neighborhood facades • ':'')+stats.trees+' additional trees • local weather and sensory cues.';
  applyScenery();
 }
 function tick(t,p,head,motion){if(!group)return;
  if(water&&motion&&t-water.last>.085){water.last=t;const c=water.ctx;c.fillStyle='#448fb4';c.fillRect(0,0,128,128);for(let k=0;k<9;k++){c.strokeStyle=k%2?'#84c5cf88':'#cce7eb55';c.lineWidth=1.3;c.beginPath();for(let x=0;x<=128;x+=8){let y=k*15+Math.sin(x*.12+t*1.5+k)*2;if(x===0)c.moveTo(x,y);else c.lineTo(x,y);}c.stroke();}water.tex.needsUpdate=true;}
  for(let i=0;i<birds.length;i++){let b=birds[i],a=(motion?t:0)*.19+i*.46;b.position.set(p.x+Math.sin(a)*16,7.6+i*.34+Math.sin(a*2)*.2,p.z-4+Math.cos(a)*18);b.rotation.y=a;b.scale.y=.5+.4*Math.sin(a*13);}
  for(const s of steam){let q=((motion?t:0)*.42+s.i*.25)%1;s.sp.position.set(s.x+Math.sin(q*5)*.1,1.99+q*.75,s.z+Math.cos(q*4)*.09);s.sp.scale.set(.14+q*.48,.25+q*.55,1);s.sp.material.opacity=.55*(1-q);}
  if(rain){rain.visible=weather===2;rain.position.set(p.x,0,p.z);if(rain.visible&&motion){let a=rain.geometry.attributes.position;for(let i=0;i<a.count;i++){let y=a.getY(i)-.09;a.setY(i,y<0?8:y);}a.needsUpdate=true;}}
  let nearby=null,best=18;for(const a of raySources){const d=Math.hypot(a.x-head.x,a.z-head.z);if(d<best){best=d;nearby=a}}
  if(weather===2||weather===1)nearby={kind:weather===2?'rain':'garden',x:head.x+2,y:2,z:head.z+2};
  InteriorWorld.environment(nearby);
  const now=InteriorWorld.info.inside?.endsWith('-home')===true;if(screenRoom&&!now&&!video.paused)video.pause();screenRoom=now;$('videoPlay').disabled=!videoReady||!screenRoom;
 }
 function addScreen(parent,built){
  const frame=new THREE.Mesh(new THREE.BoxGeometry(.16,1.0,1.74),new THREE.MeshStandardMaterial({color:'#222b2f',roughness:.8}));built.push(frame.geometry,frame.material);frame.position.set(3.40,1.55,-.12);parent.add(frame);
  const tex=new THREE.VideoTexture(video);tex.colorSpace=THREE.SRGBColorSpace;videoTexture=tex;const m=new THREE.MeshBasicMaterial({map:tex,color:'#ffffff',toneMapped:false});const geo=new THREE.PlaneGeometry(1.62,.91);built.push(tex,m,geo);const screen=new THREE.Mesh(geo,m);screen.position.set(3.31,1.55,-.12);screen.rotation.y=-Math.PI/2;parent.add(screen);
 }
 function toggleVideo(){if(!videoReady){$('videoStatus').textContent='Choose your own local video first.';return false;}if(!screenRoom){$('videoStatus').textContent='Step inside a home room first.';return false;}if(video.paused)video.play().then(()=>{$('videoStatus').textContent='Playing selected video.'}).catch(e=>{$('videoStatus').textContent='Playback unavailable: '+e.message});else video.pause();return true;}
 $('videoFile').onchange=()=>{const f=$('videoFile').files[0];if(!f)return;video.pause();if(videoUrl)URL.revokeObjectURL(videoUrl);videoUrl=URL.createObjectURL(f);video.src=videoUrl;videoReady=true;$('videoStatus').textContent='Selected local video. Play inside a home room.';};
 $('videoPlay').onclick=toggleVideo;$('videoVolume').oninput=()=>video.volume=Number($('videoVolume').value)/100;video.volume=.25;video.onplay=()=>{$('videoPlay').textContent='Pause video';};video.onpause=()=>{$('videoPlay').textContent='Play selected video';};$('videoPlay').disabled=true;
 function clear(){group?.removeFromParent();group=null;solids=[];water=null;steam=[];birds=[];rain=null;raySources=[];panel=weatherPanel=null;video.pause();screenRoom=false;}
 function stop(){video.pause();if(videoUrl)URL.revokeObjectURL(videoUrl);}
 return {build,blocks,clear,tick,stop,addScreen,toggleVideo,toggleScenery,applyScenery,lines,weatherLines,cycleWeather,pulse,get panel(){return panel},set panel(v){panel=v;},get weatherPanel(){return weatherPanel},set weatherPanel(v){weatherPanel=v;},get info(){return {...stats,scenic,weather:weatherNames[weather],water:!!water,steam:steam.length,birds:birds.length,videoReady,screenRoom,pulseCount}}};
})();
