'use strict';
window.GrandHall=(()=>{
 const T=THREE,enabledCities=['kazan','ufa','tahanan'];let info={available:false};
 const themes={
  kazan:{title:'Kazan Grand Heritage Hall',wall:'#eee6d8',stone:'#e3dbca',base:'#b6aa96',trim:'#1f7181',roof:'#2c6870',wood:'#644e38',gold:'#d8b368',floor:'#d2c5b0',vault:'#24626d',w:26,d:34,iw:28,id:40,pointed:true},
  ufa:{title:'Ufa Grand Cultural Hall',wall:'#d9bd92',stone:'#ceb18b',base:'#a68b67',trim:'#3c766c',roof:'#6a4931',wood:'#62442d',gold:'#ddb45f',floor:'#d2b58d',vault:'#744e32',w:27,d:33,iw:28,id:40,pointed:false},
  tahanan:{title:'Tahanan Grand Heritage Hall',wall:'#dcc4a1',stone:'#c8b698',base:'#9a896f',trim:'#9a6946',roof:'#8b4837',wood:'#533624',gold:'#d0a45b',floor:'#d0af88',vault:'#69472c',w:22,d:29,iw:26,id:36,pointed:false}};
 const local=(x,z,cx,cz,yaw)=>[Math.cos(yaw)*(x-cx)-Math.sin(yaw)*(z-cz),Math.sin(yaw)*(x-cx)+Math.cos(yaw)*(z-cz)];
 const world=(x,z,cx,cz,yaw)=>[cx+Math.cos(yaw)*x+Math.sin(yaw)*z,cz-Math.sin(yaw)*x+Math.cos(yaw)*z];
 function clip(a,b,hx,hz){let lo=0,hi=1;for(let i=0;i<2;i++){const h=i?hz:hx,v=b[i]-a[i];if(Math.abs(v)<1e-9){if(Math.abs(a[i])>h)return false;continue}let p=(-h-a[i])/v,q=(h-a[i])/v;if(p>q)[p,q]=[q,p];lo=Math.max(lo,p);hi=Math.min(hi,q);if(lo>hi)return false}return true}
 function reset(){info={available:false}}
 function findSite(city,data,streetMove,venues){
  if(!enabledCities.includes(city))return null;const t=themes[city],segments=[];
  for(const way of ROAD_NETWORK[city].ways){if(!Array.isArray(way.points))continue;const margin=(Number.isFinite(way.width)?way.width/2:1.1)+2.2;for(let i=1;i<way.points.length;i++)segments.push({a:way.points[i-1],b:way.points[i],margin})}
  for(let i=1;i<data.route.length;i++)segments.push({a:data.route[i-1],b:data.route[i],margin:3});
  const bounds=(a,b)=>[Math.min(a[0],b[0]),Math.max(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[1],b[1])];
  for(const s of segments)s.bb=bounds(s.a,s.b);
  const blocks=data.buildings.flatMap(b=>b.points.map((a,i)=>({a,b:b.points[(i+1)%b.points.length]})));for(const s of blocks)s.bb=bounds(s.a,s.b);
  const points=[...Neighborhood.info.plots.map(p=>({x:p.x,z:p.z,r:3.4})),...Residents.info.people.map(p=>({x:p.x,z:p.z,r:1.2})),...InteriorWorld.info.rooms.map(p=>({x:p.x,z:p.z,r:5.3})),...LivingScenes.info.experiences.map(p=>({x:p.pos.x,z:p.pos.z,r:4.2})),...data.landmarks.flatMap(p=>[{x:p.spawn[0],z:p.spawn[1],r:3},{x:p.point[0],z:p.point[1],r:3}]),...venues.map(p=>({x:p.x,z:p.z,r:Math.hypot(p.w,p.d)/2+1.6}))];
  let tried=0;const candidates=city==='tahanan'?[3,2,0,5,1,4,6]:[2,0,3,4,1,6,5];
  for(const scale of [1,.88,.76])for(const locus of candidates){let lm=data.landmarks[locus];for(const r of [27,35,43,55,70,88,108])for(let i=0;i<28;i++){
   let th=i*Math.PI*2/28+city.length*.13,x=lm.point[0]+Math.cos(th)*r,z=lm.point[1]+Math.sin(th)*r,w=t.w*scale,d=t.d*scale,yaw=Math.atan2(lm.point[0]-x,lm.point[1]-z),hx=w/2+1,hz=d/2+1,rad=Math.hypot(hx,hz);tried++;
   if(Math.abs(x)+rad>data.extentMeters[0]/2-2||Math.abs(z)+rad>data.extentMeters[1]/2-2||!streetMove(x,z))continue;
   if(points.some(p=>{const q=local(p.x,p.z,x,z,yaw);return Math.abs(q[0])<hx+p.r&&Math.abs(q[1])<hz+p.r}))continue;
   function overlaps(s,extra){let [x0,x1,z0,z1]=s.bb;let max=rad+extra;if(x1<x-max||x0>x+max||z1<z-max||z0>z+max)return false;return clip(local(...s.a,x,z,yaw),local(...s.b,x,z,yaw),hx+extra,hz+extra)}
   if(segments.some(s=>overlaps(s,s.margin))||blocks.some(s=>overlaps(s,.35)))continue;
   let good=true,samples=0;for(let u=-hx;u<=hx+.01&&good;u+=2.5)for(let v=-hz;v<=hz+.01;v+=2.5){samples++;if(!streetMove(...world(u,v,x,z,yaw))){good=false;break}}if(!good)continue;
   const entrance=world(0,d/2+2.2,x,z,yaw);if(!streetMove(...entrance)||!streetMove(...world(0,d/2+4,x,z,yaw)))continue;
   info={available:true,city,title:t.title,site:{x,z,yaw,w,d,locus,entrance,roadClear:true,footprintSamples:samples,tried},windows:0,ribs:0,columns:0,people:0,glows:0,parts:0,batches:0,balconyHeight:4.3};return {x,z,yaw,w,d,locus,entrance,iw:t.iw,id:t.id,title:t.title}
  }}
  info={available:false,city,reason:'No clear lot in current mapped extent',tried};return null
 }
 function builder(parent,built,city){
  const c=themes[city],geos={box:new T.BoxGeometry(),cyl:new T.CylinderGeometry(.5,.5,1,16),cone:new T.ConeGeometry(.5,1,16),sphere:new T.SphereGeometry(.5,12,8)},mats=new Map(),bins=new Map(),tmp=new T.Object3D();built.push(...Object.values(geos));
  function m(key){if(mats.has(key))return mats.get(key);let material;
   if(key==='floor'&&MapSynthMaterials.enabled)material=MapSynthMaterials.make('cobblestone_square',{color:c.floor,strength:.24,repeat:[12,16]});
   else if(key==='plinth'&&MapSynthMaterials.enabled)material=MapSynthMaterials.make('old_stone_wall',{color:c.base,strength:.30,repeat:[3,1]});
   else if(key==='woodgrain'&&MapSynthMaterials.enabled)material=MapSynthMaterials.make('pine_bark',{color:'#c8ae8d',strength:.18,repeat:[1,3]});
   else material=new T.MeshStandardMaterial({color:c[key]||key||'#ffffff',roughness:key==='gold'?.42:key==='floor'?.63:.83,metalness:key==='gold'?.16:0,toneMapped:false});
   built.push(material);mats.set(key,material);return material
  }
  function part(type,col,x,y,z,w,h,d,rx=0,ry=0,rz=0){const key=type+'|'+col;let b=bins.get(key);if(!b){b={type,col,items:[]};bins.set(key,b)}tmp.position.set(x,y,z);tmp.scale.set(w,h,d);tmp.rotation.set(rx,ry,rz,'YXZ');tmp.updateMatrix();b.items.push(tmp.matrix.clone());info.parts++}
  function beam(col,a,b,thick,depth=thick){let dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],len=Math.hypot(dx,dy,dz);if(len<.001)return;const key='box|'+col;let bin=bins.get(key);if(!bin){bin={type:'box',col,items:[]};bins.set(key,bin)}tmp.position.set((a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2);tmp.scale.set(len+.04,thick,depth);tmp.quaternion.setFromUnitVectors(new T.Vector3(1,0,0),new T.Vector3(dx,dy,dz).normalize());tmp.updateMatrix();bin.items.push(tmp.matrix.clone());info.parts++}
  const B=(...a)=>part('box',...a),C=(...a)=>part('cyl',...a),S=(...a)=>part('sphere',...a),Q=(...a)=>part('cone',...a);
  function flush(){for(const b of bins.values()){const mesh=new T.InstancedMesh(geos[b.type],m(b.col),b.items.length);b.items.forEach((v,i)=>mesh.setMatrixAt(i,v));mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();parent.add(mesh);info.batches++}}
  return {B,C,S,Q,part,beam,flush,material:m}
 }
 function archFrame(b,x,y,z,w,h,pointed,col='stone',depth=.25,width=.22,yaw=0){const pts=GrandHallGlass.archPoints(w,h,pointed),transform=p=>[x+Math.cos(yaw)*p[0],y+p[1],z-Math.sin(yaw)*p[0]];for(let i=1;i<pts.length;i++)b.beam(col,transform(pts[i-1]),transform(pts[i]),width,depth)}
 function sign(parent,built,city,title,x,y,z){const cv=document.createElement('canvas');cv.width=1024;cv.height=220;const g=cv.getContext('2d');g.fillStyle='#183c48';g.fillRect(0,0,1024,220);g.strokeStyle='#dfbc69';g.lineWidth=9;g.strokeRect(10,10,1004,200);g.fillStyle='#ffe7a9';g.textAlign='center';g.textBaseline='middle';g.font='bold 43px Georgia';g.fillText(title,512,75,950);g.font='32px sans-serif';g.fillText(SignLanguage.venue(city,'Gallery')[0]+' / HERITAGE HALL',512,151,950);const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;const m=new T.MeshBasicMaterial({map:t,toneMapped:false});const gg=new T.PlaneGeometry(8.2,1.76);const o=new T.Mesh(gg,m);o.position.set(x,y,z);parent.add(o);built.push(t,m,gg)}
 function exterior(v,parent,built,city){
  const t=themes[city],{w,d}=v,h=10.6,rise=4,b=builder(parent,built,city),{B,C,S,Q,beam}=b;const fw=w/2,fd=d/2,front=fd+.17;
  B('base',0,.22,0,w+.7,.44,d+.7);B('wall',0,h/2,-fd,w,h,.35);for(const s of [-1,1]){B('wall',s*fw,h/2,0,.35,h,d);const side=(w-5)/2;B('wall',s*(2.5+side/2),h/2,fd,side,h,.36)}B('wall',0,9.35,fd,5,2.5,.36);
  for(const s of [-1,1]){B('trim',s*(fw-.12),h-.30,0,.5,.36,d+.5);B('trim',s*(fw-.3),.55,0,.45,.5,d+.5);B('base',s*(fw-1.35),1.4,front,1.85,2.8,1.6);C('stone',s*(fw-1.35),6.3,front,1.4,7.0,1.4);C('trim',s*(fw-1.35),10,front,1.9,.55,1.9);Q('roof',s*(fw-1.35),11.25,front,2.5,2.0,2.5)}
  for(const s of [-1,1])beam('roof',[s*(fw+.5),h,-0],[0,h+rise,0],.28,d+1.0);
  beam('gold',[0,h+rise,-fd-.3],[0,h+rise,fd+.3],.14,.14);
  for(const z of [-fd,fd]){const geom=new T.BufferGeometry();geom.setAttribute('position',new T.Float32BufferAttribute([-fw,h,z,fw,h,z,0,h+rise,z],3));geom.computeVertexNormals();const m=new T.MeshStandardMaterial({color:t.wall,side:T.DoubleSide,roughness:.8});parent.add(new T.Mesh(geom,m));built.push(geom,m)}
  // An open entrance portal and long, illuminated facade windows.
  archFrame(b,0,.22,front+.07,5.6,7.8,t.pointed,'stone',.55,.42);archFrame(b,0,.22,front+.37,5.03,7.47,t.pointed,'gold',.13,.13);
  B('floor',0,.064,fd+1.15,7.3,.12,2.65);for(const s of [-1,1]){C('base',s*3.8,.49,fd+1.34,.75,.98,.75);S('gold',s*3.8,1.05,fd+1.34,.82,.40,.82)}
  const hero=GrandHallGlass.paint(city,true),side=GrandHallGlass.paint(city,false);built.push(hero,side);
  GrandHallGlass.window(parent,built,hero,4.25,3.25,0,7.7,front+.06,0,t.pointed,'facade');archFrame(b,0,7.7,front+.12,4.25,3.25,t.pointed,'trim',.15,.13);info.windows++;
  for(const s of [-1,1]){for(const x of [fw*.44,fw*.72]){GrandHallGlass.window(parent,built,side,2.8,6.1,s*x,2.3,front+.015,0,t.pointed,'facade');archFrame(b,s*x,2.3,front+.06,2.8,6.1,t.pointed,'trim',.10,.11);info.windows++}
   for(const z of [-d*.31,-d*.10,d*.10,d*.31]){let x=s*(fw+.18),yaw=s*Math.PI/2;GrandHallGlass.window(parent,built,side,3.0,6.2,x,2.3,z,yaw,t.pointed,'side facade');archFrame(b,x+s*.06,2.3,z,3.0,6.2,t.pointed,'trim',.10,.10,yaw);info.windows++}
  }
  sign(parent,built,city,t.title,0,6.9,front+.43);b.flush()
 }
 function interior(v,parent,built,city){
  const t=themes[city],b=builder(parent,built,city),{B,C,S,Q,beam,part}=b,w=v.iw,d=v.id,fw=w/2,fd=d/2,h=12,rise=3.0,upper=4.3,insideX=fw-4.4;
  // Stone floor, room envelope, high timber/stone vault, no changes to movement geometry.
  B('floor',0,-.10,0,w,.2,d);B('wall',0,h/2,-fd,w,h,.35);B('wall',0,h/2,fd,w,h,.35);for(const s of [-1,1]){B('wall',s*fw,h/2,0,.35,h,d);B('plinth',s*(fw-.27),.48,0,.44,.96,d);B('trim',s*(fw-.24),7.3,0,.4,.38,d);beam('vault',[s*fw,h,0],[0,h+rise,0],.22,d+.4)}
  B('trim',0,.43,-fd+.24,w,.8,.19);B('trim',0,.43,fd-.24,w,.8,.19);
  // Inlaid floor lines and a central aisle with broad clear walking space.
  for(const s of [-1,1]){B('gold',s*5.05,.007,0,.11,.014,d-.9);B('trim',s*5.29,.008,0,.19,.016,d-.9)}
  for(let z=-fd+2.1;z<fd-2;z+=3.5){for(const x of [-6.1,6.1]){B('trim',x,.010,z,.62,.018,.62,0,Math.PI/4);B('gold',x,.021,z,.23,.014,.23,0,Math.PI/4)}}
  // Monumental colonnade and alternating pointed or round arch ribs.
  const columnX=fw-5.6;
  for(const z of [-fd+4,-fd+11,0,fd-11,fd-4]){
   for(const s of [-1,1]){const x=s*columnX;B('base',x,.29,z,1.22,.58,1.22);C('stone',x,3.38,z,.84,5.65,.84);B('gold',x,6.29,z,1.04,.19,1.04);B('stone',x,6.59,z,1.25,.40,1.25);info.columns++;v.colliders.push({x,z,w:1.35,d:1.35})}
   archFrame(b,0,6.8,z,columnX*2,7.25,t.pointed,'stone',.40,.39);archFrame(b,0,6.84,z+.19,columnX*2-.25,7.15,t.pointed,'trim',.15,.13);info.ribs++;
   for(const s of [-1,1])beam('wood',[s*(fw-.5),11.9,z],[0,14.5,z],.19,.24)
  }
  for(const s of [-1,1]){beam('gold',[s*columnX,6.7,-fd+.5],[s*columnX,6.7,fd-.5],.18,.23);beam('wood',[s*(fw-2),9.0,-fd+.5],[s*(fw-2),9.0,fd-.5],.24,.36)}
  // Upstairs accessible via explicit balcony teleport cards. Solid visible guardrails.
  const edge=fw-4.9,deckWidth=4.65,deckX=fw-deckWidth/2-.22;
  for(const s of [-1,1]){
    B('wood',s*deckX,upper-.13,0,deckWidth,.26,d-.5);B('base',s*deckX,upper-.32,0,deckWidth+.16,.15,d-.5);
    B('wood',s*edge,upper+1.05,0,.18,.13,d-.65);B('gold',s*edge,upper+.13,0,.13,.095,d-.65);
    for(let z=-fd+.6;z<fd-.45;z+=.8)B('trim',s*edge,upper+.59,z,.09,1.0,.09)
  }
  for(const side of [-1,1]){const z=side*(fd-2.25);B('wood',0,upper-.13,z,w-.5,.26,4.1);B('wood',0,upper+1.03,side*(fd-4.3),w-9.3,.14,.17);for(let x=-fw+5.1;x<=fw-5.1;x+=.8)B('trim',x,upper+.58,side*(fd-4.3),.09,1,.09);B('gold',0,upper+.1,side*(fd-4.3),w-9.3,.08,.13)}
  // Stained-glass windows in the far wall and clerestory, framed with modeled arch stones.
  const hero=GrandHallGlass.paint(city,true),sideTex=GrandHallGlass.paint(city,false);built.push(hero,sideTex);
  const z=-fd+.2;GrandHallGlass.window(parent,built,hero,9.6,9.45,0,3.5,z,0,t.pointed,'central iconography');archFrame(b,0,3.5,z+.07,9.6,9.45,t.pointed,'stone',.28,.30);archFrame(b,0,3.5,z+.22,9.38,9.23,t.pointed,'gold',.11,.085);info.windows++;
  for(const s of [-1,1]){
   GrandHallGlass.window(parent,built,sideTex,3.9,7.3,s*7.75,4.7,z,0,t.pointed,'flanking gallery');archFrame(b,s*7.75,4.7,z+.08,3.9,7.3,t.pointed,'trim',.15,.16);info.windows++;
   for(const zz of [-fd+5,-fd+12,0,fd-12,fd-5]){const x=s*(fw-.19),yaw=-s*Math.PI/2;GrandHallGlass.window(parent,built,sideTex,4.7,6.6,x,6.1,zz,yaw,t.pointed,'clerestory');archFrame(b,x-s*.05,6.1,zz,4.7,6.6,t.pointed,'stone',.16,.18,yaw);info.windows++}
  }
  GrandHallGlass.glow(parent,built,city,0,-3.8,12.8,20.5);info.glows++;
  // Framed, already-approved MapSynth ornament studies, not claimed historical artifacts.
  if(MapSynthMaterials.enabled){for(const s of [-1,1]){const mat=MapSynthMaterials.make(s===-1?'mural_gilded':'mural_vine',{strength:.22,double:true}),geo=new T.PlaneGeometry(5.4,3.6),o=new T.Mesh(geo,mat);o.position.set(s*(fw-.23),2.2,-fd+6.5);o.rotation.y=-s*Math.PI/2;o.name='Decorative ornament study';parent.add(o);built.push(mat,geo)}}
  // Display vitrines outside main aisle; real cultural props are paginated by PhysicalCulture.
  for(const s of [-1,1])for(const zz of [-10,1,10]){let x=s*(columnX-1.9);B('wood',x,.55,zz,1.4,1.1,1.16);B('gold',x,1.16,zz,1.48,.12,1.24);B('trim',x,1.26,zz,1.28,.10,1.05);for(const u of [-1,1])for(const k of [-1,1])B('gold',x+u*.62,1.82,zz+k*.49,.035,1.1,.035);B('gold',x,2.38,zz,1.33,.055,1.12);v.colliders.push({x,z:zz,w:1.48,d:1.24});if(zz===-10)C('gold',x,1.55,zz,.42,.5,.42);else if(zz===1)B('#a9574b',x,1.47,zz,.76,.30,.32);else S('trim',x,1.55,zz,.63,.40,.63)}
  // Fictional adult hosts and visitors, dressed by the existing wardrobe library.
  const people=[[-7.0,13,0,'Heritage host','woman'],[7.0,13,0,'Gallery attendant','man'],[-6,-12,0,'Visitor','man'],[6,-12,0,'Visitor','woman'],[-fw+2.3,7,upper,'Visitor','woman'],[fw-2.3,-7,upper,'Visitor','man']];
  for(let i=0;i<people.length;i++){const[x,zz,y,role,gender]=people[i],p=NPCWardrobe.record(v.key+'-person-'+i,NPCWardrobe.profile(city,role,i+4,gender,i===0?'heritage':'staff')),yaw=x<0?Math.PI/2:-Math.PI/2;NPCWardrobe.full((type,c,dx,dy,dz,a,h,dep,rz=0)=>part(type,c,x+Math.cos(yaw)*dx+Math.sin(yaw)*dz,y+dy,zz-Math.sin(yaw)*dx+Math.cos(yaw)*dz,a,h,dep,0,yaw,rz),p,i);if(y===0)v.colliders.push({x,z:zz,w:.7,d:.7});else v.upperColliders.push({x,z:zz,w:.7,d:.7});info.people++}
  // Distinct location markers are regular cards and the existing NPC/venue interaction system.
  b.flush()
 }
 function upperWalkable(v,x,z){const w=v.iw/2,d=v.id/2;if(Math.abs(x)>w-.45||Math.abs(z)>d-.45)return false;const walk=Math.abs(x)>w-4.48||Math.abs(z)>d-3.88;if(!walk)return false;return !(v.upperColliders||[]).some(b=>Math.abs(x-b.x)<b.w/2+.28&&Math.abs(z-b.z)<b.d/2+.28)}
 function note(s){let e=document.getElementById('grandHallStatus');if(e)e.textContent=s}
 return {enabledCities,themes,findSite,exterior,interior,upperWalkable,reset,note,get info(){return {...info}}}
})();
