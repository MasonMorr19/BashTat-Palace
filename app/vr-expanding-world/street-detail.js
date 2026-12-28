'use strict';
window.StreetDetail=(()=>{
 const $=id=>document.getElementById(id);let group=null,base=null,rich=null,sceneRef=null,panel=null,lightPanel=null,matList=[],stats={facades:0,windows:0,streets:0,props:0,batches:0};let contactPoints=[],breeze=[],seasonMode="summer",groundRef=null,grassRef=null,snowRef=null,groundBaked=null;
 const qualityNames={rich:'Rich streets',balanced:'Balanced',classic:'Classic'};
 const lightNames={day:'Daylight',gold:'Golden hour',blue:'Blue hour'};
 function lines(){return [qualityNames[$('detailMode').value],'Select to cycle','No scene reload'];}
 function lightLines(){return [lightNames[$('streetLight').value],'Select to cycle','Illustrative lighting'];}
 function apply(){
  const m=$('detailMode').value;if(base)base.visible=m!=='classic';if(rich)rich.visible=m==='rich';for(const id of ['classicGround','classicDetailMap']){const e=$(id);if(e?.object3D)e.object3D.visible=m==='classic';}
  if(panel?.e?.isConnected)panel.draw('Street detail',lines());
  $('detailStatus').textContent=m==='classic'?'Original geometry; optional detail layers hidden.':stats.facades+' detailed facades • '+(stats.windows+(stats.upperWindows||0))+' windows • '+stats.streets+' textured ways'+(m==='rich'?' • '+stats.props+' street objects · '+stats.regionalDetails+' regional details':'');
 }
 function applyLight(){
  const key=$('streetLight').value;const tint={day:'#ffffff',gold:'#ffddb6',blue:'#a5b9ed'}[key],fog={day:'#adc2c8',gold:'#dfbfa1',blue:'#8498b8'}[key];
  for(const m of matList)if(m.color&&m.userData.original){m.color.copy(m.userData.original).multiply(new THREE.Color(tint));}
  if(sceneRef){sceneRef.querySelector('a-sky')?.setAttribute('material','color',tint);sceneRef.setAttribute('fog',{type:'linear',color:fog,near:90,far:450});}
  if(lightPanel?.e?.isConnected)lightPanel.draw('Daylight',lightLines());
 }
 function setSeason(mode){seasonMode=mode;if(!groundRef)return;groundRef.map=mode==="winter"?snowRef:grassRef;if(groundBaked){const set=mode==="autumn"?groundBaked.autumn:groundBaked.grass;const active=mode==="winter"?groundBaked.snow:set;groundRef.map=active.albedo;groundRef.normalMap=active.normal;groundRef.roughnessMap=active.roughness;groundRef.userData.mapsynth=mode==="winter"?"snow_windpack":mode==="autumn"?"forest_floor":"grass_ground";}groundRef.needsUpdate=true;groundRef.userData.original.set(({winter:"#f4f3eb",autumn:"#b9ad80",spring:"#c2c6a5",summer:"#b6c4a7",monsoon:"#7da57a",dry:"#b6bc87"})[mode]||"#b6c4a7");for(const m of matList){if(!m.userData.seasonLeaf)continue;const orig=m.userData.seasonLeaf.clone();const tint=({winter:"#c4d4cc",autumn:"#bd813e",spring:"#a7bb71",monsoon:"#5e946c",dry:"#a7aa65"})[mode];if(tint)orig.lerp(new THREE.Color(tint),mode==="winter"?.65:mode==="autumn"?.82:.42);m.userData.original.copy(orig)}applyLight()}
 function cycle(){const a=Object.keys(qualityNames),i=a.indexOf($('detailMode').value);$('detailMode').value=a[(i+1)%a.length];apply();}
 function cycleLight(){window.DayCycle?.manual();const a=Object.keys(lightNames),i=a.indexOf($('streetLight').value);$('streetLight').value=a[(i+1)%a.length];applyLight();}
 $('detailMode').onchange=apply;$('streetLight').onchange=e=>{if(e?.isTrusted)window.DayCycle?.manual();applyLight()};
 function segmentDist(p,a,b){let dx=b[0]-a[0],dz=b[1]-a[1],d=dx*dx+dz*dz,t=d?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/d)):0;return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)}
 function texturedWays(data){const near=p=>Math.min(...data.route.slice(1).map((b,i)=>segmentDist(p,data.route[i],b)));return data.roadSegments.map(r=>({r,d:near([(r.points[0][0]+r.points[1][0])/2,(r.points[0][1]+r.points[1][1])/2])})).filter(v=>v.d<65).sort((a,b)=>a.d-b.d).slice(0,500).map(v=>v.r)}
 function detailedBuildings(data){
 const near=p=>Math.min(...data.route.slice(1).map((b,i)=>segmentDist(p,data.route[i],b)));
 return data.buildings.map((b,i)=>({b,i,cx:b.points.reduce((n,p)=>n+p[0],0)/b.points.length,cz:b.points.reduce((n,p)=>n+p[1],0)/b.points.length})).map(v=>({...v,d:near([v.cx,v.cz])})).filter(v=>v.d<360).sort((a,b)=>a.d-b.d).slice(0,55);
 }
 function build({world,data,built,canMove,city,experiences,scene}){
  sceneRef=scene;group=new THREE.Group();base=new THREE.Group();rich=new THREE.Group();group.add(base,rich);world.object3D.add(group);group.name='Detailed street layers';
  matList=[];breeze=[];contactPoints=[];stats={facades:0,windows:0,streets:0,props:0,batches:0,regionalDetails:0,referenceBoards:0};let seed=1337;
  const rnd=()=>{seed=seed*16807%2147483647;return seed/2147483647};
  const near=p=>Math.min(...data.route.slice(1).map((b,i)=>segmentDist(p,data.route[i],b)));
  function material(color,map=null){const m=new THREE.MeshBasicMaterial({color,map,side:THREE.DoubleSide,toneMapped:false});m.userData.original=m.color.clone();built.push(m);matList.push(m);return m;}
  function bakedMaterial(name,color='#ffffff',strength=.40,repeat=[1,1]){const m=MapSynthMaterials.make(name,{color,strength,repeat,double:true});m.userData.original=m.color.clone();built.push(m);matList.push(m);return m;}
  function texture(kind,palette){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle=palette[0];x.fillRect(0,0,256,256);
   if(kind==='brick'){for(let row=0;row<8;row++){for(let col=-1;col<5;col++){let x0=col*64+(row%2)*32,y0=row*32;x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(x0+2,y0+2,60,28);x.fillStyle='#ffffff20';x.fillRect(x0+3,y0+3,59,2);x.fillStyle='#00000028';x.fillRect(x0+2,y0+28,60,2);}}}
   if(kind==='stone'){for(let row=0;row<4;row++)for(let col=0;col<4;col++){x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(col*64+1,row*64+1,62,62);x.fillStyle='#ffffff28';x.fillRect(col*64+2,row*64+2,61,2);}}
   if(kind==='panel'){for(let row=0;row<4;row++)for(let col=0;col<4;col++){x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(col*64+1,row*64+1,62,62);x.fillStyle='#ffffff25';x.fillRect(col*64+2,row*64+2,61,1);x.fillStyle='#00000022';x.fillRect(col*64+2,row*64+62,61,1);}}
   if(kind==='paving'){for(let row=0;row<8;row++)for(let col=-1;col<9;col++){x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(col*32+(row%2)*16+1,row*32+1,30,30);}}
   for(let k=0;k<12500;k++){const alpha=.015+rnd()*.055;x.fillStyle=rnd()>.52?'rgba(255,255,255,'+alpha+')':'rgba(0,0,0,'+alpha+')';x.fillRect(rnd()*256,rnd()*256,1+rnd()*2,1+rnd()*2);}
   const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(4,scene.renderer?.capabilities?.getMaxAnisotropy?.()||1);built.push(t);return t;
  }
  const regions={
   ufa:{walls:[['panel',['#c6baa9','#e8decb','#d8cbb4','#e4dac4']],['brick',['#9c9187','#b37d64','#a8715b','#c28c72']],['panel',['#9a9e99','#c0c1ba','#b6b5ac','#c9c8c0']],['panel',['#bcae9b','#d9cbb5','#e6dac7','#cfc2af']]],frame:'#e2d9c7',trim:'#568171',base:'#a39a89',glass:'#486c7d',warm:'#ebd49d',shade:'#405f55'},
   kazan:{walls:[['stone',['#bfc0b3','#f0eadb','#dfded2','#e9e4d6']],['brick',['#a99b88','#9f5d4d','#a86450','#bb7c64']],['panel',['#c5bba8','#dfc89f','#ecd8b6','#dcc9aa']],['stone',['#b6b9b5','#d9dbd5','#e3e4df','#d1d2cb']]],frame:'#e9dfcd',trim:'#52636c',base:'#b3ae9f',glass:'#476d81',warm:'#ebd7ac',shade:'#875b49'},
   tahanan:{walls:[['panel',['#a9a39a','#d0c2ae','#d8cdb9','#bcb4a4']],['panel',['#a5aca5','#acd0c0','#bbd0c6','#99b8b1']],['panel',['#9b9e9a','#bec1b8','#d0d1c8','#aab0a7']],['panel',['#baab95','#e0c58e','#d4b579','#dfcd9f']]],frame:'#c8c5b3',trim:'#c49b45',base:'#898b83',glass:'#325563',warm:'#f4cf86',shade:'#537982'}
  };
  const style=regions[city]||regions.ufa;
  const wallStyles=style.walls.map(([kind,palette])=>MapSynthMaterials.enabled?bakedMaterial(kind==='brick'?'brick_weathered':kind==='stone'?'old_stone_wall':'white_stucco',kind==='brick'?'#ffffff':palette[1],kind==='stone'||kind==='brick'?.42:.24):material('#ffffff',texture(kind,palette)));
  const ref=window.PALACE_REFERENCE?.[city];
  if(ref){$('referenceTitle').textContent=ref.title;$('referenceNotes').textContent=ref.notes;$('referenceCredit').textContent=ref.creator+' · '+ref.date+' · '+ref.license+(ref.image?' · resized for VR':' · source link only');$('referenceLink').href=ref.source;$('referenceLicense').href=ref.licenseUrl;$('referenceContext').href=ref.context;const img=$('referenceImage');img.hidden=!ref.image;if(ref.image)img.src=ref.image;else img.removeAttribute('src');}
  const upperWindows=(()=>{const cv=document.createElement('canvas');cv.width=cv.height=256;const ctx=cv.getContext('2d');ctx.clearRect(0,0,256,256);ctx.fillStyle='#d7c9b0';ctx.fillRect(69,64,118,126);let grad=ctx.createLinearGradient(0,68,0,175);grad.addColorStop(0,'#8ea5ab');grad.addColorStop(.48,'#4e7388');grad.addColorStop(1,'#304d61');ctx.fillStyle=grad;ctx.fillRect(77,74,102,106);ctx.fillStyle='#c1b8a2';ctx.fillRect(124,74,5,106);ctx.fillRect(77,123,102,5);ctx.fillStyle='#e3d2b2';ctx.fillRect(63,185,130,9);ctx.fillStyle='#b3c1c1';ctx.fillRect(80,78,15,94);const tx=new THREE.CanvasTexture(cv);tx.colorSpace=THREE.SRGBColorSpace;tx.wrapS=tx.wrapT=THREE.RepeatWrapping;tx.anisotropy=2;built.push(tx);const m=new THREE.MeshBasicMaterial({map:tx,alphaTest:.5,side:THREE.DoubleSide,toneMapped:false});built.push(m);return m})();
  const asphalt=material('#ffffff',texture('asphalt',['#5e6265'])),paving=material('#fff5df',(()=>{const t=new THREE.TextureLoader().load('materials/paving_color.jpg');t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;built.push(t);return t})()),foot=MapSynthMaterials.enabled?bakedMaterial('cobblestone_square','#f0eadf',.45):material('#ffffff',texture('paving',['#baa993','#d1c4ae','#c7b69d','#b4a68c']));
  for(const [m,n] of [[asphalt,-1],[foot,-2],[paving,-3]]){m.polygonOffset=true;m.polygonOffsetFactor=n;m.polygonOffsetUnits=n*2;}
  const texBins=new Map();
  function quad(m,a,b,c,d,u,v,parent=base){let bin=texBins.get(m);if(!bin){bin={p:[],uv:[],parent};texBins.set(m,bin)}const {p,uv}=bin;p.push(...a,...b,...c,...a,...c,...d);uv.push(0,0,u,0,u,v,0,0,u,v,0,v);}
  const shapes={box:new THREE.BoxGeometry(),cyl:new THREE.CylinderGeometry(.5,.5,1,8),leaf:new THREE.SphereGeometry(.5,9,6),cone:new THREE.ConeGeometry(.5,1,9)};
  built.push(...Object.values(shapes));
  const bins=new Map(),colors=new Map();
  const col=c=>{if(!colors.has(c))colors.set(c,material(c));return colors.get(c)};
  function item(parent,type,c,x,y,z,w,h,d,yaw=0){const trunk=MapSynthMaterials.enabled&&type==='cyl'&&h>1&&['#806341','#72513d','#866c47','#775b43'].includes(c);const barkKey='bark:'+c;if(trunk&&!colors.has(barkKey))colors.set(barkKey,bakedMaterial('pine_bark','#ffffff',.52,[1,2]));const m=trunk?colors.get(barkKey):col(c),geo=shapes[type],key=parent.uuid+type+c+(trunk?'bark':'')+'|'+NaturalWorld.cell(x,z);if(parent===rich&&type==='cyl'&&h>.28&&y-h/2<.12)contactPoints.push({x,z,w:Math.max(.44,w+.85),d:Math.max(.44,d+.85)});if(type==='leaf'&&!m.userData.seasonLeaf&&m.color.g>m.color.r*1.06&&m.color.g>m.color.b*1.06)m.userData.seasonLeaf=m.userData.original.clone();let b=bins.get(key);if(!b){b={parent,m,geo,tier:parent===rich?'rich':'base',transforms:[]};bins.set(key,b)}const obj=new THREE.Object3D();obj.position.set(x,y,z);obj.rotation.y=yaw;obj.scale.set(w,h,d);obj.updateMatrix();b.transforms.push(obj.matrix.clone());return true;}
  const box=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'box',c,x,y,z,w,h,d,yaw);
  const cyl=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'cyl',c,x,y,z,w,h,d,yaw);
  const leaf=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'leaf',c,x,y,z,w,h,d,yaw);
  const cone=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'cone',c,x,y,z,w,h,d,yaw);
  function strip(m,a,b,offset,half,y){let dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.12)return;let nx=-dz/l,nz=dx/l;const p=(v,d)=>[v[0]+nx*d,y,v[1]+nz*d];quad(m,p(a,offset-half),p(b,offset-half),p(b,offset+half),p(a,offset+half),l/2,half);}
  const grass=new THREE.TextureLoader().load('materials/grass_color.jpg');grass.wrapS=grass.wrapT=THREE.RepeatWrapping;grass.colorSpace=THREE.SRGBColorSpace;built.push(grass);groundBaked=MapSynthMaterials.enabled?{grass:MapSynthMaterials.maps('grass_ground'),autumn:MapSynthMaterials.maps('forest_floor'),snow:MapSynthMaterials.maps('snow_windpack')}:null;const ground=groundBaked?bakedMaterial('grass_ground','#b6c4a7',.32):material('#b6c4a7',grass);groundRef=ground;grassRef=grass;snowRef=texture('asphalt',['#f2f3ee']);const ew=data.extentMeters[0]+12,ed=data.extentMeters[1]+12;grass.anisotropy=Math.min(4,scene.renderer?.capabilities?.getMaxAnisotropy?.()||1);quad(ground,[-ew/2,-.03,-ed/2],[ew/2,-.03,-ed/2],[ew/2,-.03,ed/2],[-ew/2,-.03,ed/2],ew/4,ed/4);
  function road(r){const [a,b]=r.points,l=Math.hypot(a[0]-b[0],a[1]-b[1]);if(l<.15)return;const isroad=/primary|secondary|tertiary|residential|service|unclassified/.test(r.kind);
   if(!RoadNetwork.motorKind(r.kind)){strip(foot,a,b,0,.9,.006);}
   stats.streets++;
  }
  for(const r of texturedWays(data))road(r);
  const bs=detailedBuildings(data);
  for(const {b,i,cx,cz} of bs){const h=b.height,m=wallStyles[i%wallStyles.length];stats.facades++;
   for(let j=0;j<b.points.length;j++){const p=b.points[j],q=b.points[(j+1)%b.points.length],dx=q[0]-p[0],dz=q[1]-p[1],len=Math.hypot(dx,dz);if(len<.001)continue;
    const ux=dx/len,uz=dz/len;let nx=-uz,nz=ux;if(nx*((p[0]+q[0])/2-cx)+nz*((p[1]+q[1])/2-cz)<0){nx=-nx;nz=-nz;}
    const pos=(v,y)=>[v[0],y,v[1]];quad(m,pos(p,0),pos(q,0),pos(q,h),pos(p,h),len/3.2,h/2.6);
    const yaw=-Math.atan2(uz,ux),wall=(parent,c,t,y,w,hh,depth,o=.08)=>box(parent,c,p[0]+dx*t+nx*o,y,p[1]+dz*t+nz*o,w,hh,depth,yaw);
    wall(base,style.base,.5,.2,len,.35,.11,.055);wall(base,style.trim,.5,h-.16,len,.27,.16,.06);
    if(len<4.7||h<2.7)continue;const n=Math.min(12,Math.max(1,Math.floor(len/4))),floors=Math.min(4,Math.max(1,Math.floor(h/3)));
    for(let row=0;row<floors;row++)for(let k=1;k<=n;k++){let y=1.725+row*3,t=k/(n+1);if(y+.8>h||stats.windows>=3000)continue;
     const frame=style.frame;wall(base,frame,t,y,1.30,1.29,.07,.082);wall(base,(i+row+k)%5===0?style.warm:style.glass,t,y,1.04,1.04,.032,.128);
     wall(rich,frame,t,y,.035,1.04,.04,.155);wall(rich,frame,t,y,1.04,.045,.04,.16);wall(rich,style.base,t,y-.70,1.41,.085,.22,.115);stats.windows++;
     // Only close faces get modeled relief; all trims stay on the wall, clear of sidewalks.
     if(len>7&&row<2&&near([p[0]+dx*t,p[1]+dz*t])<65&&stats.regionalDetails<850){
      if(city==='ufa'){wall(rich,style.frame,t,y+.76,1.46,.13,.11,.14);if(row===1&&i%3===0){wall(rich,style.shade,t,y-.80,1.55,.12,.22,.18);for(let u of [-.52,0,.52])wall(rich,style.trim,t+u/len,y-.51,.047,.46,.055,.255);wall(rich,style.trim,t,y-.27,1.46,.045,.06,.26);}}
      else if(city==='kazan'){wall(rich,style.frame,t,y+.72,1.47,.12,.11,.155);wall(rich,style.base,t,y+.86,1.05,.12,.09,.145);if(k===1||k===n)wall(rich,style.frame,t-.98/len,y, .19,2.36,.08,.094);}
      else{if(row===0){for(let g=0;g<5;g++)wall(rich,style.trim,t,y-.41+g*.204,1.08,.025,.045,.184);wall(rich,style.shade,t,y+.91,1.53,.17,.26,.20);}else{wall(rich,style.shade,t,y+.79,1.46,.10,.14,.155);wall(rich,style.base,t+.78/len,y,.12,1.19,.13,.13);}}
      stats.regionalDetails++;
     }
    }
    if(h>13.0&&len>5.5){const bottom=12,top=bottom+Math.floor((h-bottom)/3)*3;if(top>bottom){const pp=[p[0]+nx*.074,p[1]+nz*.074],qq=[q[0]+nx*.074,q[1]+nz*.074],cols=Math.max(1,Math.round(len/3.8)),rows=(top-bottom)/3;quad(upperWindows,pos(pp,bottom),pos(qq,bottom),pos(qq,top),pos(pp,top),cols,rows);stats.upperWindows=(stats.upperWindows||0)+cols*rows;}}
    if(len>7){let y=1.05;wall(rich,style.base,.5,y,1.2,2.07,.09,.12);wall(rich,style.shade,.5,y,1.01,1.94,.05,.19);wall(rich,style.trim,.5,2.15,1.44,.13,.34,.15);}
   }
  }
  const occupied=[];function spot(x,z){return canMove(x,z)&&!data.landmarks.some(l=>Math.hypot(x-l.point[0],z-l.point[1])<5.7)&&!experiences.some(e=>Math.hypot(x-e.pos.x,z-e.pos.z)<4.0)&&!occupied.some(p=>Math.hypot(x-p[0],z-p[1])<2.9);}
  let distance=0,next=8,stop=0;for(let i=1;i<data.route.length&&stop<24;i++){let a=data.route[i-1],b=data.route[i],dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.01)continue;const ux=dx/l,uz=dz/l,nx=-uz,nz=ux,yaw=-Math.atan2(uz,ux);while(next<=distance+l&&stop<24){let t=(next-distance)/l,x=a[0]+dx*t,z=a[1]+dz*t;for(let side of [1,-1]){let px=x+nx*side*3.6,pz=z+nz*side*3.6;if(!spot(px,pz))continue;occupied.push([px,pz]);const count=stop%4;
     cyl(rich,'#394a4c',px,1.75,pz,.095,3.5,.095);box(rich,'#4a5351',px,3.42,pz,.32,.1,.32);box(rich,'#ead4a0',px,3.25,pz,.27,.29,.27);cone(rich,'#3c5052',px,3.53,pz,.45,.28,.45);cyl(rich,'#676964',px,.15,pz,.24,.3,.24);stats.props++;
     let tx=px+ux*1.1,tz=pz+uz*1.1;
     if(count===0&&spot(tx,tz)){box(rich,'#795d43',tx,.45,tz,1.3,.09,.4,yaw);for(let d of [-.44,.44])box(rich,'#485453',tx+ux*d,.225,tz+uz*d,.09,.45,.25,yaw);box(rich,'#795d43',tx-nx*.15,.69,tz-nz*.15,1.3,.31,.07,yaw);stats.props++;}
     else if(count===1){cyl(rich,'#7f8580',tx,.36,tz,.36,.72,.36);cyl(rich,'#303b42',tx,.76,tz,.39,.07,.39);stats.props++;}
     else {cyl(rich,'#9a6d4a',tx,.24,tz,.68,.48,.68);if(city==='tahanan'){cyl(rich,'#806341',tx,1.55,tz,.18,2.6,.18);for(let k=0;k<6;k++){const a=k*Math.PI/3;leaf(rich,'#4a8f67',tx+Math.sin(a)*.55,2.91,tz+Math.cos(a)*.55,.36,.17,1.25,a)}}else{cyl(rich,'#72513d',tx,1.2,tz,.17,1.9,.17);leaf(rich,'#668e60',tx,2.4,tz,1.5,1.8,1.4);leaf(rich,'#799d66',tx+.4,2.75,tz,1.1,1.2,1.05)}stats.props++;}
     break;
    }next+=15;stop++;}distance+=l;}
  // Landscape clusters at the seven existing stops, kept clear of the walking lane.
  for(const lm of data.landmarks){const dx=lm.point[0]-lm.spawn[0],dz=lm.point[1]-lm.spawn[1],len=Math.hypot(dx,dz)||1,ux=dx/len,uz=dz/len,nx=-uz,nz=ux;for(const side of [-1,1])for(let i=0;i<2;i++){let x=lm.point[0]+nx*side*(6.0+i*2.6)+ux*(2.9+i*2.8),z=lm.point[1]+nz*side*(6.0+i*2.6)+uz*(2.9+i*2.8);if(!canMove(x,z)||experiences.some(e=>Math.hypot(x-e.pos.x,z-e.pos.z)<3.6)||occupied.some(p=>Math.hypot(x-p[0],z-p[1])<2.5))continue;occupied.push([x,z]);if(city==='tahanan'){cyl(rich,'#866c47',x,1.55,z,.19,3.1,.19);for(let k=0;k<7;k++){const a=k*Math.PI*2/7;leaf(rich,'#508d59',x+Math.sin(a)*.65,3.12,z+Math.cos(a)*.65,.34,.19,1.42,a)}}else{cyl(rich,'#775b43',x,1.65,z,.24,3.3,.24);leaf(rich,'#41674d',x,3.25,z,2.05,2.35,1.9);leaf(rich,'#76935d',x-.3,3.92,z+.1,1.35,1.3,1.3);leaf(rich,'#567c52',x+.58,3.45,z-.15,1.13,1.2,1.1)}stats.props++;}}
  // Textured place name plaques and extra seating/details near the existing experiences.
  for(const e of experiences){
    const lm=data.landmarks[e.landmark],p=e.pos,dx=lm.point[0]-p.x,dz=lm.point[1]-p.z,len=Math.hypot(dx,dz)||1,ux=dx/len,uz=dz/len,px=-uz,pz=ux,sgn=-Math.atan2(pz,px);
    const label=document.createElement('canvas');label.width=512;label.height=128;const g=label.getContext('2d');g.fillStyle='#152f3a';g.fillRect(0,0,512,128);g.strokeStyle='#c6ab6e';g.lineWidth=5;g.strokeRect(6,6,500,116);g.fillStyle='#f4dec0';g.font='bold 37px Georgia';g.textAlign='center';g.textBaseline='middle';g.fillText(e.title,256,48,470);g.font='20px system-ui';g.fillText('MEMORY WALK • '+city.toUpperCase(),256,90,470);
    const t=new THREE.CanvasTexture(label);t.colorSpace=THREE.SRGBColorSpace;built.push(t);const mat=material('#ffffff',t),geo=new THREE.PlaneGeometry(1.76,.44);built.push(geo);let sign=new THREE.Mesh(geo,mat);sign.position.set(p.x+ux*1.6,2.85,p.z+uz*1.6);sign.rotation.y=Math.atan2(ux,uz);rich.add(sign);
    for(const side of [-1,1]){let x=p.x+px*side*2.3,z=p.z+pz*side*2.3;if(!canMove(x,z))continue;cyl(rich,'#927152',x,.26,z,.58,.52,.58);leaf(rich,'#76925d',x,.65,z,.56,.62,.56);for(let i=0;i<3;i++)leaf(rich,city==='tahanan'?'#e59b70':'#bb8c94',x+Math.cos(i*2.1)*.2,.91,z+Math.sin(i*2.1)*.2,.18,.22,.18);stats.props++;}
  }
  // An offline reference photograph, not a pretend survey or copied facade.
  // Position above the learning sign on the existing first experience; no new ground obstacle.
  if(ref?.image&&experiences.length){const e=experiences[0],lm=data.landmarks[e.landmark],p=e.pos,dx=lm.point[0]-p.x,dz=lm.point[1]-p.z,n=Math.hypot(dx,dz)||1,ux=dx/n,uz=dz/n;
    const imageTex=new THREE.TextureLoader().load(ref.image);imageTex.colorSpace=THREE.SRGBColorSpace;built.push(imageTex);
    const photoMat=new THREE.MeshBasicMaterial({map:imageTex,side:THREE.DoubleSide,toneMapped:false}),photoH=2.45/(ref.aspect||1.72),photoGeo=new THREE.PlaneGeometry(2.45,photoH);built.push(photoMat,photoGeo);
    const photo=new THREE.Mesh(photoGeo,photoMat);photo.position.set(p.x+ux*1.65,3.8+photoH/2,p.z+uz*1.65);photo.rotation.y=Math.atan2(ux,uz);rich.add(photo);
    const c=document.createElement('canvas');c.width=768;c.height=128;const g=c.getContext('2d');g.fillStyle='#183443';g.fillRect(0,0,768,128);g.fillStyle='#fff2d1';g.textAlign='center';g.font='bold 34px sans-serif';g.fillText('REAL-WORLD REFERENCE',384,42,735);g.font='22px sans-serif';g.fillText(ref.creator+' | '+ref.license,384,90,735);
    const tx=new THREE.CanvasTexture(c);tx.colorSpace=THREE.SRGBColorSpace;const mt=new THREE.MeshBasicMaterial({map:tx,side:THREE.DoubleSide,toneMapped:false}),gg=new THREE.PlaneGeometry(2.45,.32);built.push(tx,mt,gg);const plaque=new THREE.Mesh(gg,mt);plaque.position.set(p.x+ux*1.65,3.59,p.z+uz*1.65);plaque.rotation.y=photo.rotation.y;rich.add(plaque);stats.referenceBoards++;
  }
  for(const [m,b] of texBins){if(!b.p.length)continue;const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(b.p,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(b.uv,2));geo.computeVertexNormals();geo.computeBoundingSphere();built.push(geo);b.parent.add(new THREE.Mesh(geo,m));stats.batches++;}
  for(const {parent,m,geo,tier,transforms} of bins.values()){const a=new THREE.InstancedMesh(geo,m,transforms.length);transforms.forEach((matrix,i)=>a.setMatrixAt(i,matrix));a.instanceMatrix.needsUpdate=true;a.computeBoundingSphere();parent.add(a);NaturalWorld.register(a,tier,transforms.length);stats.batches++;}
  apply();applyLight();
 }
 function clear(){group?.removeFromParent();groundRef=grassRef=snowRef=null;group=base=rich=null;panel=lightPanel=null;matList=[];breeze=[];}
 function applyContinuousLight(tint,fog,skyTint){for(const m of matList)if(m.color&&m.userData.original)m.color.copy(m.userData.original).multiply(tint);if(sceneRef){sceneRef.object3D.fog?.color.copy(fog);sceneRef.querySelector("a-sky")?.getObject3D("mesh")?.material?.color?.copy(skyTint)}}
 return {build,clear,setSeason,detailedBuildings,texturedWays,cycle,cycleLight,lines,lightLines,applyContinuousLight,restoreLight:applyLight,tick(){},get panel(){return panel},set panel(v){panel=v},get lightPanel(){return lightPanel},set lightPanel(v){lightPanel=v},get contactPoints(){return contactPoints.slice()},get stats(){return {...stats,season:seasonMode,quality:$('detailMode').value,light:$('streetLight').value,baseVisible:base?.visible,richVisible:rich?.visible}}};
})();
