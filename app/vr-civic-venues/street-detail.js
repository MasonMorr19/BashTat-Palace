'use strict';
window.StreetDetail=(()=>{
 const $=id=>document.getElementById(id);let group=null,base=null,rich=null,sceneRef=null,panel=null,lightPanel=null,matList=[],stats={facades:0,windows:0,streets:0,props:0,batches:0};let breeze=[];
 const qualityNames={rich:'Rich streets',balanced:'Balanced',classic:'Classic'};
 const lightNames={day:'Daylight',gold:'Golden hour',blue:'Blue hour'};
 function lines(){return [qualityNames[$('detailMode').value],'Select to cycle','No scene reload'];}
 function lightLines(){return [lightNames[$('streetLight').value],'Select to cycle','Illustrative lighting'];}
 function apply(){
  const m=$('detailMode').value;if(base)base.visible=m!=='classic';if(rich)rich.visible=m==='rich';for(const id of ['classicGround','classicDetailMap']){const e=$(id);if(e?.object3D)e.object3D.visible=m==='classic';}
  if(panel?.e?.isConnected)panel.draw('Street detail',lines());
  $('detailStatus').textContent=m==='classic'?'Original geometry; optional detail layers hidden.':stats.facades+' detailed facades • '+stats.windows+' windows • '+stats.streets+' textured ways'+(m==='rich'?' • '+stats.props+' street objects':'');
 }
 function applyLight(){
  const key=$('streetLight').value;const tint={day:'#ffffff',gold:'#ffddb6',blue:'#a5b9ed'}[key],fog={day:'#adc2c8',gold:'#dfbfa1',blue:'#8498b8'}[key];
  for(const m of matList)if(m.color&&m.userData.original){m.color.copy(m.userData.original).multiply(new THREE.Color(tint));}
  if(sceneRef){sceneRef.querySelector('a-sky')?.setAttribute('material','color',tint);sceneRef.setAttribute('fog',{type:'linear',color:fog,near:90,far:450});}
  if(lightPanel?.e?.isConnected)lightPanel.draw('Daylight',lightLines());
 }
 function cycle(){const a=Object.keys(qualityNames),i=a.indexOf($('detailMode').value);$('detailMode').value=a[(i+1)%a.length];apply();}
 function cycleLight(){const a=Object.keys(lightNames),i=a.indexOf($('streetLight').value);$('streetLight').value=a[(i+1)%a.length];applyLight();}
 $('detailMode').onchange=apply;$('streetLight').onchange=applyLight;
 function segmentDist(p,a,b){let dx=b[0]-a[0],dz=b[1]-a[1],d=dx*dx+dz*dz,t=d?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/d)):0;return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz)}
 function detailedBuildings(data){
 const near=p=>Math.min(...data.route.slice(1).map((b,i)=>segmentDist(p,data.route[i],b)));
 return data.buildings.map((b,i)=>({b,i,cx:b.points.reduce((n,p)=>n+p[0],0)/b.points.length,cz:b.points.reduce((n,p)=>n+p[1],0)/b.points.length})).map(v=>({...v,d:near([v.cx,v.cz])})).filter(v=>v.d<360).sort((a,b)=>a.d-b.d).slice(0,55);
 }
 function build({world,data,built,canMove,city,experiences,scene}){
  sceneRef=scene;group=new THREE.Group();base=new THREE.Group();rich=new THREE.Group();group.add(base,rich);world.object3D.add(group);group.name='Detailed street layers';
  matList=[];breeze=[];stats={facades:0,windows:0,streets:0,props:0,batches:0};let seed=1337;
  const rnd=()=>{seed=seed*16807%2147483647;return seed/2147483647};
  const near=p=>Math.min(...data.route.slice(1).map((b,i)=>segmentDist(p,data.route[i],b)));
  function material(color,map=null){const m=new THREE.MeshBasicMaterial({color,map,side:THREE.DoubleSide,toneMapped:false});m.userData.original=m.color.clone();built.push(m);matList.push(m);return m;}
  function texture(kind,palette){const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');x.fillStyle=palette[0];x.fillRect(0,0,256,256);
   if(kind==='brick'){for(let row=0;row<8;row++){for(let col=-1;col<5;col++){let x0=col*64+(row%2)*32,y0=row*32;x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(x0+2,y0+2,60,28);x.fillStyle='#ffffff20';x.fillRect(x0+3,y0+3,59,2);x.fillStyle='#00000028';x.fillRect(x0+2,y0+28,60,2);}}}
   if(kind==='stone'){for(let row=0;row<4;row++)for(let col=0;col<4;col++){x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(col*64+1,row*64+1,62,62);x.fillStyle='#ffffff28';x.fillRect(col*64+2,row*64+2,61,2);}}
   if(kind==='paving'){for(let row=0;row<8;row++)for(let col=-1;col<9;col++){x.fillStyle=palette[1+Math.floor(rnd()*(palette.length-1))];x.fillRect(col*32+(row%2)*16+1,row*32+1,30,30);}}
   for(let k=0;k<12500;k++){const alpha=.015+rnd()*.055;x.fillStyle=rnd()>.52?'rgba(255,255,255,'+alpha+')':'rgba(0,0,0,'+alpha+')';x.fillRect(rnd()*256,rnd()*256,1+rnd()*2,1+rnd()*2);}
   const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(4,scene.renderer?.capabilities?.getMaxAnisotropy?.()||1);built.push(t);return t;
  }
  const wallStyles=[
   material('#ffffff',texture('brick',['#b8a090','#b47a62','#c18e77','#a96e5a','#c49c84'])),
   material('#ffffff',texture('stone',['#bdb8ac','#ded6c8','#d4ccba','#c6c1ad','#e3dac6'])),
   material('#ffffff',texture('brick',['#b9ac99','#d0b48f','#c4a381','#e1c39e','#a99783'])),
   material('#ffffff',texture('stone',['#abb0ac','#b6bdb7','#c4cac2','#b0b7b5','#ced4cc']))
  ];
  const asphalt=material('#ffffff',texture('asphalt',['#5e6265'])),paving=material('#fff5df',(()=>{const t=new THREE.TextureLoader().load('materials/paving_color.jpg');t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;built.push(t);return t})()),foot=material('#ffffff',texture('paving',['#baa993','#d1c4ae','#c7b69d','#b4a68c']));
  for(const [m,n] of [[asphalt,-1],[foot,-2],[paving,-3]]){m.polygonOffset=true;m.polygonOffsetFactor=n;m.polygonOffsetUnits=n*2;}
  const texBins=new Map();
  function quad(m,a,b,c,d,u,v,parent=base){let bin=texBins.get(m);if(!bin){bin={p:[],uv:[],parent};texBins.set(m,bin)}const {p,uv}=bin;p.push(...a,...b,...c,...a,...c,...d);uv.push(0,0,u,0,u,v,0,0,u,v,0,v);}
  const shapes={box:new THREE.BoxGeometry(),cyl:new THREE.CylinderGeometry(.5,.5,1,8),leaf:new THREE.SphereGeometry(.5,9,6),cone:new THREE.ConeGeometry(.5,1,9)};
  built.push(...Object.values(shapes));
  const bins=new Map(),colors=new Map();
  const col=c=>{if(!colors.has(c))colors.set(c,material(c));return colors.get(c)};
  function item(parent,type,c,x,y,z,w,h,d,yaw=0){const m=col(c),geo=shapes[type],key=parent.uuid+type+c;let b=bins.get(key);if(!b){b={parent,m,geo,transforms:[]};bins.set(key,b)}const obj=new THREE.Object3D();obj.position.set(x,y,z);obj.rotation.y=yaw;obj.scale.set(w,h,d);obj.updateMatrix();b.transforms.push(obj.matrix.clone());return true;}
  const box=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'box',c,x,y,z,w,h,d,yaw);
  const cyl=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'cyl',c,x,y,z,w,h,d,yaw);
  const leaf=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'leaf',c,x,y,z,w,h,d,yaw);
  const cone=(parent,c,x,y,z,w,h,d,yaw=0)=>item(parent,'cone',c,x,y,z,w,h,d,yaw);
  function strip(m,a,b,offset,half,y){let dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(l<.12)return;let nx=-dz/l,nz=dx/l;const p=(v,d)=>[v[0]+nx*d,y,v[1]+nz*d];quad(m,p(a,offset-half),p(b,offset-half),p(b,offset+half),p(a,offset+half),l/2,half);}
  const grass=new THREE.TextureLoader().load('materials/grass_color.jpg');grass.wrapS=grass.wrapT=THREE.RepeatWrapping;grass.colorSpace=THREE.SRGBColorSpace;built.push(grass);const ground=material('#b6c4a7',grass);const ew=data.extentMeters[0]+12,ed=data.extentMeters[1]+12;grass.anisotropy=Math.min(4,scene.renderer?.capabilities?.getMaxAnisotropy?.()||1);quad(ground,[-ew/2,-.03,-ed/2],[ew/2,-.03,-ed/2],[ew/2,-.03,ed/2],[-ew/2,-.03,ed/2],ew/4,ed/4);
  function road(r){const [a,b]=r.points,l=Math.hypot(a[0]-b[0],a[1]-b[1]);if(l<.15)return;const isroad=/primary|secondary|tertiary|residential|service|unclassified/.test(r.kind);
   if(isroad){strip(asphalt,a,b,0,2.98,.023);for(const sign of [-1,1]){strip(paving,a,b,sign*3.48,.46,.026);strip(paving,a,b,sign*3.01,.055,.031);}
    if(l>6&&r.kind!=='service'){const dx=(b[0]-a[0])/l,dz=(b[1]-a[1])/l;for(let t=2;t<l-1;t+=7){box(rich,'#d9cbb0',a[0]+dx*t,.034,a[1]+dz*t,Math.min(2.1,l-t),.006,.065,-Math.atan2(dz,dx));}}
   }else{strip(foot,a,b,0,.9,.027);}
   stats.streets++;
  }
  const ways=data.roadSegments.map(r=>({r,d:near([(r.points[0][0]+r.points[1][0])/2,(r.points[0][1]+r.points[1][1])/2])})).filter(v=>v.d<65).sort((a,b)=>a.d-b.d).slice(0,500);for(const {r} of ways)road(r);
  const bs=detailedBuildings(data);
  for(const {b,i,cx,cz} of bs){const h=b.height,m=wallStyles[i%wallStyles.length];stats.facades++;
   for(let j=0;j<b.points.length;j++){const p=b.points[j],q=b.points[(j+1)%b.points.length],dx=q[0]-p[0],dz=q[1]-p[1],len=Math.hypot(dx,dz);if(len<.001)continue;
    const ux=dx/len,uz=dz/len;let nx=-uz,nz=ux;if(nx*((p[0]+q[0])/2-cx)+nz*((p[1]+q[1])/2-cz)<0){nx=-nx;nz=-nz;}
    const pos=(v,y)=>[v[0],y,v[1]];quad(m,pos(p,0),pos(q,0),pos(q,h),pos(p,h),len/3.2,h/2.6);
    const yaw=-Math.atan2(uz,ux),wall=(parent,c,t,y,w,hh,depth,o=.08)=>box(parent,c,p[0]+dx*t+nx*o,y,p[1]+dz*t+nz*o,w,hh,depth,yaw);
    wall(base,'#9b8b79',.5,.2,len,.35,.11,.055);wall(base,'#dbd0b7',.5,h-.16,len,.27,.16,.06);
    if(len<4.7||h<2.7)continue;const n=Math.min(12,Math.max(1,Math.floor(len/4))),floors=Math.min(4,Math.max(1,Math.floor(h/3)));
    for(let row=0;row<floors;row++)for(let k=1;k<=n;k++){let y=1.725+row*3,t=k/(n+1);if(y+.8>h||stats.windows>=3000)continue;
     const frame=i%3===0?'#ede0c8':'#c7bbab';wall(base,frame,t,y,1.30,1.29,.07,.082);wall(base,(i+row+k)%5===0?'#bfbaa1':'#456879',t,y,1.04,1.04,.032,.128);
     wall(rich,frame,t,y,.035,1.04,.04,.155);wall(rich,frame,t,y,1.04,.045,.04,.16);wall(rich,'#9e8f79',t,y-.70,1.41,.085,.22,.115);stats.windows++;
    }
    if(len>7){let y=1.05;wall(rich,'#9b8b77',.5,y,1.2,2.07,.09,.12);wall(rich,'#574b44',.5,y,1.01,1.94,.05,.19);wall(rich,'#d6c7a6',.5,2.15,1.44,.13,.34,.15);}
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
  for(const [m,b] of texBins){if(!b.p.length)continue;const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(b.p,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(b.uv,2));geo.computeBoundingSphere();built.push(geo);b.parent.add(new THREE.Mesh(geo,m));stats.batches++;}
  for(const {parent,m,geo,transforms} of bins.values()){const a=new THREE.InstancedMesh(geo,m,transforms.length);transforms.forEach((matrix,i)=>a.setMatrixAt(i,matrix));a.instanceMatrix.needsUpdate=true;a.computeBoundingSphere();parent.add(a);stats.batches++;}
  apply();applyLight();
 }
 function clear(){group?.removeFromParent();group=base=rich=null;panel=lightPanel=null;matList=[];breeze=[];}
 return {build,clear,detailedBuildings,cycle,cycleLight,lines,lightLines,tick(){},get panel(){return panel},set panel(v){panel=v},get lightPanel(){return lightPanel},set lightPanel(v){lightPanel=v},get stats(){return {...stats,quality:$('detailMode').value,light:$('streetLight').value,baseVisible:base?.visible,richVisible:rich?.visible}}};
})();
