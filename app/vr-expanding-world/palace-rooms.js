/* The palace rooms and scenic walks of the first VR version (V14), inside this world.
   While a room is open it stands in for the World Atlas (DistrictAtlas), so walking, controllers, keys and "return to city" already work. */
'use strict';
window.PalaceRooms=(()=>{
 const T=THREE,$=id=>document.getElementById(id),places=PALACE_ROOMS,atlas=window.DistrictAtlas;
 const AT={x:5000,z:5000}; // far from every street, so no hidden street sign can be selected from here
 const STAGES=['Eagle','Gate','Path','Heart','Close','Listen','Lookout'],EXPLORE_STAGES=['Arrival','Garden','Lantern walk','Bridge','Pavilion','Quiet bench','Overlook'];
 const LANG={bashkir:'ba',tatar:'tt'},GROUP={bashkir:'Bashkort',tatar:'Tatar',explore:'Scenic walks'};
 const PALETTES=[
  {sky:'#9db9c8',stone:'#d1be99',trim:'#6d9182',sun:'#ffe2aa'},{sky:'#b4c8c7',stone:'#d8c8aa',trim:'#417f78',sun:'#ffecc2'},
  {sky:'#b9c5b7',stone:'#bda98a',trim:'#4f7069',sun:'#fff0c0'},{sky:'#c2c8d0',stone:'#f0e0c5',trim:'#309b9d',sun:'#fff0be'},
  {sky:'#8297a3',stone:'#ad8e70',trim:'#775746',sun:'#ffcf80'},{sky:'#65788d',stone:'#98a399',trim:'#5d7793',sun:'#ffccab'},
  {sky:'#c17e77',stone:'#c2a68d',trim:'#5c777e',sun:'#ffd18c'}];
 const WALKS={'ufa-evening':['#8ea3b1','#d6c9ad','#53786a','#697356'],'kazan-courtyard':['#84adc4','#e6d8bd','#267e9e','#b4aa94'],'istanbul-waterfront':['#d7a98c','#e1c8a3','#427d87','#ae8a69'],'pasig-garden':['#91b2b7','#e0b98b','#8b6247','#6e8753']};
 let world,scene,rig,cam,active=false,place=0,stage=0,root=null,saved=null,hidden=[],oldFog=null,assets=[],moving=[],clouds=[],birds=[],effects=null,elapsed=0,motion=true,revealed=false,recall=null,soundPanel=null,pacePanel=null,paceStart=0,paceEnd=0,paceShown='',studied=new Set();
 try{for(const k of JSON.parse(localStorage.getItem('palace-rooms-studied')||'[]'))studied.add(k)}catch{}
 const p=(x,y,z)=>x+' '+y+' '+z,data=()=>places[place],room=()=>data().rooms[stage],key=()=>data().station+'-'+room().zoom;
 // A place with layers shows its anchor words first and adds more with each layer.
 let layer=1;try{layer=Math.min(4,Math.max(1,Number(localStorage.getItem('palace-rooms-layer'))||1))}catch{}
 const words=()=>data().layers?room().words.filter(w=>w.layer<=layer):room().words,layerName=()=>'Layer '+layer+' of '+data().layers.length+': '+data().layers[layer-1];
 const lines=(text,max)=>text.split(' ').reduce((a,w)=>{if(a.length&&(a.at(-1)+' '+w).length<=max)a[a.length-1]+=' '+w;else a.push(w);return a},[]);
 const route=()=>places.map((d,i)=>d.language===data().language?i:-1).filter(i=>i>=0);
 const stageName=()=>data().language==='explore'?EXPLORE_STAGES[stage]:STAGES[stage];

 // Shapes, all inside the room's own root.
 function make(tag,props,parent=root){const a=document.createElement(tag);for(const [k,v] of Object.entries(props))a.setAttribute(k,v);parent.appendChild(a);return a}
 const box=(x,y,z,w,h,d,color,parent)=>make('a-box',{position:p(x,y,z),width:w,height:h,depth:d,color},parent);
 const cyl=(x,y,z,r,h,color,parent)=>make('a-cylinder',{position:p(x,y,z),radius:r,height:h,color,'segments-radial':16},parent);
 const sphere=(x,y,z,r,color,parent)=>make('a-sphere',{position:p(x,y,z),radius:r,color,'segments-width':16,'segments-height':12},parent);
 const flat=(x,y,z,w,h,material)=>make('a-plane',{position:p(x,y,z),rotation:'-90 0 0',width:w,height:h,material});
 function panel(x,y,z,w,h,heading,lines,action,turn=0,large=false){
  const c=document.createElement('canvas');c.width=1024;c.height=512;const g=c.getContext('2d'),tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;
  const geo=new T.PlaneGeometry(w,h),mat=new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,toneMapped:false}),e=make('a-entity',{position:p(x,y,z),rotation:p(0,turn,0)});
  const mount=()=>e.setObject3D('mesh',new T.Mesh(geo,mat));if(e.hasLoaded)mount();else e.addEventListener('loaded',mount,{once:true});
  if(action){e.classList.add('interactable');e.addEventListener('click',action)}assets.push(tex,geo,mat);
  function draw(title,rows){g.fillStyle='#132b39';g.fillRect(0,0,1024,512);g.strokeStyle='#dfbd7f';g.lineWidth=8;g.strokeRect(10,10,1004,492);g.textAlign='center';g.textBaseline='middle';g.font=large?'bold 170px Georgia':'bold 60px Georgia';g.fillStyle='#f3d49b';g.fillText(title,512,large?175:85,950);g.font=large?'82px sans-serif':'52px sans-serif';g.fillStyle='#fff4dd';rows.forEach((s,i)=>g.fillText(s,512,large?345+i*98:rows.length>3?182+i*88:205+i*98,950));tex.needsUpdate=true}
  draw(heading,lines);return {e,draw};
 }
 function drift(e,from,to,seconds){moving.push(t=>{const k=(1-Math.cos(t*Math.PI/seconds))/2;e.object3D.position.set(...from.map((v,i)=>v+(to[i]-v)*k))})}
 function arch(z,c){for(const x of [-1.5,1.5]){cyl(x,1.9,z,.25,3.8,c.stone);cyl(x,.12,z,.42,.24,c.trim);cyl(x,3.55,z,.38,.24,c.trim)}box(0,3.82,z,3.5,.23,.6,c.trim)}
 function trees(color){for(let j=0;j<7;j++){const x=(j%2?1:-1)*(7+Math.floor(j/2)*1.2),z=-6+j*1.28;cyl(x,1,z,.12,2,'#73604b');for(const [dx,y,dz,r] of [[0,2.43,0,.87],[.38,2.23,.13,.57],[-.19,2.82,-.1,.49]])sphere(x+dx,y,z+dz,r,color).setAttribute('scale','1 .92 .85')}}
 function skyline(c){for(let i=0;i<12;i++){const x=-16+i*2.9,z=-15-(i%3)*2,h=1.4+(i%4)*.65;box(x,h/2,z,1.8,h,1.45,c.stone);box(x,h+.08,z,1.95,.16,1.6,c.trim)}}
 const skyBall=dusk=>make('a-sky',{radius:65,segmentsWidth:48,segmentsHeight:24,material:'src:sky/'+(dusk?'dusk':'day')+'.jpg;shader:flat;fog:false;side:back'});
 const gate=(name,z,scale)=>make('a-gltf-model',{src:'models/'+name+'-inspired-gate.glb',position:p(0,0,z),scale:p(scale,scale,scale)});
 function backdrop(sky,lightColor,sunColor,power){
  scene.setAttribute('fog','type:linear;color:'+sky+';near:24;far:85');make('a-sky',{radius:80,material:'shader:flat;fog:false;side:back;color:'+sky});
  make('a-entity',{light:'type:ambient;intensity:'+power*.85+';color:'+lightColor});const sun=new T.DirectionalLight(sunColor,power);sun.position.set(-4,9,7);root.object3D.add(sun,sun.target);
 }

 // Clouds, birds, a flag, moving water: gentle and stoppable.
 function livingSky(night){
  const c=document.createElement('canvas');c.width=256;c.height=128;const g=c.getContext('2d');
  for(const [x,y,r] of [[60,74,44],[100,58,53],[146,66,48],[188,79,36],[116,88,49]]){const f=g.createRadialGradient(x,y,4,x,y,r);f.addColorStop(0,'rgba(255,250,239,.88)');f.addColorStop(.45,'rgba(245,243,237,.62)');f.addColorStop(1,'rgba(220,225,232,0)');g.fillStyle=f;g.fillRect(0,0,256,128)}
  const tex=new T.CanvasTexture(c),cloud=new T.SpriteMaterial({map:tex,transparent:true,opacity:night?.2:.72,depthWrite:false,color:night?0x6382a8:0xffffff});tex.colorSpace=T.SRGBColorSpace;assets.push(tex,cloud);
  for(let i=0;i<(night?4:7);i++){const s=new T.Sprite(cloud);s.scale.set(9+i%3*2.6,3+i%3*.72,1);root.object3D.add(s);clouds.push(s)}
  if(!night){const wing=new T.BufferGeometry(),mat=new T.MeshBasicMaterial({color:0x344551,side:T.DoubleSide});wing.setAttribute('position',new T.Float32BufferAttribute([0,0,0,.36,.02,.08,.6,0,.25,0,0,0,.6,0,.25,.2,0,.28],3));assets.push(wing,mat);
   for(let i=0;i<5;i++){const b=new T.Group(),l=new T.Mesh(wing,mat),r=new T.Mesh(wing,mat);l.scale.x=-1;b.add(l,r);root.object3D.add(b);birds.push({b,l,r})}}
  effects=AmbientEffects.mesh(root.object3D);
 }
 function animate(){
  const t=elapsed;for(const f of moving)f(t);
  clouds.forEach((s,i)=>{const a=i*2.39996+t*(.0027+i%3*.0007);s.position.set(Math.cos(a)*(29+i%3*6),9+i%4*2.6,Math.sin(a)*(29+i%3*6))});
  birds.forEach(({b,l,r},i)=>{const a=t*.075+i*.1,radius=15+i*.65,flap=Math.sin(t*4.5+i*.65)*.45;b.position.set(Math.cos(a)*radius,6.8+i*.34+Math.sin(a*2+i)*.25,Math.sin(a)*radius-3);b.rotation.y=-a+Math.PI;l.rotation.z=-flap;r.rotation.z=flap});
  effects?.paint(t);
 }

 function learningRoom(){
  const d=data(),r=room(),c=PALETTES[stage],lang=LANG[d.language];backdrop(c.sky,'#fff1da',c.sun,1.3);skyBall(stage>=5);
  flat(0,-.02,0,100,100,'roughness:1;color:#84967f');flat(0,0,0,18,20,'roughness:1;color:'+(stage===4?'#c4bca9':'#849b75'));
  for(let z=-8;z<=7;z+=2)box(0,.003,z,3.4,.018,1.96,'#c9b999');
  for(const x of [-6.7,6.7]){box(x,.32,-2,.3,.64,13,c.stone);for(let k=0;k<4;k++){cyl(x,.83,-8+k*4,.21,1.02,c.stone);cyl(x,1.39,-8+k*4,.32,.11,c.trim)}}
  skyline(c);trees(stage>=5?'#365850':'#587b58');
  if(stage===0||stage===6){flat(0,.01,-16,28,8,'color:#528e9d');for(let i=0;i<5;i++)box(0,.12+i*.1,-7-i*.8,8,.19+i*.17,.78,c.stone)}
  if(stage===1)gate(d.language==='bashkir'?'ufa':'kazan',-2.4,.86);
  if(stage===2)for(const z of [-6,-2,1])arch(z,c);
  if(stage===3){for(const x of [-5.6,5.6]){cyl(x,2.45,-8,.55,4.9,c.stone);make('a-cone',{position:p(x,5.25,-8),'radius-bottom':.76,'radius-top':0,height:1.7,color:c.trim})}cyl(0,3,-10,2,6,c.stone);sphere(0,6,-10,2,c.trim)}
  if(stage===4){for(const x of [-6,6])box(x,3,-3,.3,6,10,c.stone);box(0,6,-3,12,.22,10,c.stone);cyl(-3,.6,-1,.7,1.2,c.trim);box(-3,1.3,-1,1.2,.18,.8,'#d8b36e')}
  if(stage===5){for(const x of [-4,4]){cyl(x,1.1,-2,.13,2.2,c.trim);sphere(x,2.3,-2,.22,'#f2cd8b')}box(0,.35,-1,1.8,.7,1,c.stone)}
  if(stage===1||stage===2){const flag=make('a-entity',{position:'-1.5 4 -2'});cyl(0,1,0,.035,2,'#b4a78c',flag);const cloth=box(.49,1.64,0,.94,.45,.025,c.trim,flag);moving.push(t=>{cloth.object3D.rotation.y=-Math.cos(t*Math.PI/5.5)*.14})}
  if(stage===0||stage===6)ripples();
  // The palace picture hangs at the end of the path. Selecting it walks on.
  box(0,2.9,-6.25,5.8,5.8,.35,c.trim);box(0,2.9,-6.02,5.3,5.3,.1,'#e3d1ad');box(0,.17,-5.8,6.3,.34,1.2,c.stone);
  make('a-plane',{position:'0 2.9 -5.94',width:5.05,height:5.05,material:'shader:flat;side:double;src:url(palace-rooms/'+d.language+'-'+d.station+'-'+r.zoom+'.jpg)',class:'interactable'}).addEventListener('click',()=>go(1));
  recall=panel(-3.7,1.9,-3.5,2.8,1.4,'Recall words',[],reveal,31);
  words().forEach((w,i)=>{const side=i%2?.72:-.72,turn=31*Math.PI/180,real=SpeechShelf.exact(lang,w.word)?.real,hint=real?'Real speaker':'Select to hear',b=panel(-3.7+side*Math.cos(turn),3+Math.floor(i/2)*.74,-3.5-side*Math.sin(turn),1.36,.68,w.word,[hint],async()=>{b.draw(w.word,['Speaking…']);const ok=await SpeechShelf.playWords([w],lang);if(b.e.isConnected)b.draw(w.word,[real?hint:ok?'Select to hear again':hint])},31,true)});
  if(d.layers){panel(3.7,4.45,-3.5,3.4,1.7,d.title,lines(r.scene,40),null,-31);panel(-4.7,1.75,-.2,2.2,1.1,layerName(),[words().length+' words here','Select for the next layer'],nextLayer,62)}
 }
 function scenicWalk(){
  const d=data(),[sky,stone,trim,floor]=WALKS[d.station];backdrop(sky,'#fae0c6','#ffd09e',1.3);skyBall(stage>=4);
  flat(0,-.03,0,110,110,'color:#405d48');flat(0,.001,0,16,22,'roughness:1;color:'+floor);
  if(d.station==='kazan-courtyard'){for(const x of [-7,7]){cyl(x,2,-9,.5,4,stone);sphere(x,4.3,-9,.9,trim);cyl(x,5.12,-9,.055,.7,'#c6a775')}for(let i=0;i<5;i++){box(-5+i*2.5,1,-11,2.25,2,.5,stone);box(-5+i*2.5,2.1,-11,2.35,.2,.65,trim)}}
  if(d.station==='istanbul-waterfront')for(let i=0;i<4;i++){const x=-7+i*4.6;box(x,.53,-18,3.2,.55,1.5,'#ede0c8');box(x,1,-18,1.5,.48,.9,'#a38769');box(x,.36,-18,3.55,.12,1.65,'#466776')}
  if(d.station==='pasig-garden')for(const x of [-6,6])for(const z of [-8,-2,4]){cyl(x,1.7,z,.13,3.4,'#866b45');for(let i=0;i<6;i++){const a=i*Math.PI/3,leaf=sphere(x+.65*Math.cos(a),3.47,z+.65*Math.sin(a),.5,'#447641');leaf.setAttribute('scale','1.8 .18 .55');leaf.setAttribute('rotation',p(0,-a*180/Math.PI,0))}}
  if(d.station==='ufa-evening')for(let i=0;i<7;i++)sphere(-26+i*8,-.5,-23-(i%3)*5,5.5,'#526f60').setAttribute('scale',p(1.6,(3+(i%3)*1.8)/5.5,1.1));
  for(let z=-9;z<=8;z+=1.9)box(0,.035,z,2.65,.07,1.78,'#c9b999');
  for(const x of [-4.4,4.4]){
   for(let k=0;k<4;k++){const z=-7+k*3.9;cyl(x,.3,z,.52,.6,'#68574d');cyl(x,.68,z,.55,.14,stone);for(let n=0;n<3;n++){const a=n*2.09,cx=x+.26*Math.cos(a),cz=z+.26*Math.sin(a);cyl(cx,.97,cz,.025,.51,'#476f4c');sphere(cx,1.28,cz,.13,'#b94c69')}}
   for(let k=0;k<3;k++){const z=-8+k*6;cyl(x*1.42,1.25,z,.15,2.5,'#514a43');sphere(x*1.42,2.85,z,1.15,'#627d55')}
  }
  const lantern=(x,z)=>{cyl(x,.69,z,.06,1.36,trim);make('a-box',{position:p(x,1.51,z),width:.28,height:.38,depth:.28,material:'shader:flat;color:#ffe4a4'});make('a-cone',{position:p(x,1.78,z),'radius-bottom':.2,'radius-top':0,height:.19,color:trim})};
  for(const x of [-2.4,2.4]){lantern(x,-5.8);lantern(x,1.6);if(stage===2)for(let i=0;i<4;i++)lantern(x*.96,-7.4+i*3)}
  if(stage===0||stage===4)gate(['kazan-courtyard','istanbul-waterfront'].includes(d.station)?'kazan':'ufa',-3.8,.78);
  if(stage===1)for(let i=0;i<10;i++){const x=(i%2?1:-1)*(2.9+(i%3)*.2),z=-5.5+Math.floor(i/2)*2.1;cyl(x,.34,z,.035,.65,'#365b40');sphere(x,.72,z,.15,'#cd5371')}
  if(watery()){flat(0,.012,-13,48,10,'color:#739ba3;metalness:.13;roughness:.6');ripples()}
  if(stage===3){for(let i=0;i<6;i++)box(0,.32,-6-i,2.9,.14,.92,'#9b8873');for(const x of [-1.55,1.55]){for(let i=0;i<5;i++)cyl(x,.78,-6-i*1.2,.064,1,trim);box(x,1.24,-8.35,.12,.12,5,trim)}}
  if(stage>=4)for(const x of [-2.4,2.4]){box(x,.48,-3.1,1.75,.16,.55,'#8f6852');box(x,.86,-3.38,1.75,.55,.13,'#8f6852');for(const dx of [-.64,.64])box(x+dx,.23,-3.1,.12,.46,.45,trim)}
  recall=panel(-3.7,1.9,-3.5,2.8,1.4,stageName(),['No words here','Enjoy the view'],null,31);
 }
 const watery=()=>data().language==='explore'?stage===3||stage===6||data().station!=='kazan-courtyard':stage===0||stage===6;
 function ripples(){for(let i=0;i<4;i++){const a=[-5+i*3,.03,-13-i*.8];drift(make('a-plane',{position:p(...a),rotation:'-90 0 0',width:3.8,height:.07,material:'shader:flat;color:#91c0c2;opacity:.42;transparent:true'}),a,[a[0]+2,a[1],a[2]-.3],9+i*1.2)}}

 function build(){
  SpeechShelf.stop();clear();revealed=false;root=make('a-entity',{id:'palaceRoom',position:p(AT.x,0,AT.z)},world);
  const list=route(),at=list.indexOf(place),next=stage<6?stageNameOf(stage+1):at<list.length-1?places[list[at+1]].title:'';
  (data().language==='explore'?scenicWalk:learningRoom)();livingSky(false);
  panel(3.7,1.9,-3.5,2.8,1.4,stageName()+' | '+(stage+1)+'/7',next?['Next: '+next,'Select to continue']:['The walk is complete','Take a breath'],()=>go(1),-31);
  soundPanel=panel(3.7,3,-3.5,2.5,.75,'Nature sounds',[NatureSound.on?'On, select to stop':'Off, select to start'],toggleSound,-31);
  panel(-3.5,1.6,5.5,2.6,1.3,'Go back',['Previous room','Select to return'],()=>go(-1),145);
  panel(3.5,1.6,5.5,2.6,1.3,'Next place',[places[(place+1)%places.length].title,'Select to travel'],()=>visit(place+1),-145);
  panel(0,1.6,7.2,2.6,1.3,'Return to city',['Back to the streets','Select to leave'],()=>exit(true),180);
  const still=panel(-2.4,3,6.5,2.2,1.1,'Scenery',[motion?'Gentle motion on':'Motion paused','Select to change'],()=>{motion=!motion;still.draw('Scenery',[motion?'Gentle motion on':'Motion paused','Select to change'])},180);
  paceShown='';pacePanel=panel(2.4,3,6.5,2.2,1.1,'Journey pace',['No timer set','Select for 20 minutes'],startPace,180);
  for(const [x,z] of [[0,-2.3],[-3,0],[3,0],[0,4]])make('a-circle',{position:p(x,.035,z),rotation:'-90 0 0',radius:.48,class:'interactable',material:'shader:flat;color:#d3ad64;opacity:.87;transparent:true'}).addEventListener('click',()=>stand(x,z));
  NatureSound.scene({water:watery(),night:false});animate();showWords();home();render();
  window.StoryWalks?.mount(panel,data().station);if(!window.StoryWalks?.speaking)window.PalaceNarrator?.room();
 }
 const stageNameOf=i=>data().language==='explore'?EXPLORE_STAGES[i]:STAGES[i];
 function clear(){effects?.dispose();effects=null;root?.remove();root=null;for(const a of assets)a.dispose();assets=[];moving=[];clouds=[];birds=[];recall=soundPanel=pacePanel=null}
 function showWords(){
  const w=words().map(w=>revealed?w.word+' = '+w.gloss:w.word);if(!w.length)return;
  if(w.length>2)recall?.draw(revealed?'Recall words':'Select to reveal',[0,2,4].map(i=>w.slice(i,i+2).join(' · ')).filter(Boolean));else recall?.draw('Recall words',revealed?w:[...w,'Select to reveal']);
 }
 function nextLayer(){if(!data().layers)return false;layer=layer%data().layers.length+1;try{localStorage.setItem('palace-rooms-layer',layer)}catch{}if(active)build();else render();return true}
 function reveal(){if(!active||!words().length)return false;revealed=!revealed;if(revealed){studied.add(key());try{localStorage.setItem('palace-rooms-studied',JSON.stringify([...studied]))}catch{}SpeechShelf.autoWords(words(),LANG[data().language])}showWords();render();return true}
 function hear(){return active&&words().length?SpeechShelf.playWords(words(),LANG[data().language]):false}
 async function toggleSound(){try{if(NatureSound.on)NatureSound.stop();else{if($('sound').textContent==='Mute sound')$('sound').click();await NatureSound.start()}}catch(e){$('roomsStatus').textContent='Sound could not start: '+e.message}soundPanel?.draw('Nature sounds',[NatureSound.on?'On, select to stop':'Off, select to start']);render()}
 function startPace(){paceStart=Date.now();paceEnd=paceStart+20*60000;paceShown=''}
 function pace(){if(!paceEnd||!pacePanel)return;const left=Math.max(0,Math.ceil((paceEnd-Date.now())/60000)),line=left?left+' minutes left':'Rest your eyes and body';if(line!==paceShown){paceShown=line;pacePanel.draw('Journey pace',[line,left?'Move only if comfortable':'Select for 20 more'])}}

 function floor(){return scene.is('vr-mode')?StreetWalk.floorOffset:0}
 function stand(x,z){rig.setAttribute('position',{x:AT.x+x,y:floor(),z:AT.z+z})}
 function home(){if(!active)return;stand(0,4);rig.setAttribute('rotation',{x:0,y:0,z:0});if(!scene.is('vr-mode'))cam.setAttribute('position','0 1.65 0')}
 function canMove(x,z){return Math.abs(x-AT.x)<6.1&&z-AT.z>-5&&z-AT.z<6.8}
 function visit(i,room=0){
  if(!world)return false;if(!active&&!enter())return false;
  place=(i+places.length)%places.length;stage=room;build();return true;
 }
 function enter(){
  window.PeaceCommons?.close();window.LivingDialogue?.close();if(atlas.active)atlas.exit(true);if(TourBus.riding)TourBus.exit(true);if(GeoJourney.active)GeoJourney.exit();if(Venues.inside)Venues.leave();if(CityBlock.inside)CityBlock.leave();if(InteriorWorld.info.inside)$('exitRoom').click();
  saved={p:rig.object3D.position.clone(),r:{...rig.getAttribute('rotation')}};oldFog={...scene.getAttribute('fog')};
  hidden=world.object3D.children.map(o=>({o,v:o.visible}));for(const h of hidden)h.o.visible=false;active=true;DayCycle.refresh?.();return true;
 }
 function exit(restore=true){
  if(!active)return false;SpeechShelf.stop();NatureSound.stop();clear();active=false;
  for(const h of hidden)if(h.o.parent)h.o.visible=h.v;hidden=[];scene.setAttribute('fog',oldFog);
  if(restore&&saved){rig.setAttribute('position',{x:saved.p.x,y:floor(),z:saved.p.z});rig.setAttribute('rotation',saved.r)}saved=null;DayCycle.refresh?.();render();return true;
 }
 function go(step){
  if(!active)return false;const list=route(),at=list.indexOf(place),n=stage+step;
  if(n>=0&&n<7)stage=n;else{const to=list[at+Math.sign(step)];if(to===undefined){$('roomsStatus').textContent=step>0?'The walk is complete. Take a breath, and choose another place when you are ready.':'This is the first room.';return true}place=to;stage=n<0?6:0}
  build();return true;
 }
 function tick(dt,head){
  if(motion){elapsed+=dt;animate()}pace();const q=rig.object3D.position;NatureSound.walk(head.x-AT.x,head.z-AT.z);
  if(!scene.is('vr-mode')&&!canMove(q.x,q.z))home();
 }

 // Page panel.
 function render(){
  const d=data(),shown=words();$('roomsPlace').value=String(place);$('roomsTitle').textContent=d.title+' | '+stageName();$('roomsScene').textContent=room().scene;
  $('roomsWords').textContent=!shown.length?'A quiet walk without words.':revealed?shown.map(w=>w.word+' = '+w.gloss).join(' · '):shown.map(w=>w.word).join(' · ');
  $('roomsStatus').textContent=(active?'':'Select Enter room. ')+studied.size+' of '+places.filter(x=>x.language!=='explore').length*7+' learning rooms revealed.';
  $('roomsSound').textContent=NatureSound.on?'Stop nature sounds':'Nature sounds';$('roomsEnter').textContent=active?'Return to city':'Enter room';$('roomsReveal').textContent=revealed?'Hide words':'Reveal words';$('roomsReveal').disabled=$('roomsHear').disabled=!active||!shown.length;$('roomsLayer').hidden=!d.layers;$('roomsLayer').textContent=d.layers?layerName():'';$('roomsPrev').disabled=$('roomsNext').disabled=$('roomsSound').disabled=!active;
  // Real speakers are credited where they are heard, with a link to the recording.
  $('roomsCredit').replaceChildren(...shown.map(w=>SpeechShelf.exact(LANG[d.language],w.word)).filter(c=>c?.real).flatMap(c=>{const a=document.createElement('a');a.href=c.source;a.target='_blank';a.rel='noopener';a.textContent=c.word+' · '+c.voice+', Wikimedia Commons (trimmed, volume evened)';return [a,document.createElement('br')]}));
  [...$('roomsSteps').children].forEach((b,i)=>{b.textContent=(i+1)+(studied.has(d.station+'-'+d.rooms[i].zoom)?' ✓':'');b.title=stageNameOf(i);b.setAttribute('aria-label',stageNameOf(i));b.setAttribute('aria-current',i===stage?'step':'false')});
 }
 for(const [language,label] of Object.entries(GROUP)){const g=document.createElement('optgroup');g.label=label;places.forEach((d,i)=>{if(d.language===language){const o=document.createElement('option');o.value=i;o.textContent=d.title;g.append(o)}});$('roomsPlace').append(g)}
 for(let i=0;i<7;i++){const b=document.createElement('button');b.onclick=()=>visit(place,i);$('roomsSteps').append(b)}
 $('quickRooms').onclick=()=>{$('roomsPanel').hidden=false;render()};$('roomsClose').onclick=()=>{$('roomsPanel').hidden=true};
 $('roomsPlace').onchange=e=>{const i=Number(e.target.value);if(active)visit(i);else{place=i;stage=0;render()}};$('roomsEnter').onclick=()=>active?exit(true):visit(place,stage);
 $('roomsPrev').onclick=()=>go(-1);$('roomsNext').onclick=()=>go(1);$('roomsHear').onclick=hear;$('roomsReveal').onclick=reveal;$('roomsSound').onclick=toggleSound;$('roomsLayer').onclick=nextLayer;render();

 // Every caller of the atlas now also reaches an open room.
 const either=(mine,name)=>(...a)=>active?mine(...a):atlas[name](...a);
 const methods={attach(args){({world,scene,rig,cam}=args);atlas.attach(args)},exit:either(exit,'exit'),land:either(home,'land'),canMove:either(canMove,'canMove'),tick:either(tick,'tick'),hear:either(hear,'hear'),cyclePerch:either(go,'cyclePerch'),applyFloor:either(()=>{const q=rig.object3D.position;rig.setAttribute('position',{x:q.x,y:floor(),z:q.z})},'applyFloor')};
 window.DistrictAtlas=Object.create(atlas,{...Object.fromEntries(Object.entries(methods).map(([k,value])=>[k,{value}])),active:{get:()=>active||atlas.active},overview:{get:()=>!active&&atlas.overview},language:{get:()=>active?LANG[data().language]:atlas.language}});
 return {visit,exit,go,reveal,hear,nextLayer,get layered(){return !!data().layers},get layer(){return layer},visitStation:(s,room=0)=>visit(places.findIndex(d=>d.station===s),room),get active(){return active},get info(){return {place,stage,station:data().station,language:data().language,words:words(),revealed,studied:studied.size,places:places.length}}};
})();
