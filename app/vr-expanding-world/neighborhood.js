'use strict';
// Original, illustrative street-life vignettes, no external textures or recordings.
// Small opaque volumes, never coplanar decals; distant detail is culled.
window.Neighborhood=(()=>{
 const T=THREE;
 let group=null,solids=[],plots=[],stats={},labels=[],batches=[],lastQuality='';
 const $=id=>document.getElementById(id);
 const color={wood:'#74573d',wood2:'#b48c60',metal:'#384b4e',stone:'#b2a595',ivory:'#e5dbc7',leaf:'#547d4b',lightleaf:'#739657',flower:'#bd7b71',glass:'#527985',awning:'#a9544c',gold:'#d4aa6a'};
 const names={
  ufa:['Сәй','Китап','Баҙар','Туҡталыш','Баҡса','Һыу','Өй'],
  kazan:['Чәй','Китап','Базар','Тукталыш','Бакча','Су','Өй'],
  tahanan:['Tsaa','Aklat','Palengke','Hintayan','Hardin','Tubig','Bahay']
 };
 const english=['Tea stall','Book kiosk','Market stall','Waiting shelter','Flower garden','Water & rest','Neighborhood porch'];
 const dist=(x,z,p)=>Math.hypot(x-p[0],z-p[1]);
 function segment(p,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz;const t=l?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l)):0;return Math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t)}
 function blocks(x,z){if(!group?.visible)return false;return solids.some(v=>Math.hypot(x-v.x,z-v.z)<v.r);}
 function clear(){group?.removeFromParent();group=null;solids=[];plots=[];labels=[];batches=[];stats={};lastQuality='';}
 function build({world,data,built,canMove,city,experiences,rooms}){
  clear();group=new T.Group();group.name='Neighborhood street-life V30';world.object3D.add(group);stats={plots:0,props:0,signs:0,batches:0,instances:0};
  const geo={box:new T.BoxGeometry(),cyl:new T.CylinderGeometry(.5,.5,1,8),leaf:new T.SphereGeometry(.5,8,5),cone:new T.ConeGeometry(.5,1,8)};
  built.push(...Object.values(geo));const mat=new T.MeshBasicMaterial({color:'#ffffff',toneMapped:false});built.push(mat);
  const bin=new Map(),pbrMats=new Map();
  function surface(type,c,w,h,d){if(type!=='box'&&type!=='cyl')return 'plain';if(c===color.wood||c===color.wood2)return 'fine_grained_wood';if(c===color.metal)return 'green_metal_rust';if(c===color.stone)return city==='tahanan'&&type==='box'&&w>1.2&&h<.25?'terracotta_floor_tiles':'concrete_wall_009';return 'plain'}
  function mappedMaterial(k){if(k==='plain')return mat;if(pbrMats.has(k))return pbrMats.get(k);const tx=(suffix,srgb)=>{const t=new T.TextureLoader().load('physical/materials/'+k+'-'+suffix+'.jpg');if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;built.push(t);return t};const p=new T.MeshStandardMaterial({color:'#ffffff',map:tx('color',true),normalMap:tx('normal',false),roughnessMap:tx('rough',false),normalScale:new T.Vector2(.68,.68),roughness:1,metalness:k==='green_metal_rust'?.18:0});built.push(p);pbrMats.set(k,p);return p}

  function part(type,c,x,y,z,w,h,d,yaw=0){const materialKey=surface(type,c,w,h,d),key=type+"|"+materialKey;let b=bin.get(key);if(!b){b=[];bin.set(key,b)}const obj=new T.Object3D();obj.position.set(x,y,z);obj.scale.set(w,h,d);obj.rotation.y=yaw;obj.updateMatrix();b.push({m:obj.matrix.clone(),c:new T.Color(materialKey==="plain"?c:"#ededed")});stats.instances++;}
  const box=(...a)=>part('box',...a),cyl=(...a)=>part('cyl',...a),leaf=(...a)=>part('leaf',...a),cone=(...a)=>part('cone',...a);
  const pathDist=(x,z)=>Math.min(...data.route.slice(1).map((p,i)=>segment([x,z],data.route[i],p)));
  function spot(x,z,r){return pathDist(x,z)>r+1.8&&canMove(x,z)&&[0,1,2,3,4,5,6,7].every(i=>canMove(x+Math.cos(i*Math.PI/4)*r,z+Math.sin(i*Math.PI/4)*r))&&!data.landmarks.some(l=>dist(x,z,l.spawn)<r+2.2||dist(x,z,l.point)<r+1.8)&&!experiences.some(e=>Math.hypot(x-e.pos.x,z-e.pos.z)<r+3.5)&&!rooms.some(v=>Math.hypot(x-v.x,z-v.z)<r+5)&&!plots.some(p=>Math.hypot(x-p.x,z-p.z)<r+4.5);}
  function sign(plot,title,subtitle,y,height=.46,width=2.2){
   const c=document.createElement('canvas');c.width=900;c.height=320;const g=c.getContext('2d');SignLanguage.paint(g,c.width,c.height,SignLanguage.shop(city,subtitle),{icon:subtitle,accent:'#e4b775'});height=Math.max(height,.67);
   const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;const m=new T.MeshBasicMaterial({map:tex,toneMapped:false}),geo=new T.PlaneGeometry(width,height);built.push(tex,m,geo);
   const mesh=new T.Mesh(geo,m);mesh.position.set(plot.x+plot.fx*1.21,y,plot.z+plot.fz*1.21);mesh.rotation.y=plot.yaw;group.add(mesh);labels.push(mesh);stats.signs++;
  }
  function bench(B,x,z){B(box,color.metal,x,.23,z-.39,.09,.46,.65);B(box,color.metal,x,.23,z+.39,.09,.46,.65);B(box,color.wood2,x,.48,z, .52,.10,1.25);B(box,color.wood,x-.22,.76,z,.085,.44,1.25);}
  function planters(B,x,z){B(cyl,color.stone,x,.22,z,.58,.44,.58);B(leaf,color.leaf,x,.59,z,.61,.56,.61);for(let j=0;j<5;j++){const a=j*Math.PI*2/5;B(leaf,j%2?color.flower:'#e7c47b',x+Math.cos(a)*.15,.82,z+Math.sin(a)*.15,.18,.17,.18);}}
  function lamp(B,x,z){B(cyl,color.metal,x,1.24,z,.09,2.48,.09);B(box,color.gold,x,2.48,z,.25,.34,.25);B(cone,color.metal,x,2.75,z,.42,.23,.42);}
  function exhibit(plot,i){
   const {x,z,fx,fz,yaw}=plot,ux=fz,uz=-fx;
   const B=(fn,c,a,y,b,w,h,d,turn=0)=>fn(c,x+ux*a+fx*b,y,z+uz*a+fz*b,w,h,d,yaw+turn);
   // Foundations are raised solid slabs rather than overlapping planes.
   B(box,color.stone,0,.075,0,3.0,.15,2.65);
   if(i<=2){ // market, tea and book kiosks, differing inventory.
    B(box,color.wood,0,.67,-.36,2.7,1.18,1.30);B(box,color.wood2,0,1.29,-.19,2.94,.12,1.66);
    for(const a of [-1.22,1.22])for(const b of [-.96,.71])B(box,color.wood,a,1.82,b,.115,1.30,.115);
    B(box,color.ivory,0,2.56,-.1,3.06,.17,2.20);
    for(let k=0;k<7;k++)B(box,k%2?color.ivory:(city==='tahanan'?'#4d8f77':color.awning),-1.31+k*.435,2.47,.92,.39,.13,.48);
    for(let k=0;k<5;k++){const a=-1.08+k*.54;
     if(i===0){B(cyl,color.ivory,a,1.43,.22,.18,.20,.18);B(cyl,'#b68b4e',a,1.55,.22,.13,.035,.13);}
     else if(i===1){for(let j=0;j<3;j++)B(box,['#8b534c','#426b77','#b69c62'][j],a+j*.13,1.47,.08,.11,.25,.32);}
     else{B(box,color.wood2,a,1.43,.13,.43,.17,.52);for(let j=0;j<3;j++){const xx=a+(j-1)*.12,zz=.08+j%2*.14;
       if(city!=='tahanan'&&k===0){B(cone,'#d77835',xx,1.60,zz,.13,.32,.13);B(leaf,'#68934e',xx,1.75,zz,.075,.14,.085);}
       else if(city!=='tahanan'&&k===1){B(leaf,'#7d9b50',xx,1.62,zz,.23,.21,.24);B(leaf,'#a6b870',xx-.04,1.66,zz,.14,.13,.12);B(leaf,'#64854c',xx+.05,1.64,zz,.12,.13,.14);}
       else if(city!=='tahanan'&&k===2){B(leaf,'#426d43',xx,1.56,zz,.105,.095,.31,.32);B(leaf,'#73975b',xx,1.605,zz,.035,.025,.23,.32);}
       else if(k===0){B(leaf,'#a9718a',xx,1.58,zz,.17,.20,.17);B(leaf,'#658252',xx,1.70,zz,.035,.10,.035);}
       else if(k===1){B(leaf,'#e8bc46',xx,1.56,zz,.10,.095,.30,.35);B(leaf,'#e8bc46',xx+.03,1.61,zz-.11,.085,.115,.12,.35);B(leaf,'#7d7846',xx+.045,1.67,zz-.13,.035,.047,.045);}
       else if(k===2){B(leaf,'#ded254',xx,1.57,zz,.16,.16,.21);}
       else if(k===3){B(leaf,'#b44a46',xx,1.58,zz,.18,.18,.18);B(leaf,'#547d4b',xx,1.68,zz,.06,.04,.11);}
       else{B(leaf,'#6b974e',xx,1.58,zz,.18,.18,.18);}}}
    }
    if(city==='tahanan'){B(box,'#596b72',0,2.35,-1.04,2.84,.22,.10);B(box,'#c5a14e',0,2.34,.96,2.76,.19,.07);for(let j=0;j<4;j++){B(box,'#435960',0,1.47+j*.17,-1.02,2.52,.045,.07);B(box,'#667d83',0,1.47+j*.17,-.98,2.49,.022,.025)}for(const a of [-1.05,1.05])B(box,'#adbbc0',a,2.08,-.95,.27,.21,.12);}
    if(i===0){B(box,'#c6c8c2',.60,1.370,.40,.035,.018,.24);B(leaf,'#ced0cc',.60,1.375,.54,.095,.025,.115);}
    if(i===1){for(let j=0;j<3;j++)B(box,'#f2e5c7',.85,1.38+j*.018,.38,.29,.018,.21,.14);}
    sign(plot,names[city][i],english[i],2.16);solids.push({x,z,r:1.22});
   }else if(i===3){ // shelter with an open front and opaque backing.
    B(box,color.glass,0,1.35,-1.09,2.9,2.34,.16);
    for(const a of [-1.37,1.37])for(const b of [-1.08,.85])B(box,color.metal,a,1.3,b,.11,2.40,.11);
    B(box,color.metal,0,2.59,-.10,3.24,.15,2.36);B(box,color.wood2,0,.58,-.65,2.27,.12,.55);for(const a of [-.8,.8])B(box,color.metal,a,.35,-.65,.09,.46,.48);
    sign(plot,names[city][i],english[i],2.29);solids.push({x,z,r:1.10});
   }else if(i===4){ // flower beds, fountain-like planted bowl.
    B(cyl,color.stone,0,.29,0,1.44,.48,1.44);B(leaf,color.leaf,0,.62,0,1.25,.65,1.25);
    for(let j=0;j<12;j++){const a=j*Math.PI*2/12;B(leaf,j%3?color.flower:'#e0be64',Math.cos(a)*.49,.86,Math.sin(a)*.49,.21,.23,.21);}
    planters(B,-1.08,.8);planters(B,1.08,.8);lamp(B,-1.12,-.91);sign(plot,names[city][i],english[i],1.45);solids.push({x,z,r:.85});
   }else if(i===5){ // water jars, seating and a shaded rest pavilion.
    B(cyl,'#967956',0,.54,-.2,.69,.83,.69);B(cyl,color.ivory,0,.99,-.2,.56,.09,.56);
    for(const a of [-1.2,1.2]){B(box,color.wood,a,1.34,-.8,.12,2.46,.12);B(box,color.wood,a,1.34,.8,.12,2.46,.12);}
    B(box,'#5d786e',0,2.64,0,3.09,.16,2.33);bench(B,-.78,0);planters(B,1,.62);sign(plot,names[city][i],english[i],2.28);solids.push({x,z,r:.74});
   }else{ // a porch framed in decorative wood, with lanterns and plants.
    B(box,'#a98f72',0,1.23,-1.05,2.84,2.2,.21);B(box,color.wood,0,1.12,-.90,.88,1.87,.13);
    for(const a of [-1,1]){B(box,color.glass,a,1.5,-.90,.58,.76,.13);B(box,color.wood2,a,1.39,.85,.13,2.48,.13);B(box,color.gold,a,2.36,.85,.22,.29,.22);}
    B(box,color.awning,0,2.72,-.08,3.15,.20,2.36);bench(B,-.76,.13);planters(B,1.04,.45);sign(plot,names[city][i],english[i],2.32);solids.push({x,z,r:1.05});
   }
   stats.props+=1;stats.plots++;
  }
  for(let i=0;i<data.landmarks.length;i++){
   const lm=data.landmarks[i],dx=lm.point[0]-lm.spawn[0],dz=lm.point[1]-lm.spawn[1],l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l,nx=-uz,nz=ux;
   let chosen=null;
   outer:for(const r of [8,11,14,17,21])for(const a of [0,4,-4,8,-8])for(const side of [i%2?1:-1,i%2?-1:1]){let x=lm.point[0]+nx*side*r+ux*a,z=lm.point[1]+nz*side*r+uz*a;if(!spot(x,z,1.85))continue;const fx0=lm.point[0]-x,fz0=lm.point[1]-z,n=Math.hypot(fx0,fz0);chosen={x,z,fx:fx0/n,fz:fz0/n,yaw:Math.atan2(fx0,fz0),i};break outer;}
   if(chosen){plots.push(chosen);exhibit(chosen,i);}
  }
  // Add separate small rest islands, avoiding the main walk and the exhibits.
  let length=0,next=14,added=0;
  for(let i=1;i<data.route.length&&added<10;i++){
   const a=data.route[i-1],b=data.route[i],dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz);if(len<.1)continue;
   const ux=dx/len,uz=dz/len,nx=-uz,nz=ux;
   while(next<=length+len&&added<10){const t=(next-length)/len,x=a[0]+dx*t,z=a[1]+dz*t;for(const side of [1,-1]){const X=x+nx*side*7.1,Z=z+nz*side*7.1;if(!spot(X,Z,1.25))continue;const yaw=Math.atan2(-nx*side,-nz*side);box(color.stone,X,.075,Z,1.65,.15,1.45,yaw);box(color.wood2,X,.53,Z,1.24,.11,.43,yaw);for(const sign of [-1,1])box(color.metal,X+ux*sign*.42,.30,Z+uz*sign*.42,.09,.45,.35,yaw);cyl(color.stone,X+nx*side*.61,.25,Z+nz*side*.61,.40,.43,.40);leaf(color.lightleaf,X+nx*side*.61,.62,Z+nz*side*.61,.60,.60,.60);plots.push({x:X,z:Z,i:-1});added++;stats.props++;break;}next+=27;}
   length+=len;
  }
  for(const [key,items] of bin){const [type,materialKey]=key.split("|");const mesh=new T.InstancedMesh(geo[type],mappedMaterial(materialKey),items.length);items.forEach((v,i)=>{mesh.setMatrixAt(i,v.m);mesh.setColorAt(i,v.c)});mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();if(type==='leaf')mesh.userData.seasonColors=items.map(v=>v.c.clone());group.add(mesh);batches.push(mesh);stats.batches++;}
  tick(0,false);
 }
 function tick(t,motion,head){if(!group)return;const q=$('detailMode')?.value||'rich';if(q!==lastQuality){group.visible=q==='rich';lastQuality=q;}if(!group.visible||!head)return;for(const m of labels){const d=Math.hypot(head.x-m.position.x,head.z-m.position.z);m.visible=d<90;}}
 function setSeason(mode){const c=new T.Color();for(const m of batches){const arr=m.userData.seasonColors;if(!arr)continue;for(let i=0;i<arr.length;i++){const o=arr[i];c.copy(o);if(o.g>o.r*1.08&&o.g>o.b*1.08){const tint=({winter:'#dce6df',autumn:'#b77b43',spring:'#9ab96b',monsoon:'#518963',dry:'#a4a968'})[mode];if(tint)c.lerp(new T.Color(tint),mode==='winter'?.7:mode==='autumn'?.80:.40)}m.setColorAt(i,c)}m.instanceColor.needsUpdate=true}}
 return {build,clear,tick,blocks,setSeason,get info(){return {...stats,visible:group?.visible,plots:plots.map(p=>({x:p.x,z:p.z,i:p.i,fx:p.fx,fz:p.fz,yaw:p.yaw})),solids:solids.length}}};
})();
