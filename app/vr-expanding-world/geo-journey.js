'use strict';
window.GeoJourney=(()=>{
 const T=THREE,$=id=>document.getElementById(id),cities=['ufa','kazan','tahanan'],names={ufa:'Ufa',kazan:'Kazan',tahanan:'Pasig / Tahanan'},titles=['Earth orbit','Regional satellite view','City overview','Walkable miniature'];
 let active=false,stage=0,city='ufa',stop=0,root=null,stageGroup=null,stageAssets=[],buttons=[],hidden=[],sky=null,skyWas=true,savedBackground=null,savedFog=null,lastHead=null,lastFwd=null,anchor=null,forward=null,right=null,objectCount=0,routeCount=0,markerCount=0;
 const world=$('world'),scene=document.querySelector('a-scene'),meta=window.PALACE_GEO;
 function remember(head,fwd){lastHead=head.clone();lastFwd=fwd.clone()}
 function at(x,y,z=0){return anchor.clone().addScaledVector(right,x).add(new T.Vector3(0,y,0)).addScaledVector(forward,z)}
 function clearStage(){stageGroup?.removeFromParent();stageGroup=null;stageAssets.forEach(a=>a.dispose());stageAssets=[];objectCount=0;routeCount=0;markerCount=0}
 function clear(){if(!active)return;clearStage();for(const b of buttons)b.release();buttons=[];root?.removeFromParent();root=null;for(const [o,v] of hidden)o.visible=v;hidden=[];if(sky)sky.visible=skyWas;if(savedBackground)scene.setAttribute('background',savedBackground);if(savedFog)scene.setAttribute('fog',savedFog);active=false;$('geoPanel').hidden=true;$('geoStart').textContent='Explore Earth';document.body.classList.remove('geoActive')}
 function material(c,map){let m=new T.MeshBasicMaterial({color:c,map:map||null,side:T.DoubleSide,toneMapped:false});stageAssets.push(m);return m}
 function mesh(geo,mat,parent=stageGroup){const o=new T.Mesh(geo,mat);stageAssets.push(geo);parent.add(o);return o}
 function texture(path){let x=new T.TextureLoader().load(path);x.colorSpace=T.SRGBColorSpace;stageAssets.push(x);return x}
 function photo(file,aspect,mark){const width=3.9,h=width/aspect,o=mesh(new T.PlaneGeometry(width,h),material('#ffffff',texture(file)));o.position.set(0,.32,0);
  if(mark){const {bounds,lon,lat}=mark,px=((lon-bounds[0])/(bounds[2]-bounds[0])-.5)*width,py=((lat-bounds[1])/(bounds[3]-bounds[1])-.5)*h+.32;
   let p=mesh(new T.RingGeometry(.062,.089,24),material('#ffd274'));p.position.set(px,py,.016);let d=mesh(new T.CircleGeometry(.033,16),material('#ffe1a1'));d.position.set(px,py,.018)}
 }
 function miniature(data){
  let g=new T.Group();g.rotation.x=.61;g.position.set(0,.1,.14);stageGroup.add(g);
  const [w,d]=data.extentMeters,k=3.8/Math.max(w,d);
  const base=mesh(new T.BoxGeometry(w*k,.08,d*k),material('#36564c'),g);base.position.y=-.05;
  let verts=[],cols=[];const tri=(a,b,c,col)=>{for(const v of [a,b,c]){verts.push(...v);cols.push(col.r,col.g,col.b)}};
  for(const b of data.buildings){if(b.points.length<3)continue;let poly=b.points.map(p=>new T.Vector2(p[0]*k,p[1]*k)),h=Math.max(.018,Math.min(.80,b.height*k*1.8)),top=new T.Color(b.heightBasis==='illustrative default'?'#dfcfa9':'#8ab4c2'),wall=top.clone().multiplyScalar(.72);
   let faces;try{faces=T.ShapeUtils.triangulateShape(poly,[])}catch(e){continue}if(!faces.length)continue;
   for(const f of faces){const [a,c,d]=f.map(i=>poly[i]);tri([a.x,h,a.y],[c.x,h,c.y],[d.x,h,d.y],top)}
   for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];tri([a.x,0,a.y],[b.x,0,b.y],[b.x,h,b.y],wall);tri([a.x,0,a.y],[b.x,h,b.y],[a.x,h,a.y],wall)}objectCount++;
  }
  for(const r of data.roadSegments){let [a,b]=r.points,dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.1)continue;let broad=RoadNetwork.motorKind(r.kind),rad=(broad?2.4:1)*k,col=new T.Color(broad?'#8eabb4':'#d1be95'),xx=-dz/l*rad,zz=dx/l*rad;
   let p=[a[0]*k+xx,.008,a[1]*k+zz],q=[a[0]*k-xx,.008,a[1]*k-zz],s=[b[0]*k-xx,.008,b[1]*k-zz],t=[b[0]*k+xx,.008,b[1]*k+zz];tri(p,q,s,col);tri(p,s,t,col);routeCount++;
  }
  let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(verts,3));geo.setAttribute('color',new T.Float32BufferAttribute(cols,3));geo.computeBoundingSphere();let m=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,toneMapped:false});stageAssets.push(m,geo);g.add(new T.Mesh(geo,m));
  let gp=new T.BufferGeometry().setFromPoints(data.route.map(p=>new T.Vector3(p[0]*k,.035,p[1]*k)));let lm=new T.LineBasicMaterial({color:'#ffd376'});stageAssets.push(gp,lm);g.add(new T.Line(gp,lm));
  for(let i=0;i<data.landmarks.length;i++){let p=data.landmarks[i].spawn,selected=i===stop,c=material(selected?'#ffd166':'#bee6e4');let o=mesh(new T.SphereGeometry(selected?.055:.033,12,8),c,g);o.position.set(p[0]*k,.08,p[1]*k);markerCount++;
   if(selected){let b=mesh(new T.CylinderGeometry(.012,.012,.22,8),material('#ffe5ae'),g);b.position.set(p[0]*k,.13,p[1]*k)}
  }
 }
 function labels(){const d=MEMORY_WALKS[city],m=meta[city];$('geoCity').value=city;$('geoStop').replaceChildren();for(let i=0;i<d.landmarks.length;i++){let o=document.createElement('option');o.value=i;o.textContent=(i+1)+' · '+d.landmarks[i].label;$('geoStop').append(o)}$('geoStop').value=String(stop);
  $('geoStatus').textContent=(stage+1)+'/4 · '+titles[stage]+' · '+names[city]+' · '+(stage===0?'NASA Blue Marble, August 2004 (not live)':stage===1?m.regional.description:stage===2?m.overview.description:(city==='tahanan'?'Imagined learning district; geography is illustrative.':'OSM footprints and paths; approximate and exaggerated heights.'));
  $('geoNext').textContent=stage===3?'Land at selected stop':'Approach next view';$('geoPrev').disabled=stage===0;
  if(buttons.length){buttons[0].draw('Previous',[stage?'Step back':'Return to street']);buttons[1].draw(stage===3?'Land at stop':'Continue',[stage===3?d.landmarks[stop].label:titles[stage+1]]);buttons[2].draw('Region',[names[city],'Cycle destination']);buttons[3].draw('Memory stop',[(stop+1)+'/7 '+d.landmarks[stop].label,'Cycle arrival']);buttons[4].draw('Return to street',['No forced movement'])}
 }
 function render(){clearStage();stageGroup=new T.Group();root.add(stageGroup);const m=meta[city];
  if(stage===0){let earth=mesh(new T.SphereGeometry(1.45,48,32),material('#ffffff',texture('geo/earth.jpg')));earth.position.y=.23;earth.rotation.y=({ufa:2.4,kazan:2.5,tahanan:1.3})[city];}
  else if(stage===1)photo(m.regional.file,m.regional.aspect,{bounds:m.regional.bounds,lon:m.lon,lat:m.lat});
  else if(stage===2)photo(m.overview.file,m.overview.aspect,m.overview.bounds?{bounds:m.overview.bounds,lon:m.lon,lat:m.lat}:null);
  else miniature(MEMORY_WALKS[city]);
  labels()
 }
 function configure({card,view}){ $('geoStart').onclick=()=>active?exit():start(card,view);$('geoNext').onclick=()=>next();$('geoPrev').onclick=()=>previous();$('geoExit').onclick=exit;$('geoCity').onchange=()=>selectCity($('geoCity').value);$('geoStop').onchange=()=>selectStop(Number($('geoStop').value));}
 let factory=null,viewFn=null;
 function attach(card,view){factory=card;viewFn=view;configure({card,view})}
 function start(card=factory,view=viewFn){if(window.DistrictAtlas?.active)DistrictAtlas.exit(true);if(window.TourBus?.riding)TourBus.exit(true);if(active||!card)return false;if(view)view();if(!lastHead||!lastFwd){let c=$('camera').object3D;lastHead=c.getWorldPosition(new T.Vector3());lastFwd=c.getWorldDirection(new T.Vector3()).negate()}
  city=StreetWalk.city;stop=StreetWalk.target;stage=0;forward=lastFwd.clone().setY(0);if(forward.lengthSq()<.01)forward.set(0,0,-1);forward.normalize();right=new T.Vector3(-forward.z,0,forward.x);
  anchor=lastHead.clone().addScaledVector(forward,3.65);hidden=world.object3D.children.map(o=>[o,o.visible]);for(const [o] of hidden)o.visible=false;
  sky=scene.querySelector('a-sky')?.object3D;skyWas=sky?.visible??true;if(sky)sky.visible=false;savedBackground=scene.getAttribute('background');savedFog=scene.getAttribute('fog');scene.setAttribute('background',{color:'#071625'});scene.setAttribute('fog',{type:'linear',color:'#071625',near:30,far:90});
  active=true;root=new T.Group();root.position.copy(anchor);root.rotation.y=Math.atan2(-forward.x,-forward.z);world.object3D.add(root);
  // The dark backdrop is stable in world space, as are the stars and model. No camera movement.
  let stars=[],seed=5;for(let i=0;i<100;i++){seed=seed*16807%2147483647;let x=(seed/2147483647-.5)*9;seed=seed*16807%2147483647;let y=(seed/2147483647-.5)*6;stars.push(x,y,-2.25)}
  let sg=new T.BufferGeometry();sg.setAttribute('position',new T.Float32BufferAttribute(stars,3));let sm=new T.PointsMaterial({color:'#a5c9e5',size:.032});let sp=new T.Points(sg,sm);root.add(sp);const priorClear=root;
  const controls=[[-.52,-.57,()=>previous()], [.52,-.57,()=>next()],[-.52,-.97,()=>selectCity(cities[(cities.indexOf(city)+1)%3])],[.52,-.97,()=>selectStop((stop+1)%7)],[0,-1.37,exit]];
  const geoBackdrop=new T.Mesh(new T.PlaneGeometry(11,8),new T.MeshBasicMaterial({color:'#0c2033',side:T.DoubleSide}));geoBackdrop.position.z=-2.42;root.add(geoBackdrop);
  root.userData.resources=[sg,sm,geoBackdrop.geometry,geoBackdrop.material];
  for(let i=0;i<controls.length;i++){let [x,y,cb]=controls[i],v=at(x,y,-1.9),b=card({x:v.x,y:v.y,z:v.z},'Journey',['Select'],cb,'wayMenuGeo-'+i);b.e.setAttribute('scale','0.32 0.32 0.32');buttons.push(b)}
  $('geoPanel').hidden=false;$('geoStart').textContent='Exit Earth journey';document.body.classList.add('geoActive');render();tick(lastHead,lastFwd);return true
 }
 function previous(){if(!active)return false;if(stage===0){exit();return true}stage--;render();return true}
 function next(){if(!active)return false;if(stage===3)return land();stage++;render();return true}
 function selectCity(k){if(!active||!cities.includes(k))return false;city=k;stop=0;render();return true}
 function selectStop(i){if(!active||!Number.isInteger(i)||i<0||i>6)return false;stop=i;if(stage===3)render();else labels();return true}
 function exit(){if(root?.userData.resources)for(const p of root.userData.resources)p.dispose();clear()}
 function land(){if(!active)return false;const k=city,i=stop;exit();if(StreetWalk.city!==k)StreetWalk.loadCity(k);StreetWalk.setTarget(i,true);$('geoStatus').textContent='Arrived at '+names[k]+' · stop '+(i+1);return StreetWalk.target===i&&StreetWalk.city===k}
 function tick(head,fwd){remember(head,fwd);if(!active)return;for(const b of buttons)b.e.object3D.lookAt(head)}
 window.addEventListener('keydown',e=>{if(!active)return;if(e.key==='Escape'){e.preventDefault();exit()}});
 return{attach,start,clear:exit,exit,next,previous,selectCity,selectStop,land,tick,remember,get active(){return active},get info(){return{active,stage,city,stop,objects:objectCount,roads:routeCount,markers:markerCount}}}
})();
