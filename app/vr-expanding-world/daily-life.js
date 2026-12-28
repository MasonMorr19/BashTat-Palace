'use strict';
window.DailyLife=(()=>{
 const T=THREE,$=id=>document.getElementById(id),lang={ufa:'ba',kazan:'tt',tahanan:'tl'};
 const phases=[
  {name:'Morning · 08:00',short:'Morning',walkers:12,open:[0,1,2],light:'day'},
  {name:'Midday · 12:30',short:'Midday',walkers:18,open:[0,1,2],light:'day'},
  {name:'Evening · 17:30',short:'Evening',walkers:10,open:[0,2],light:'gold'},
  {name:'Quiet hours · 20:00',short:'Quiet',walkers:4,open:[0],light:'blue'}
 ];
 const modes=['auto','morning','midday','evening','quiet'];
 let root=null,rig=null,city='',clock=0,walkers=[],vendors=[],meshes={},assets=[],paths=[],lastPaint=-1,lastPhase=-1,lastHud=-1,settings=null;
 const tmp=new T.Object3D(),colors=['#47717a','#b58655','#785a77','#536744','#ae7668','#3c586d','#a9a69a','#735344'];
 const skin=['#c99570','#e3b98e','#aa7755','#d0a486','#947058','#e6c5ad'];
 const roleNames={ufa:['Commuter','Teacher','Shopper','Student','Visitor'],kazan:['Visitor','Commuter','Shopper','Student','Teacher'],tahanan:['Shopper','Commuter','Student','Vendor','Visitor']};
 const roles=['tea','book','market'];
 const humanCap=21;
 function phase(){let k=$('dailyMode').value;return k==='auto'?Math.floor(clock/90)%4:Math.max(0,modes.indexOf(k)-1)}
 function clear(){for(const v of vendors)v.panel?.release();root?.removeFromParent();for(const a of assets)a.dispose();root=null;rig=null;walkers=[];vendors=[];meshes={};assets=[];paths=[];lastPaint=-1;lastPhase=-1;lastHud=-1}
 function pointInTri(x,z,a){let [ax,az,bx,bz,cx,cz]=a,ab=(bx-ax)*(z-az)-(bz-az)*(x-ax),bc=(cx-bx)*(z-bz)-(cz-bz)*(x-bx),ca=(ax-cx)*(z-cz)-(az-cz)*(x-cx);return (ab>=-1e-6&&bc>=-1e-6&&ca>=-1e-6)||(ab<=1e-6&&bc<=1e-6&&ca<=1e-6)}
 function pavementIndex(city){
  const arr=ROAD_SURFACES[city].pavement,grid=new Map(),size=12;
  for(let i=0;i+5<arr.length;i+=6){const a=arr.slice(i,i+6),xmin=Math.floor(Math.min(a[0],a[2],a[4])/size),xmax=Math.floor(Math.max(a[0],a[2],a[4])/size),zmin=Math.floor(Math.min(a[1],a[3],a[5])/size),zmax=Math.floor(Math.max(a[1],a[3],a[5])/size);for(let x=xmin;x<=xmax;x++)for(let z=zmin;z<=zmax;z++){let k=x+','+z,bin=grid.get(k);if(!bin){bin=[];grid.set(k,bin)}bin.push(a)}}
  return (x,z)=>(grid.get(Math.floor(x/size)+','+Math.floor(z/size))||[]).some(a=>pointInTri(x,z,a));
 }
 function roadPaths(data,canMove){
  const onPavement=pavementIndex(city),near=(x,z)=>Math.min(...data.landmarks.map(l=>Math.hypot(x-l.point[0],z-l.point[1]))),block=CityBlock.info;
  const seg=[];
  for(const w of ROAD_NETWORK[city].ways){if(!RoadNetwork.motorKind(w.kind)||!Number.isFinite(w.width))continue;
    for(let i=1;i<w.points.length;i++){let a=w.points[i-1],b=w.points[i],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<9)continue;let ux=dx/l,uz=dz/l;
     for(let side of [-1,1]){let off=side*(w.width/2+.9),x0=a[0]-uz*off,z0=a[1]+ux*off,run=[];
       function flush(){if(run.length>=9){const A=run[0],B=run.at(-1),ll=Math.hypot(B[0]-A[0],B[1]-A[1]);if(ll>=8){seg.push({a:A,b:B,len:ll,dx:ux,dz:uz,name:w.name||'Local sidewalk',distance:near((A[0]+B[0])/2,(A[1]+B[1])/2)})}}run=[]}
       for(let t=1.5;t<l-1.5;t+=1){let x=x0+ux*t,z=z0+uz*t,n=near(x,z);if(n<105&&onPavement(x,z)&&canMove(x,z)&&(!block.spawn||Math.hypot(x-block.spawn[0],z-block.spawn[1])>24)){run.push([x,z]);if(run.length>=36)flush()}else flush()}flush()
     }
    }
  }
  seg.sort((a,b)=>a.distance-b.distance||b.len-a.len);
  const chosen=[];for(const s of seg){const x=(s.a[0]+s.b[0])/2,z=(s.a[1]+s.b[1])/2;if(chosen.some(p=>Math.hypot(x-(p.a[0]+p.b[0])/2,z-(p.a[1]+p.b[1])/2)<10))continue;chosen.push(s);if(chosen.length===18)break}
  return chosen
 }
 function mesh(type,geo,mat){const m=new T.InstancedMesh(geo,mat,humanCap*40);m.count=0;m.frustumCulled=false;m.instanceMatrix.setUsage(T.DynamicDrawUsage);root.add(m);meshes[type]=m;assets.push(geo)}
 function initMeshes(){const mat=new T.MeshBasicMaterial({color:'white',toneMapped:false});assets.push(mat);const setup=(suffix,m)=>{mesh('box'+suffix,new T.BoxGeometry(),m);mesh('sphere'+suffix,new T.SphereGeometry(.5,9,6),m);mesh('cyl'+suffix,new T.CylinderGeometry(.5,.5,1,7),m);mesh('skirt'+suffix,new T.CylinderGeometry(.29,.5,1,12),m)};setup('',mat);if(MapSynthMaterials.enabled){const f=MapSynthMaterials.make('cloth_neutral',{repeat:[4,4],strength:.23});assets.push(f);setup('_cloth_neutral',f);const leather=MapSynthMaterials.make('leather_neutral',{repeat:[3,3],strength:.23}),velvet=MapSynthMaterials.make('velvet_neutral',{repeat:[3,3],strength:.18});assets.push(leather,velvet);mesh('box_leather_neutral',new T.BoxGeometry(),leather);mesh('cyl_leather_neutral',new T.CylinderGeometry(.5,.5,1,7),leather);mesh('cyl_velvet_neutral',new T.CylinderGeometry(.5,.5,1,7),velvet);mesh('sphere_velvet_neutral',new T.SphereGeometry(.5,9,6),velvet)}}
 function part(type,p,c,x,y,z,w,h,d,rx=0,rz=0){const kind=MapSynthMaterials.garment(p.wardrobe,c,y),m=meshes[type+'_'+kind]||meshes[type],index=m.count++;if(index>=m.instanceMatrix.count){m.count--;return}let u=Math.cos(p.yaw),v=Math.sin(p.yaw);tmp.position.set(p.x+u*x+v*z,y*p.scale,p.z-v*x+u*z);tmp.rotation.set(rx,p.yaw,rz,'YXZ');tmp.scale.set(w*p.scale,h*p.scale,d*p.scale);tmp.updateMatrix();m.setMatrixAt(index,tmp.matrix);m.setColorAt(index,new T.Color(c))}
 function model(p,i,walk){
  let s=skin[i%skin.length],c=p.wardrobe.color,leg=p.wardrobe.leg,shoe=p.wardrobe.shoe,stride=walk?Math.sin(clock*5+i*1.7)*.38:0,b=(...a)=>part('box',p,...a),sp=(...a)=>part('sphere',p,...a),cy=(...a)=>part('cyl',p,...a);
  cy(c,0,1.10,0,.40,.61,.27);sp(c,0,1.31,0,.45,.19,.30);cy(s,0,1.42,0,.12,.14,.14);sp(s,0,1.61,.02,.24,.30,.24);sp('#463932',0,1.71,-.015,.245,.14,.24);
  
  
  for(let side of [-1,1]){const a=stride*side;cy(leg,side*.105,.43,Math.sin(a)*.16,.135,.78,.14,a);b(shoe,side*.105,.07,Math.sin(a)*.32+.07,.18,.12,.28);cy(c,side*.25,1.09,-Math.sin(a)*.11,.12,.44,.12,-a);sp(s,side*.25,.83,-Math.sin(a)*.22,.11,.14,.11)}
  NPCWardrobe.decorate((t,col,x,y,z,w,h,d,rz=0)=>part(t,p,col,x,y,z,w,h,d,0,rz),p.wardrobe,1.77,{moving:walk});if(p.type==='vendor'){}
  else if(i%3===0){b('#917a50',.35,.63,.03,.23,.26,.20);b('#d0b17f',.35,.80,.03,.03,.12,.12)}
  else if(i%3===1){b('#4c5862',0,1.12,-.19,.32,.38,.19)}
  else{b('#75523a',.32,.68,.01,.15,.29,.32)}
 }
 function visibleMode(){return $('dailyEnabled').checked&&$('detailMode').value!=='classic'&&!Venues.inside&&!CityBlock.inside&&!SensoryTrail.info.scenic}
 function chooseVendor(v){if(!rig||!visibleMode()||!phases[phase()].open.includes(v.k)||Math.hypot(v.x-rig.object3D.position.x,v.z-rig.object3D.position.z)>5.5)return false;
  let concept=PALACE_SPEECH.bank.find(x=>x.gloss===v.word),term=concept?.words?.[lang[city]];
  if(!term||!SpeechShelf.exact(lang[city],term)){$('dailyStatus').textContent='No exact recording yet for this vendor.';return false}
  v.panel.draw(v.title,[term,'Select to hear again']);
  SpeechShelf.playWords([term],lang[city],castVoice(v.title,v.wardrobe.gender));
  $('dailyStatus').textContent=v.title+': '+term+' · '+v.word;return true
 }
 function build({world,data,canMove,city:k,rig:player,card}){
  clear();city=k;rig=player;root=new T.Group();root.name='Daily street life';world.object3D.add(root);initMeshes();
  paths=roadPaths(data,canMove);walkers=paths.map((p,i)=>({path:p,t:p.len*(.2+(i%5)*.12),dir:i%2?1:-1,pause:0,speed:.95+(i%5)*.08,scale:.91+(i%4)*.04,x:p.a[0],z:p.a[1],yaw:0,coat:colors[i%colors.length],type:roleNames[city][i%5]}));walkers.forEach((w,i)=>w.wardrobe=NPCWardrobe.record(city+'-walker-'+i,NPCWardrobe.profile(city,w.type,i,i%2===0?'woman':'man','walking')));
  for(const p of Neighborhood.info.plots.filter(p=>p.i>=0&&p.i<=2)){
   const title=['Tea vendor','Bookseller','Market vendor'][p.i],v={k:p.i,word:roles[p.i],title,x:p.x-p.fx*1.44,z:p.z-p.fz*1.44,yaw:p.yaw,coat:colors[(p.i+2)%colors.length],scale:.96,type:'vendor',panel:null};
   v.wardrobe=NPCWardrobe.record(city+'-vendor-'+p.i,NPCWardrobe.profile(city,title,p.i,'unspecified','vendor'));v.panel=card({x:p.x+p.fx*.77,y:2.94,z:p.z+p.fz*.77},title,['Open · hear a word'],()=>chooseVendor(v),'wayMenuDailyVendor-'+p.i);
   v.panel.e.setAttribute('scale','0.26 0.26 0.26');vendors.push(v)
  }
  $('dailyMode').onchange=()=>{lastPhase=-1;lastPaint=-1};$('dailyLighting').onchange=()=>{lastPhase=-1};$('dailyEnabled').onchange=()=>{lastPaint=-1};
  update(0,rig.object3D.position,false)
 }
 function cycle(){const x=$('dailyMode');x.value=modes[(modes.indexOf(x.value)+1)%modes.length];lastPhase=-1;lastPaint=-1;return true}
 function update(dt,p,motion){
  if(!root)return;if(motion)clock+=dt;let ph=phase(),f=phases[ph],enabled=visibleMode();
  root.visible=enabled;
  if(ph!==lastPhase){lastPhase=ph;if($('dailyLighting').checked){let x=$('streetLight');if(x.value!==f.light){x.value=f.light;x.onchange?.()}}lastPaint=-1;}
  const limit=Math.min(walkers.length,f.walkers,Number($('dailyDensity').value));
  let n=0;for(let i=0;i<walkers.length;i++){let w=walkers[i],q=w.path;let ox=q.a[0]+q.dx*w.t,oz=q.a[1]+q.dz*w.t;
   if(motion&&enabled&&i<limit){if(w.pause>0)w.pause=Math.max(0,w.pause-dt);else if(Math.hypot(ox-p.x,oz-p.z)>1.45){w.t+=w.dir*w.speed*dt;if(w.t<0||w.t>q.len){w.t=Math.max(0,Math.min(w.t,q.len));w.dir*=-1;w.pause=1.2+i%3*.6}}}
   w.x=q.a[0]+q.dx*w.t;w.z=q.a[1]+q.dz*w.t;w.yaw=Math.atan2(w.dir*q.dx,w.dir*q.dz);if(i<limit&&Math.hypot(w.x-p.x,w.z-p.z)<75)n++;
  }
  const activeV=vendors.filter(v=>f.open.includes(v.k));for(const v of vendors){let show=enabled&&activeV.includes(v)&&Math.hypot(v.x-p.x,v.z-p.z)<9&&Neighborhood.info.visible;if(v.panel?.e?.object3D){v.panel.e.object3D.visible=show;v.panel.e.classList.toggle('interactable',show)}}
  let now=performance.now();if(now-lastPaint>69||lastPaint<0){lastPaint=now;for(const m of Object.values(meshes))m.count=0;if(enabled){for(let i=0;i<limit;i++){let w=walkers[i];if(Math.hypot(w.x-p.x,w.z-p.z)<75)model(w,i,motion&&w.pause<=0&&Math.hypot(w.x-p.x,w.z-p.z)>1.45)}for(const v of activeV)if(Neighborhood.info.visible&&Math.hypot(v.x-p.x,v.z-p.z)<50)model(v,18+v.k,false)}for(const m of Object.values(meshes)){m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true}}
  if(now-lastHud>450||lastHud<0){lastHud=now;$('dailyInfo').textContent=f.name+' · '+(enabled?n:0)+' nearby walkers · '+(enabled?activeV.length:0)+' open stalls · '+paths.length+' sampled sidewalk paths';if(!enabled)$('dailyInfo').textContent+=' · Street life hidden in quiet/scenic or indoor view';}
 }
 return {build,clear,update,cycle,get info(){return {phase:phases[phase()].short,mode:$('dailyMode').value,walkers:walkers.length,paths:paths.length,vendors:vendors.length,activeVendors:phases[phase()].open.length,wardrobes:[...walkers,...vendors].map(p=>p.wardrobe)}}}
})();
