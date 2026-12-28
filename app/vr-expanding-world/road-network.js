'use strict';
window.RoadNetwork=(()=>{
 const T=THREE,$=x=>document.getElementById(x),motorKind=k=>/^(primary|secondary|tertiary|residential|service|unclassified|living_street)(?:_link)?$/.test(k);
 let root,assets=[],roads=[],cars=[],lanes=[],sidewalk,signs,parts=[],meta={},lastHud=0,rigRef,canWalk,cityKey,enabled=true,junctionStops=[];
 const colorList=['#b54d47','#e0dfd0','#406f8b','#6b777b','#d3ab55','#34474d','#567e62','#c9c2b2'].map(c=>new T.Color(c));
 const D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 function clear(){root?.removeFromParent();assets.forEach(a=>a.dispose());assets=[];roads=[];cars=[];lanes=[];parts=[];junctionStops=[];root=null;sidewalk=null;signs=null;meta={};}
 function path(points){let len=0,segments=[];for(let i=1;i<points.length;i++){let a=points[i-1],b=points[i],l=D(a,b);if(l<.08)continue;segments.push({a,b,l,start:len,dx:(b[0]-a[0])/l,dz:(b[1]-a[1])/l});len+=l;}return {segments,len}}
 function at(p,t,offset=0){t=Math.max(0,Math.min(p.len-.0001,t));let s=p.segments.find(q=>t<q.start+q.l)||p.segments.at(-1);const a=t-s.start;return {x:s.a[0]+s.dx*a-s.dz*offset,z:s.a[1]+s.dz*a+s.dx*offset,dx:s.dx,dz:s.dz}}
 function distance(p,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],d=dx*dx+dz*dz,t=d?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/d)):0;return Math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t)}
 function surfaceTexture(kind){const c=document.createElement('canvas');c.width=c.height=256;let g=c.getContext('2d'),seed=11711;const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647};g.fillStyle=kind==='road'?'#a0a0a0':'#d7d6ce';g.fillRect(0,0,256,256);
  if(kind==='walk'){for(let y=0;y<8;y++)for(let x=-1;x<9;x++){let xx=x*32+(y%2)*16,yy=y*32;let a=182+Math.floor(rand()*38);g.fillStyle='rgb('+a+','+(a-2)+','+(a-8)+')';g.fillRect(xx+1,yy+1,30,30);g.fillStyle='#ece9de';g.fillRect(xx+1,yy+1,30,1);g.fillStyle='#858078';g.fillRect(xx+1,yy+31,30,1);}}
  else for(let n=0;n<14500;n++){let a=145+Math.floor(rand()*35);g.fillStyle='rgba('+a+','+a+','+a+',.35)';g.fillRect(rand()*256,rand()*256,1+rand()*2,1+rand()*2);}
  let t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;assets.push(t);return t}
 function batch(parent,arr,col){if(!arr.length)return;let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(arr,3));g.computeVertexNormals();let kind=col==='#4a525c'?'road':col==='#b5b0a1'?'walk':null, baked=kind&&MapSynthMaterials.enabled,map=kind&&!baked?surfaceTexture(kind):null;if(map||baked){let uv=[];for(let i=0;i<arr.length;i+=3)uv.push(arr[i]/(baked?2:kind==='road'?4:2),arr[i+2]/(baked?2:kind==='road'?4:2));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))}
 let m=baked?MapSynthMaterials.make(kind==='road'?'worn_asphalt':'cobblestone_square',{color:kind==='road'?'#b7c1ca':'#ffffff',strength:kind==='road'?.22:.55,double:true,offset:true}):new T.MeshBasicMaterial({color:map?(kind==='road'?'#737b84':'#dcd5c9'):col,map,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});if(kind)m.userData.seasonSurface={kind,original:m.color.clone()};assets.push(g,m);parent.add(new T.Mesh(g,m))}

 function quad(arr,x,y,z,w){arr.push(...x,...y,...z,...x,...z,...w)}
 function strip(arr,s,start,end,offset,half,y){if(end-start<.025)return;let ax=s.a[0]+s.dx*start-s.dz*offset,az=s.a[1]+s.dz*start+s.dx*offset,bx=s.a[0]+s.dx*end-s.dz*offset,bz=s.a[1]+s.dz*end+s.dx*offset,ox=-s.dz*half,oz=s.dx*half;quad(arr,[ax+ox,y,az+oz],[bx+ox,y,bz+oz],[bx-ox,y,bz-oz],[ax-ox,y,az-oz])}
 function round(arr,p,r,y){for(let i=0;i<12;i++){let a=i*Math.PI/6,b=(i+1)*Math.PI/6;arr.push(p[0],y,p[1],p[0]+Math.cos(a)*r,y,p[1]+Math.sin(a)*r,p[0]+Math.cos(b)*r,y,p[1]+Math.sin(b)*r)}}
 function nearRoute(p,data){return Math.min(...data.route.slice(1).map((b,i)=>distance(p,data.route[i],b)))}
 function makeSign(j,canMove,data){
  let p=null;const idx=ROAD_NETWORK[cityKey].junctions.indexOf(j);
  const candidates=ROAD_SURFACES[cityKey].approaches[idx]||[];
  for(const q of candidates){if(canMove(...q)){p=q;break}}
  if(!p)return false;
  let cv=document.createElement('canvas');cv.width=1024;cv.height=384;let g=cv.getContext('2d');g.fillStyle='#103953';g.fillRect(0,0,1024,384);g.strokeStyle='#e7eef5';g.lineWidth=12;g.strokeRect(9,9,1006,366);g.textAlign='center';g.textBaseline='middle';g.fillStyle='#dbeafa';g.font='bold 38px sans-serif';g.fillText(cityKey==='tahanan'?'KANTO  /  CROSS STREETS':'ПЕРЕКРЁСТОК  /  CROSS STREETS',512,59,970);g.fillStyle='#fff';g.font='bold 62px sans-serif';g.fillText(j.names[0],512,146,970);g.fillStyle='#f4cf8a';g.font='44px sans-serif';g.fillText('×',512,207);g.fillStyle='#fff';g.font='bold 62px sans-serif';g.fillText(j.names[1],512,280,970);if(j.local[0]!==j.names[0]||j.local[1]!==j.names[1]){g.font='25px sans-serif';g.fillText(j.local.join(' / '),512,342,970)}
  let tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;let mat=new T.MeshBasicMaterial({map:tx,side:T.DoubleSide}),geo=new T.PlaneGeometry(2.9,1.1),o=new T.Mesh(geo,mat);o.position.set(p[0],1.77,p[1]);o.lookAt(j.p[0],1.77,j.p[1]);let pg=new T.CylinderGeometry(.048,.048,1.25,6),pm=new T.MeshStandardMaterial({color:'#485453'}),pole=new T.Mesh(pg,pm);pole.position.set(p[0],.625,p[1]);signs.add(o,pole);assets.push(tx,mat,geo,pg,pm);junctionStops.push({p,j});return true;
 }
 function generateLanes(data,canMove){
  const cand=roads.filter(r=>r.drive&&r.path.len>=20).map(r=>({...r,near:Math.min(...r.points.map(p=>nearRoute(p,data)))})).filter(r=>r.near<300).sort((a,b)=>a.near-b.near);
  // Select several distinct nearby mapped ways. Preserve direction restrictions.
  let used=new Set(),selected=[];for(const r of cand){if(used.has(r.id))continue;used.add(r.id);selected.push(r);if(selected.length>=30)break}
  for(const r of selected){const directions=r.one==='-1'?[-1]:['yes','1','true'].includes(r.one)?[1]:[1,-1];for(const dir of directions){const path0=dir===1?r.path:path([...r.points].reverse()),offset=Math.min(1.7,r.width*.23);let best=[],run=[];
   for(let a=1;a<path0.len-1;a+=1.5){let q=at(path0,a,offset);if(canMove(q.x,q.z)){run.push(a)}else{if(run.length>best.length)best=run;run=[]}}if(run.length>best.length)best=run;
   if(best.length<12)continue;let start=best[0],end=best.at(-1),len=end-start;lanes.push({path:path0,offset,start,end,len,name:r.name||'Unnamed mapped road',way:r.id,speed:r.kind==='primary'?9:r.kind==='secondary'?8:r.kind==='tertiary'?6.5:5});}
  }
 }
 const tmp=new T.Object3D(),v=new T.Vector3();
 function makeCars(){const max=60, spec=[
  [1.68,.58,3.65,0,.64,0,'body'],[1.48,.54,1.95,0,1.13,.12,'glass'],[1.49,.11,1.68,0,1.45,.12,'body'],
  [.29,.56,.63,-.73,.34,-1.14,'tire'],[.29,.56,.63,.73,.34,-1.14,'tire'],[.29,.56,.63,-.73,.34,1.13,'tire'],[.29,.56,.63,.73,.34,1.13,'tire'],
  [.44,.13,.075,-.52,.72,-1.85,'light'],[.44,.13,.075,.52,.72,-1.85,'light'],[.44,.12,.075,-.52,.72,1.85,'red'],[.44,.12,.075,.52,.72,1.85,'red']];
  const mats={body:new T.MeshStandardMaterial({color:'#ffffff',roughness:.75}),glass:new T.MeshStandardMaterial({color:'#284854',roughness:.32}),tire:new T.MeshStandardMaterial({color:'#1f2528'}),light:new T.MeshBasicMaterial({color:'#fff3be'}),red:new T.MeshBasicMaterial({color:'#b93632'})};assets.push(...Object.values(mats));
  for(const [w,h,d,x,y,z,key] of spec){let geo=new T.BoxGeometry(w,h,d),mesh=new T.InstancedMesh(geo,mats[key],max);mesh.count=0;mesh.frustumCulled=false;mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);root.add(mesh);assets.push(geo);parts.push({mesh,x,y,z,key})}
 }
 function populate(){cars=[];const density=Number($('trafficDensity').value),budget=density===0?0:density===1?12:density===2?30:48;let ordered=lanes.slice().sort((a,b)=>b.len-a.len);
  // One car per lane before filling longer lanes; never pack cars into short segments.
  for(let wave=0;wave<4&&cars.length<budget;wave++)for(const lane of ordered){const count=Math.max(1,Math.floor(lane.len/(density===3?15:23)));if(wave>=count||cars.length>=budget)continue;let index=cars.length;cars.push({lane,t:lane.start+lane.len*(wave+.35)/count,speed:lane.speed*(.84+(index%5)*.065),color:colorList[index%colorList.length],q:null,pause:0})}
  for(const {mesh} of parts)mesh.count=cars.length;
  $('roadStatus').textContent=meta.ways+' streets / segments · '+meta.named+' named streets · '+meta.signs+' signed junctions · '+cars.length+' active vehicles';
  renderCars();
 }
 function renderCars(){for(let i=0;i<cars.length;i++){let c=cars[i],q=at(c.lane.path,c.t,c.lane.offset);c.q=q;let yaw=Math.atan2(-q.dx,-q.dz);for(const part of parts){const cos=Math.cos(yaw),sin=Math.sin(yaw);tmp.position.set(q.x+part.x*cos+part.z*sin,part.y,q.z-part.x*sin+part.z*cos);tmp.rotation.set(0,yaw,0);tmp.scale.setScalar(c.pause>0||window.TourBus?.blocksTraffic(q)?0:1);tmp.updateMatrix();part.mesh.setMatrixAt(i,tmp.matrix);if(part.key==='body')part.mesh.setColorAt(i,c.color)}}for(const {mesh} of parts){mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true}}
 function tick(dt,p,motion){if(!root)return;const inside=Venues.inside;root.visible=!inside;
  if(motion&&!inside&&cars.length){for(let i=0;i<cars.length;i++){const c=cars[i];if(c.pause>0){c.pause=Math.max(0,c.pause-dt);continue;}let n=c.t+c.speed*dt;if(n>=c.lane.end){c.t=c.lane.start;c.pause=.75+(i%4)*.3;continue;}let q=at(c.lane.path,n,c.lane.offset);let near=Math.hypot(p.x-q.x,p.z-q.z)<3.5;let blocked=cars.some((o,j)=>j!==i&&o.pause<=0&&o.q&&Math.hypot(o.q.x-q.x,o.q.z-q.z)<3.8&&((o.q.x-q.x)*q.dx+(o.q.z-q.z)*q.dz)>0.05);if(!near&&!blocked&&!CityBlock.signalStop(q)&&!CityBlock.busBlocks(q)&&!window.TourBus?.blocksTraffic(q))c.t=n}renderCars()}
  if(performance.now()-lastHud>450){lastHud=performance.now();if(inside){$('junctionStatus').textContent='Inside venue';return;}
   let closest=null,dist=Infinity;for(const r of roads){if(!r.name)continue;for(const s of r.path.segments){let d=distance([p.x,p.z],s.a,s.b);if(d<dist){dist=d;closest=r}}}
   const js=ROAD_NETWORK[cityKey].junctions.map(j=>[j,Math.hypot(p.x-j.p[0],p.z-j.p[1])]).sort((a,b)=>a[1]-b[1])[0];$('junctionStatus').textContent=(closest?'Nearest street: '+closest.name+' ('+Math.round(dist)+' m)':'')+(js?' · Nearest cross streets: '+js[0].names.join(' × ')+' ('+Math.round(js[1])+' m)':'');
  }
 }
 function build({world,data,canMove,city,rig}){clear();cityKey=city;rigRef=rig;canWalk=canMove;const net=ROAD_NETWORK[city];root=new T.Group();root.name='Mapped streets, sidewalks and traffic';world.object3D.add(root);sidewalk=new T.Group();signs=new T.Group();root.add(sidewalk,signs);
  roads=net.ways.map(r=>({...r,path:path(r.points)})).filter(r=>r.path.len>0);
  const surf=ROAD_SURFACES[city],st=surf.stats;
  function flat(src,h){let a=[];for(let i=0;i<src.length;i+=2)a.push(src[i],h,src[i+1]);return a}
  // Joined road polygons and sidewalk rings never overlap in plan view.
  batch(root,flat(surf.road,.028),'#4a525c');
  batch(root,flat(surf.dash,.048),'#e3e1d0');
  batch(sidewalk,flat(surf.pavement,.042),'#b5b0a1');
  batch(sidewalk,flat(surf.curb,.078),'#ddd5be');
  batch(sidewalk,flat(surf.cross,.058),'#f3efdc');
  const crossingCount=st.crossings,sideLen=st.sidewalkArea/st.sidewalkWidth;
  let signCount=0;for(const j of net.junctions.filter(j=>j.names[0].replace(/улица|ул\.|проспект/gi,'').trim()!==j.names[1].replace(/улица|ул\.|проспект/gi,'').trim()).sort((a,b)=>nearRoute(a.p,data)-nearRoute(b.p,data)).slice(0,18))if(makeSign(j,canMove,data))signCount++;
  generateLanes(data,canMove);makeCars();meta={ways:roads.length,named:new Set(roads.map(r=>r.name).filter(Boolean)).size,junctions:net.junctions.length,signs:signCount,crossings:crossingCount,sidewalkMeters:Math.round(sideLen),sidewalkArea:st.sidewalkArea,roadOverlapM2:st.roadOverlapM2,sidewalkCoveragePct:st.sidewalkCoveragePct,lanes:lanes.length,source:net.source};
  $('trafficDensity').onchange=populate;$('roadSidewalks').onchange=()=>sidewalk.visible=$('roadSidewalks').checked;sidewalk.visible=$('roadSidewalks').checked;const select=$('junctionSelect');select.replaceChildren();for(let i=0;i<junctionStops.length;i++){let option=document.createElement('option');option.value=i;option.textContent=junctionStops[i].j.names.join(' × ');select.append(option)}$('junctionGo').disabled=!junctionStops.length;$('junctionGo').onclick=()=>goJunction(Number(select.value));populate();
 }
 function goJunction(i){if(window.DistrictAtlas?.active)DistrictAtlas.exit(true);if(window.TourBus?.riding)TourBus.exit(true);const j=junctionStops[i];if(!j||!canWalk(...j.p))return false;if(Venues.inside)Venues.leave(false);const p=rigRef.object3D.position;rigRef.setAttribute('position',{x:j.p[0],y:p.y,z:j.p[1]});const a=Math.atan2(-(j.j.p[0]-j.p[0]),-(j.j.p[1]-j.p[1]))*180/Math.PI;rigRef.setAttribute('rotation',{x:0,y:a,z:0});$('junctionSelect').value=i;return true}
 function nextJunction(){if(!junctionStops.length)return false;const p=rigRef.object3D.position;let i=junctionStops.map((j,k)=>[k,Math.hypot(p.x-j.p[0],p.z-j.p[1])]).sort((a,b)=>a[1]-b[1]).find(q=>q[1]>4)?.[0]??0;return goJunction(i)}
 function setSeason(mode){root?.traverse(o=>{let m=o.material,s=m?.userData?.seasonSurface;if(!s)return;m.color.copy(s.original);if(mode==='monsoon')m.color.multiplyScalar(s.kind==='road'?.61:.8);else if(mode==='winter')m.color.lerp(new T.Color(s.kind==='road'?'#b3bdc1':'#eae9df'),s.kind==='road'?.42:.7);else if(mode==='autumn')m.color.lerp(new T.Color('#b4aa94'),.12)})}
 return {build,goJunction,nextJunction,clear,tick,motorKind,setSeason,get info(){return {...meta,vehicles:cars.length,positions:cars.map(c=>({name:c.lane.name,x:c.q?.x,z:c.q?.z,t:c.t,dir:c.lane.path.segments[0]?.dx,pause:c.pause}))}}};
})();

