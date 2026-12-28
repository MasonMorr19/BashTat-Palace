'use strict';
window.CityBlock=(()=>{
 const T=THREE,$=x=>document.getElementById(x),D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 let root=null,plan=null,rig=null,canMove=null,people=[],bus=null,doors=[],lamps=[],walkLamp=null,clock=0,busT=0,dwell=0,served=false,arrivals=0,inside=false,cafeOrder=0,colliders=[],actionCard=null,cards=[],assets=[],city='',lastHUD=0,stage='green',busStatus='',busPos=null;
 const lang={ufa:['\u0421\u04d9\u0439\u0445\u0430\u043d\u0430','\u0427\u0430\u0439\u043d\u0430\u044f','Tea house','\u0421\u04d9\u0439, \u0437\u0438\u043d\u04bb\u0430\u0440.','\u0422\u0443\u04a1\u0442\u0430\u043b\u044b\u0448'],kazan:['\u0427\u04d9\u0439\u0445\u0430\u043d\u04d9','\u0427\u0430\u0439\u043d\u0430\u044f','Tea house','\u0427\u04d9\u0439, \u0437\u0438\u043d\u04bb\u0430\u0440.','\u0422\u0443\u043a\u0442\u0430\u043b\u044b\u0448'],tahanan:['Kapihan','Tsaa','Tea house','Tsaa po.','Hintayan']};
 const mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
 function local(p){const dx=p[0]-plan.cafe[0],dz=p[1]-plan.cafe[1],y=plan.yaw;return [Math.cos(y)*dx-Math.sin(y)*dz,Math.sin(y)*dx+Math.cos(y)*dz]}
 function world(x,z,y=0){const a=plan.yaw;return {x:plan.cafe[0]+Math.cos(a)*x+Math.sin(a)*z,y,z:plan.cafe[1]-Math.sin(a)*x+Math.cos(a)*z}}
 function blocks(x,z){if(!plan||!root)return false;const p=local([x,z]);return (window.BlockDetails?.blocks(x,z)||false)||colliders.some(b=>Math.abs(p[0]-b.x)<b.w/2+.24&&Math.abs(p[1]-b.z)<b.d/2+.24)}
 function clear(){window.BlockDetails?.clear();root?.removeFromParent();root=null;plan=null;rig=null;people=[];bus=null;doors=[];lamps=[];walkLamp=null;clock=busT=dwell=arrivals=cafeOrder=0;served=false;inside=false;colliders=[];actionCard=null;cards=[];assets.forEach(a=>a.dispose());assets=[];lastHUD=0;busPos=null;}
 function valid(p,fn){if(!fn(...p.spawn)||!fn(...p.cafeDoor)||!fn(...p.cafeApproach)||!fn(...p.shelter))return false;
  for(let x of [-3.25,-1.6,0,1.6,3.25])for(let z of [-2.7,0,2.7,3.5]){let a=p.yaw,xx=p.cafe[0]+Math.cos(a)*x+Math.sin(a)*z,zz=p.cafe[1]-Math.sin(a)*x+Math.cos(a)*z;if(!fn(xx,zz))return false}
  for(let i=0;i<=12;i++)if(!fn(...mix(...p.sidewalk,i/12))||!fn(...mix(...p.drive,i/12)))return false;
  for(let i=0;i<=8;i++)if(!fn(...mix(p.cafeDoor,p.cafeApproach,i/8)))return false;return true
 }
 function build({world:wr,data,built,city:k,rig:rg,canMove:fn,card}){
  clear();city=k;rig=rg;canMove=fn;plan=(CITY_BLOCK_PLANS[k]||[]).filter(p=>p.side===1).sort((a,b)=>(a.street==='Mapped street')-(b.street==='Mapped street')||a.score-b.score).find(p=>valid(p,fn));$('visitCityBlock').disabled=!plan;$('visitBusStop').disabled=!plan;$('visitBlockCafe').disabled=!plan;$('blockOrder').disabled=true;
  if(!plan){$('cityBlockStatus').textContent='Living block pilot is available in Ufa and selected mapped Kazan locations.';return;}
  root=new T.Group();root.name='Living city block';wr.object3D.add(root);
  const geom={box:new T.BoxGeometry(),sphere:new T.SphereGeometry(1,10,8),cyl:new T.CylinderGeometry(.5,.5,1,12),skirt:new T.CylinderGeometry(.29,.5,1,12)};assets.push(...Object.values(geom));let mats=new Map();
  function mat(c,light=false,fabric=false){let key=c+light+fabric;if(mats.has(key))return mats.get(key);let m=fabric?MapSynthMaterials.make(fabric,{color:c,repeat:fabric==='cloth_neutral'?[4,4]:[3,3],strength:.23}):light?new T.MeshBasicMaterial({color:c}):new T.MeshStandardMaterial({color:c,roughness:.78});assets.push(m);mats.set(key,m);return m}
  function shape(g,type,c,x,y,z,w,h,d,light=false){const outfit=g.userData.wardrobe,fabric=MapSynthMaterials.garment(outfit,c,y);let o=new T.Mesh(geom[type],mat(c,light,fabric));o.position.set(x,y,z);o.scale.set(w,h,d);g.add(o);return o}
  const box=(g,c,x,y,z,w,h,d,light=false)=>shape(g,'box',c,x,y,z,w,h,d,light),sphere=(g,c,x,y,z,w,h,d)=>shape(g,'sphere',c,x,y,z,w,h,d),cyl=(g,c,x,y,z,w,h,d)=>shape(g,'cyl',c,x,y,z,w,h,d);
  const group=(x,z,yaw=0)=>{let g=new T.Group();g.position.set(x,0,z);g.rotation.y=yaw;root.add(g);return g};
  function sign(g,x,y,z,w,h,title,subtitle,bg='#18435b'){
   let cv=document.createElement('canvas');cv.width=1024;cv.height=320;let c=cv.getContext('2d');c.fillStyle=bg;c.fillRect(0,0,1024,320);c.strokeStyle='#ead9af';c.lineWidth=12;c.strokeRect(9,9,1006,302);c.fillStyle='#fff8da';c.textAlign='center';c.textBaseline='middle';c.font='bold 70px sans-serif';c.fillText(title,512,104,950);c.font='42px sans-serif';c.fillText(subtitle,512,222,950);let tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;let m=new T.MeshBasicMaterial({map:tx,side:T.DoubleSide}),geo=new T.PlaneGeometry(w,h),o=new T.Mesh(geo,m);o.position.set(x,y,z);g.add(o);assets.push(tx,m,geo);return o
  }
  const [ux,uz]=plan.direction,yaw=Math.atan2(ux,uz),ln=lang[k];
  // Stop shelter sits beyond the clear pedestrian corridor.
  const shelter=group(...plan.shelter,yaw);box(shelter,'#45565a',0,2.18,0,2.4,.13,4.4);for(let z of [-1.95,1.95])for(let x of [-.93,.93])cyl(shelter,'#536468',x,1.09,z,.10,2.18,.1);box(shelter,'#698e99',-.96,1.13,0,.08,1.7,4.1);box(shelter,'#af885d',-.50,.45,0,.55,.10,2.9);for(let z of [-1,1])box(shelter,'#464a49',-.50,.22,z,.38,.44,.10);sign(shelter,0,2.55,0,2.4,.64,ln[4],'BUS  40  |  MODEL ROUTE');
  const lp=group(...plan.sidewalk[0],yaw);const line=group(...plan.signal,yaw);box(line,'#e9e5d5',0,.046,0,Math.min(2.6,plan.roadWidth*.44),.014,.24);cyl(lp,'#4b5558',0,1.65,0,.12,3.3,.12);box(lp,'#243338',0,3.42,0,.38,1.14,.38);
  for(let i=0;i<3;i++){let m=new T.MeshBasicMaterial({color:'#222829'});assets.push(m);let o=new T.Mesh(geom.sphere,m);o.position.set(0,3.76-i*.34,-.23);o.scale.set(.135,.135,.075);lp.add(o);lamps.push(o)}
  box(lp,'#34434a',0,1.8,.05,.23,.53,.29);walkLamp=box(lp,'#ba4242',0,1.86,-.11,.13,.18,.03,true);
  // Colorful local bus; doors open when it dwells at the shelter.
  bus=group(...plan.drive[0],yaw);box(bus,'#b12737',0,1.22,0,2.02,1.58,6.6);box(bus,'#e4ce9e',0,2.22,0,2.04,.47,6.56);box(bus,'#264d5c',0,1.93,3.32,1.86,.58,.06);box(bus,'#264d5c',0,1.92,-3.32,1.86,.57,.06);box(bus,'#36454b',0,.39,0,1.82,.23,6.3);
  for(let side of [-1,1]){for(let z of [-2.2,-1.04,.12,1.28,2.44])box(bus,'#386575',side*1.016,1.92,z,.045,.56,.92);for(let z of [-2.12,2.12]){let wheel=cyl(bus,'#22272b',side*.96,.39,z,.70,.24,.70);wheel.rotation.z=Math.PI/2;}box(bus,'#f4d99a',side*.62,.92,3.35,.36,.17,.08,true);box(bus,'#bc3636',side*.62,.90,-3.35,.33,.17,.08,true)}
  for(let z of [.75,1.28])doors.push(box(bus,'#557d89',-1.034,1.38,z,.05,1.28,.48));
  sign(bus,0,2.3,3.36,1.3,.35,'40','CITY WALK','#20333b');
  // Pedestrians use the tested sidewalk corridor, never the street centerline.
  const coats=['#a55549','#566e82','#9a815d','#6d7760','#654c73','#d2a45e'],skin=['#c99570','#e6c39f','#bd8665','#9d6d53'];
  for(let i=0;i<6;i++){let g=group(...plan.sidewalk[0],yaw),outfit=NPCWardrobe.record(city+'-block-'+i,NPCWardrobe.profile(city,['Commuter','Shopper','Student','Visitor','Teacher','Visitor'][i],i===4?6:i,i%2===0?'woman':'man','walking')),c=outfit.color,parts=[];g.userData.wardrobe=outfit;box(g,c,0,1.14,0,.43,.62,.24);sphere(g,skin[i%skin.length],0,1.57,0,.20,.235,.20);sphere(g,'#463a32',0,1.69,-.025,.21,.10,.20);
   for(let side of [-1,1]){let arm=new T.Group();arm.position.set(side*.27,1.37,0);g.add(arm);arm.userData.wardrobe=outfit;box(arm,c,0,-.19,0,.15,.41,.15);let leg=new T.Group();leg.position.set(side*.115,.83,0);g.add(leg);leg.userData.wardrobe=outfit;box(leg,outfit.leg,0,-.33,0,.16,.65,.17);box(leg,outfit.shoe,0,-.70,.06,.17,.13,.27);parts.push({arm,leg,side})}NPCWardrobe.decorate((t,col,x,y,z,w,h,d,rz=0)=>{const o=shape(g,t,col,x,y,z,t==='sphere'?w/2:w,t==='sphere'?h/2:h,t==='sphere'?d/2:d);o.rotation.z=rz},outfit,1.78,{moving:true});people.push({g,parts,i,wardrobe:outfit})}
  // A walk-through cafe with a real opening, chairs, counter and language activity.
  const cf=group(...plan.cafe,plan.yaw),wall='#d8c8a9',wood='#77543b',accent='#8d4d37';
  function solid(x,z,w,d){colliders.push({x,z,w,d})}
  box(cf,'#c3a17a',0,.055,0,6.6,.11,5.5);box(cf,wall,0,1.46,-2.68,6.6,2.92,.18);solid(0,-2.68,6.6,.18);
  for(let s of [-1,1]){box(cf,wall,s*3.22,1.46,0,.18,2.92,5.38);solid(s*3.22,0,.18,5.38);box(cf,wall,s*2.03,1.46,2.68,2.36,2.92,.18);solid(s*2.03,2.68,2.36,.18);box(cf,'#7394a0',s*2.02,1.66,2.79,1.68,1.09,.04);for(let t of [-.55,0,.55])box(cf,wood,s*2.02+t,1.66,2.82,.065,1.11,.04);}
  box(cf,wall,0,2.65,2.68,1.70,.53,.18);box(cf,accent,0,3.02,0,6.86,.20,5.74);box(cf,'#9f593e',0,2.66,3.00,6.50,.15,.74);for(let i=0;i<13;i++)box(cf,i%2?'#d9c293':'#8f4538',-2.99+i*.50,2.57,3.34,.49,.16,.07);
  sign(cf,0,2.94,2.86,3.7,.63,ln[0],ln[1]+'  /  '+ln[2],'#4b4437');
  box(cf,wood,-2.08,.58,-1.42,1.6,1.10,1.7);solid(-2.08,-1.42,1.6,1.7);box(cf,'#eee0bf',-2.08,1.13,-1.42,1.72,.10,1.8);for(let x of [-2.5,-2.1,-1.7]){cyl(cf,'#e6ddc6',x,1.28,-1.42,.18,.20,.18);cyl(cf,'#9a6438',x,1.38,-1.42,.14,.012,.14)}
  for(let z of [-1.35,.9]){box(cf,wood,1.87,.76,z,1.1,.11,.78);solid(1.87,z,1.1,.78);box(cf,wood,1.87,.38,z,.13,.76,.13);for(let q of [-.73,.73]){box(cf,'#93694d',1.87,.44,z+q,.44,.09,.43);box(cf,'#ac7d60',1.87,.74,z+q+.18,.44,.48,.08);solid(1.87,z+q,.44,.43)}cyl(cf,'#eadbc0',1.87,.9,z,.18,.18,.18)}
  for(let x of [-1.6,1.6])sphere(cf,'#ffcd89',x,2.73,-.4,.17,.10,.17);
  cyl(cf,'#d7e5db',-1.62,1.28,-.92,.24,.19,.24);for(let x of [-1.68,-1.57])for(let z of [-.95,-.88])box(cf,'#fff8e8',x,1.39,z,.075,.07,.075);
  sign(cf,-1.9,1.85,-2.56,1.7,.63,ln[3],'Tea, please','#305145');
  const door=card(world(.9,3.4,1.35),ln[2],[ln[0],'Walk in or select','Order a cup of tea'],()=>enter(),'interiorDoorBlock');door.e.setAttribute('scale','0.48 0.48 0.48');
  actionCard=card(world(0,-1.6,1.4),'Order tea',[ln[3],'Tea, please','Select to order'],order,'interiorActionBlock');actionCard.e.setAttribute('scale','0.55 0.55 0.55');let exit=card(world(0,2.25,1.4),'Return to street',['Select to step outside'],leave,'interiorExitBlock');exit.e.setAttribute('scale','0.48 0.48 0.48');cards.push(door,actionCard,exit);
  // Short paving connection from sidewalk to cafe door, raised above grass only.
  let p=plan.cafeDoor,q=plan.cafeApproach,L=D(p,q),g=group((p[0]+q[0])/2,(p[1]+q[1])/2,Math.atan2(q[0]-p[0],q[1]-p[1]));box(g,'#c3b8a1',0,.024,0,1.35,.035,L);
  $('visitCityBlock').onclick=visit;$('visitBusStop').onclick=visit;$('visitBlockCafe').onclick=nearCafe;$('blockOrder').onclick=order;$('cityBlockStatus').textContent=plan.street+' | pilot block: bus, six pedestrians and tea house.';busStatus='Approaching';BlockDetails.build({root,plan,data,bus,shelter,cf,people,city:k,canMove:fn,card,group});
 }
 function go(p,face){if(!plan||!rig||!canMove(...p))return false;if(Venues.inside)Venues.leave(false);const y=rig.object3D.position.y;rig.setAttribute('position',{x:p[0],y,z:p[1]});if(face){rig.setAttribute('rotation',{x:0,y:Math.atan2(-(face[0]-p[0]),-(face[1]-p[1]))*180/Math.PI,z:0})}return true}
 function visit(){return plan?go(plan.spawn,plan.busStop):false}
 function nearCafe(){return plan?go(plan.cafeDoor,plan.cafe):false}
 function enter(){if(!plan||!rig)return false;let p=rig.object3D.position;if(D([p.x,p.z],plan.cafeDoor)>5)return false;let w=world(0,1.95);let ok=go([w.x,w.z],plan.cafe);if(ok)inside=true;return ok}
 function leave(){if(!plan)return false;let ok=nearCafe();if(ok)inside=false;return ok}
 function order(){if(!inside)return false;cafeOrder++;actionCard?.draw('Tea is ready',[lang[city][3],'Tea, please','Order '+cafeOrder]);SceneSound.cue('cafe');SpeechShelf.autoPhrase(lang[city][3],({ufa:'сәй',kazan:'чәй',tahanan:'tsaa'})[city],castVoice('Barista','woman'));BlockDetails.order();SensoryTrail.pulse('action');return true}
 function signalStop(q){if(!plan)return false;let s=plan.signal,d=plan.direction,dx=q.x-s[0],dz=q.z-s[1],along=dx*d[0]+dz*d[1],across=Math.abs(dx*d[1]-dz*d[0]);return stage!=='green'&&across<3.5&&along>=-5.5&&along<-.5&&q.dx*d[0]+q.dz*d[1]>.6}
 function busBlocks(q){if(!busPos||!bus?.visible)return false;const d=plan.direction,dx=busPos[0]-q.x,dz=busPos[1]-q.z;return Math.abs(dx*d[1]-dz*d[0])<1.65&&dx*d[0]+dz*d[1]>0&&dx*d[0]+dz*d[1]<6&&q.dx*d[0]+q.dz*d[1]>.6}
 function tick(dt,p,motion){if(!plan||!root)return;let c=local([p.x,p.z]);inside=Math.abs(c[0])<3.11&&Math.abs(c[1])<2.6&&!Venues.inside;root.visible=!Venues.inside&&(inside||Math.hypot(p.x-plan.spawn[0],p.z-plan.spawn[1])<170);
  if(motion){clock+=dt;let t=clock%28;stage=t<15?'green':t<18?'amber':'red';const active=stage==='red'?0:stage==='amber'?1:2;for(let i=0;i<lamps.length;i++)lamps[i].material.color.set(i===active?['#f04437','#ffbd39','#40e471'][i]:'#293437');walkLamp?.material.color.set(stage==='red'?'#46d572':'#c84b43');
   let len=D(...plan.drive),stopFrac=D(plan.drive[0],plan.busStop)/len;
   if(dwell>0){dwell=Math.max(0,dwell-dt);busStatus='Stopped - doors open';for(let i=0;i<doors.length;i++)doors[i].position.z=(i?.1:1.9);if(dwell===0){served=true;arrivals++;}}
   else{for(let i=0;i<doors.length;i++)doors[i].position.z=.75+i*.53;busStatus=busT<stopFrac?'Approaching stop':'Departing';let next=busT+dt*4.5/len;if(!served&&next>=stopFrac){busT=stopFrac;dwell=({Morning:6,Midday:8,Evening:10,Quiet:12})[window.DailyLife?.info?.phase]||7;}else if(next>1){busT=-.16;served=false;}else busT=next;}
   bus.visible=busT>=0;busPos=mix(...plan.drive,Math.max(0,busT));bus.position.set(busPos[0],0,busPos[1]);
   let pl=D(...plan.sidewalk);for(const {g,parts,i} of people){let phase=(clock*(.85+i%3*.17)/(pl*2)+i/6)%1,forward=phase<.5,f=forward?phase*2:2-phase*2,q=mix(...plan.sidewalk,f);g.position.set(q[0],0,q[1]);g.rotation.y=Math.atan2(plan.direction[0],plan.direction[1])+(forward?0:Math.PI);let a=Math.sin(clock*5+i*1.7)*.36;for(let {arm,leg,side} of parts){arm.rotation.x=a*side;leg.rotation.x=-a*side;}}
  }
  BlockDetails.tick(dt,{clock,stage,busT,dwell,served,arrivals,busStatus,busPos,inside,motion,p});
  if(performance.now()-lastHUD>300){lastHUD=performance.now();$('blockLiveStatus').textContent='Signal '+stage.toUpperCase()+' | Bus: '+busStatus+' | Trips '+arrivals+' | '+(inside?'Inside tea house':'Outside');$('blockOrder').disabled=!inside}
 }
 return {build,clear,blocks,tick,visit,nearCafe,enter,leave,order,signalStop,busBlocks,get inside(){return inside},get info(){return {available:!!plan,street:plan?.street,city,spawn:plan?.spawn,cafeDoor:plan?.cafeDoor,cafe:plan?.cafe,cafeYaw:plan?.yaw,shelter:plan?.shelter,direction:plan?.direction,bus:busPos,busStatus,dwell,arrivals,signal:stage,people:people.length,peoplePositions:people.map(p=>[p.g.position.x,p.g.position.z]),inside,orders:cafeOrder}}};
})();

