'use strict';
// Collision-checked, illustrative approach paths to the nine existing civic venues.
window.AccessTrails=(()=>{
 const T=THREE,$=id=>document.getElementById(id);let group=null,detail=null,paths=[],solids=[],stats={},enabled=true;
 const palettes=[{name:'Blue',color:'#5586a3',trim:'#c5dfdf',type:'Arena'},{name:'Amber',color:'#b89354',trim:'#f3dca7',type:'Gallery'},{name:'Green',color:'#6c9567',trim:'#d8e9ad',type:'School'},{name:'Gold and blue',color:'#365c82',trim:'#dfc16f',type:'Gallery'}];
 const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
 function seg(p,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz,t=l?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l)):0;return Math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t);}
 function clear(){group?.removeFromParent();group=detail=null;paths=[];solids=[];stats={};}
 function blocks(x,z){return enabled&&solids.some(p=>Math.hypot(x-p.x,z-p.z)<p.r);}
 function build({world,data,built,canMove,city}){
  clear();group=new T.Group();group.name='Venue approach trails';detail=new T.Group();detail.name='Optional landscaped courtyard assets';group.add(detail);world.object3D.add(group);
  stats={paths:0,metres:0,stones:0,signs:0,courtyards:0,trees:0,props:0,batches:0,parts:0};enabled=$('courtyardDetails').checked;
  const geos={box:new T.BoxGeometry(),cyl:new T.CylinderGeometry(.5,.5,1,10),sphere:new T.SphereGeometry(.5,9,6),cone:new T.ConeGeometry(.5,1,10)};
  built.push(...Object.values(geos));const mat=new T.MeshBasicMaterial({color:'#ffffff',toneMapped:false});built.push(mat);const bins=new Map();
  function part(parent,type,col,x,y,z,w,h,d,yaw=0){let key=parent.uuid+type,b=bins.get(key);if(!b){b={parent,type,list:[]};bins.set(key,b)}const o=new T.Object3D();o.position.set(x,y,z);o.scale.set(w,h,d);o.rotation.y=yaw;o.updateMatrix();b.list.push({m:o.matrix.clone(),c:new T.Color(col)});stats.parts++;}
  const box=(...a)=>part(detail,'box',...a),cyl=(...a)=>part(detail,'cyl',...a),leaf=(...a)=>part(detail,'sphere',...a),cone=(...a)=>part(detail,'cone',...a);
  function line(a,b,margin=.33){const l=dist(a,b);if(l<.001)return canMove(a[0],a[1]);const dx=(b[0]-a[0])/l,dz=(b[1]-a[1])/l,n=Math.max(1,Math.ceil(l/.42));for(let i=0;i<=n;i++){const t=i/n,x=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t;if(!canMove(x,z)||!canMove(x-dz*margin,z+dx*margin)||!canMove(x+dz*margin,z-dx*margin))return false;}return true;}
  function route(start,end){
   if(line(start,end))return [start,end];const step=1.10;const key=(a,b)=>a+','+b;
   const node=(a,b)=>[start[0]+a*step,start[1]+b*step],goal=[Math.round((end[0]-start[0])/step),Math.round((end[1]-start[1])/step)];
   const open=[{a:0,b:0,g:0,f:dist(start,end)}],cost=new Map([['0,0',0]]),parent=new Map(),closed=new Set();let last=null;
   const dirs=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
   for(let iter=0;open.length&&iter<4000;iter++){open.sort((a,b)=>b.f-a.f);const cur=open.pop(),k=key(cur.a,cur.b);if(closed.has(k))continue;closed.add(k);const p=node(cur.a,cur.b);
    if(dist(p,end)<2.3&&line(p,end)){last=k;break;}
    for(const [dx,dz] of dirs){const a=cur.a+dx,b=cur.b+dz;if(a<Math.min(0,goal[0])-17||a>Math.max(0,goal[0])+17||b<Math.min(0,goal[1])-17||b>Math.max(0,goal[1])+17)continue;const nk=key(a,b);if(closed.has(nk))continue;const q=node(a,b),g=cur.g+Math.hypot(dx,dz)*step;if(g>=(cost.get(nk)??Infinity)||!line(p,q))continue;cost.set(nk,g);parent.set(nk,k);open.push({a,b,g,f:g+dist(q,end)*1.04});}
   }
   if(!last)return null;let points=[end];for(let k=last;k;k=parent.get(k)){const [a,b]=k.split(',').map(Number);points.push(node(a,b));if(k==='0,0')break;}points.reverse();
   const smooth=[points[0]];for(let i=0;i<points.length-1;){let j=points.length-1;while(j>i+1&&!line(points[i],points[j]))j--;smooth.push(points[j]);i=j;}return smooth;
  }
  function sign(x,z,faceX,faceZ,pal,title,metres){
   const c=document.createElement('canvas');c.width=960;c.height=420;const g=c.getContext('2d');SignLanguage.paint(g,c.width,c.height,SignLanguage.venue(city,pal.type),{icon:pal.type,accent:pal.trim,footer:Math.round(metres)+' m · '+pal.name+' trail'});
   const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;const m=new T.MeshBasicMaterial({map:tex,toneMapped:false,side:T.DoubleSide}),geom=new T.PlaneGeometry(1.62,.72);built.push(tex,m,geom);
   const mesh=new T.Mesh(geom,m);mesh.position.set(x,1.34,z);mesh.rotation.y=Math.atan2(faceX-x,faceZ-z);group.add(mesh);
   part(group,'box','#725a43',x,.48,z,.12,.96,.12);part(group,'box',pal.color,x,1.01,z,.21,.12,.17);stats.signs++;
  }
  const doors=Venues.info.venues;
  for(const v of doors){const lm=data.landmarks[v.locus],start=lm.spawn.slice(),end=[v.x+Math.sin(v.yaw)*(v.d/2+1.15),v.z+Math.cos(v.yaw)*(v.d/2+1.15)],pal=palettes[Number(v.key.split('-').pop())]||palettes[0];
   const points=route(start,end);if(!points)continue;const length=points.slice(1).reduce((n,p,i)=>n+dist(points[i],p),0),samples=[];
   paths.push({key:v.key,title:v.title,locus:v.locus,color:pal.name,points,length,start,end,pal,samples});stats.paths++;stats.metres+=length;
   let total=0,next=1.15;for(let i=1;i<points.length;i++){const a=points[i-1],b=points[i],l=dist(a,b);if(l<.05)continue;const dx=(b[0]-a[0])/l,dz=(b[1]-a[1])/l;
    while(next<total+l-.12){const t=next-total,x=a[0]+dx*t,z=a[1]+dz*t;if(!samples.some(p=>dist(p,[x,z])<.90)&&!paths.slice(0,-1).some(p=>p.samples.some(q=>dist(q,[x,z])<.80))){part(group,'box',samples.length%3===0?pal.trim:pal.color,x,.064,z,.92,.07,.57,Math.atan2(dx,dz));samples.push([x,z]);stats.stones++;}next+=1.04;}total+=l;
   }
   const first=points[1],dx=first[0]-start[0],dz=first[1]-start[1],l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l;for(const side of [1,-1]){const pos=[start[0]+ux*1.4-uz*side*1.65,start[1]+uz*1.4+ux*side*1.65];if(canMove(pos[0],pos[1])){sign(pos[0],pos[1],start[0],start[1],pal,v.title,length);break;}}
   // Small raised directional bollards by the destination.
   for(const s of [-1,1]){const x=end[0]+Math.cos(v.yaw)*s*1.12,z=end[1]-Math.sin(v.yaw)*s*1.12;if(canMove(x,z)){part(group,'cyl',pal.color,x,.36,z,.22,.72,.22);part(group,'cyl',pal.trim,x,.77,z,.26,.13,.26);}}
  }
  function pathClear(x,z,r){return paths.every(p=>p.points.slice(1).every((b,i)=>seg([x,z],p.points[i],b)>r+1.05))&&data.route.slice(1).every((b,i)=>seg([x,z],data.route[i],b)>r+1.5);}
  function spot(x,z,r){return pathClear(x,z,r)&&canMove(x,z)&&Array.from({length:8},(_,j)=>canMove(x+r*Math.cos(j*Math.PI/4),z+r*Math.sin(j*Math.PI/4))).every(Boolean)&&solids.every(p=>Math.hypot(x-p.x,z-p.z)>p.r+r+1)&&!data.landmarks.some(p=>dist([x,z],p.spawn)<r+2.3||dist([x,z],p.point)<r+1.7)&&!Neighborhood.info.plots.some(p=>Math.hypot(x-p.x,z-p.z)<r+2)&&!Residents.info.people.some(p=>Math.hypot(x-p.x,z-p.z)<r+1.1)&&!InteriorWorld.info.rooms.some(p=>Math.hypot(x-p.x,z-p.z)<r+5.0)&&!LivingScenes.info.experiences.some(p=>Math.hypot(x-p.pos.x,z-p.pos.z)<r+3.5);}
  function planting(x,z,n){
   cyl('#b5a380',x,.18,z,1.55,.36,1.55);cyl('#685944',x,.385,z,1.35,.045,1.35);
   for(let j=0;j<7;j++){const a=j*2*Math.PI/7,px=x+Math.cos(a)*.46,pz=z+Math.sin(a)*.46;leaf(j%2?'#648d52':'#85a95c',px,.58,pz,.46,.44,.46);leaf(['#e7b46c','#c87376','#eee0b4'][j%3],px,.84,pz,.17,.17,.17);}
   if(city==='tahanan'){cyl('#86663f',x,1.73,z,.19,2.7,.19);for(let j=0;j<8;j++){const a=j*Math.PI/4;leaf(j%2?'#4a854f':'#719a59',x+Math.sin(a)*.74,3.12,z+Math.cos(a)*.74,.34,.17,1.62,a);}}
   else{cyl('#7c654c',x,1.28,z,.22,1.8,.22);leaf('#557a4d',x,2.52,z,1.55,1.9,1.6);leaf('#7d9b63',x+.36,2.93,z-.22,1.13,1.28,1.23);}
   solids.push({x,z,r:.8});stats.trees++;stats.courtyards++;
  }
  function benchLamp(x,z,yaw){
   box('#b1a18a',x,.075,z,1.62,.15,1.24,yaw);box('#a17b53',x,.52,z,1.38,.095,.48,yaw);box('#967047',x,.80,z-.19,1.38,.42,.09,yaw);
   for(const a of [-.5,.5])box('#3e4d4c',x+Math.cos(yaw)*a,.24,z-Math.sin(yaw)*a,.11,.42,.36,yaw);
   const X=x+.64,Z=z+.38;cyl('#394c4c',X,1.45,Z,.085,2.9,.085);box('#e3bf7d',X,2.90,Z,.27,.31,.27);cone('#42585b',X,3.13,Z,.43,.24,.43);
   solids.push({x,z,r:.76});stats.props+=2;
  }
  for(let i=0;i<data.landmarks.length;i++){const lm=data.landmarks[i];let placed=0;outer:for(const r of [6.2,8.2,10.5,13.5])for(let j=0;j<12;j++){let a=(j+i*3)*Math.PI/6,x=lm.point[0]+Math.cos(a)*r,z=lm.point[1]+Math.sin(a)*r;if(!spot(x,z,1.05))continue;planting(x,z,i);placed++;if(placed>=2)break outer;}}
  for(const p of paths){const v=doors.find(v=>v.key===p.key);for(const side of [-1,1]){for(const d of [3.5,4.7,6]){const x=p.end[0]+Math.cos(v.yaw)*side*d,z=p.end[1]-Math.sin(v.yaw)*side*d;if(spot(x,z,1.1)){benchLamp(x,z,v.yaw);break;}}}}
  for(const b of bins.values()){const mesh=new T.InstancedMesh(geos[b.type],mat,b.list.length);b.list.forEach((v,i)=>{mesh.setMatrixAt(i,v.m);mesh.setColorAt(i,v.c)});mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();b.parent.add(mesh);stats.batches++;}
  tick();$('trailStatus').textContent=stats.paths+' marked building approaches · '+Math.round(stats.metres)+' m of checked walkways · '+stats.trees+' planted details. Follow Blue, Amber, Green and Gold/Blue trails.';
 }
 function tick(){if(!detail)return;enabled=$('courtyardDetails').checked;detail.visible=enabled;}
 return {build,clear,blocks,tick,get info(){return {...stats,enabled,paths:paths.map(p=>({key:p.key,title:p.title,locus:p.locus,color:p.color,points:p.points,length:p.length,start:p.start,end:p.end,stones:p.samples.length}))}}};
})();
