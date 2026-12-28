'use strict';
// Reusable original low-poly venue decorations; no remote assets.
window.VenueAssets=(()=>{
 const T=THREE,$=id=>document.getElementById(id);let packs=[],stats={parts:0,batches:0,signs:0,spectators:0,exhibits:0,schoolItems:0,entrances:0},last=null;
 const C={dark:'#293e47',wood:'#886b48',light:'#d4bb8e',red:'#ad6454',cream:'#e6d9b6',blue:'#487b8a',green:'#779868',metal:'#6c797a',gold:'#e0b16a'};
 function clear(){for(const p of packs){p.out.removeFromParent();p.inside.removeFromParent();}packs=[];stats={parts:0,batches:0,signs:0,spectators:0,exhibits:0,schoolItems:0,entrances:0};last=null;}
 function status(){const e=$('venueAssetStatus');if(e)e.textContent=stats.parts+' small mesh instances · '+stats.signs+' signs · '+stats.spectators+' seated spectators · '+stats.exhibits+' display objects · '+stats.schoolItems+' classroom details';}
 function tick(active){const on=$('venueDetail')?.checked!==false;if(on!==last){for(const p of packs){p.out.visible=on;p.inside.visible=on;}last=on;status();}if(active){const p=packs.find(p=>p.key===active.key);if(p?.score&&p.score.last!==(active.shots||0)){p.score.last=active.shots||0;p.score.paint(p.score.last);}}}
 function decorate(v,built,city){
  const out=new T.Group(),inside=new T.Group();out.name='Entrance asset layer';inside.name='Venue furnishing asset layer';v.exterior.add(out);v.insideGroup.add(inside);const pack={key:v.key,out,inside,score:null};packs.push(pack);
  const geo={box:new T.BoxGeometry(),cyl:new T.CylinderGeometry(.5,.5,1,9),cone:new T.ConeGeometry(.5,1,10),sphere:new T.SphereGeometry(.5,9,6),ring:new T.TorusGeometry(.5,.07,6,20),skirt:new T.CylinderGeometry(.29,.5,1,12)};
  built.push(...Object.values(geo));const mat=new T.MeshBasicMaterial({color:'#ffffff',toneMapped:false});built.push(mat);const fabric=MapSynthMaterials.enabled?MapSynthMaterials.make('cloth_neutral',{repeat:[4,4],strength:.22}):null;if(fabric)built.push(fabric);const bins=new Map();
  function part(parent,type,col,x,y,z,w,h,d,yaw=0,rx=0,rz=0,cloth=false){let key=parent.uuid+type+cloth,b=bins.get(key);if(!b){b={parent,type,cloth,list:[]};bins.set(key,b);}let o=new T.Object3D();o.position.set(x,y,z);o.scale.set(w,h,d);o.rotation.set(rx,yaw,rz);o.updateMatrix();b.list.push({matrix:o.matrix.clone(),color:new T.Color(col)});stats.parts++;}
  const B=(...a)=>part(inside,'box',...a),Y=(...a)=>part(inside,'cyl',...a),S=(...a)=>part(inside,'sphere',...a),R=(...a)=>part(inside,'ring',...a),Q=(...a)=>part(inside,'cone',...a);
  function sign(parent,x,y,z,w,h,title,lines,ang=0,style='dark'){
   const c=document.createElement('canvas');c.width=768;c.height=384;const g=c.getContext('2d'),tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;const m=new T.MeshBasicMaterial({map:tex,toneMapped:false}),geom=new T.PlaneGeometry(w,h);built.push(tex,m,geom);const mesh=new T.Mesh(geom,m);mesh.position.set(x,y,z);mesh.rotation.y=ang;parent.add(mesh);stats.signs++;
   function paint(head,body){const labels=SignLanguage.interior(city,head);const lines=labels.length>1?labels.concat(body.slice(0,2)):labels.concat(body);SignLanguage.paint(g,768,384,lines,{theme:style==='school'?'school':'civic',accent:'#e5c082'});tex.needsUpdate=true}
   paint(title,lines);return paint;
  }
  // Exterior columns, overhead lamps, awning trim, framed decorative panels.
  const w=v.w,d=v.d;for(const x of [-2.55,2.55]){part(out,'box',C.dark,x,1.27,d/2+.12,.22,2.54,.22);part(out,'box',C.gold,x,2.80,d/2+.23,.32,.40,.23);part(out,'cone',C.dark,x,3.07,d/2+.23,.47,.17,.42);}
  for(const x of [-1.83,1.83]){part(out,'cyl',C.light,x,.20,d/2+.27,.48,.4,.48);part(out,'sphere',C.green,x,.54,d/2+.27,.59,.45,.59);for(let j=0;j<4;j++)part(out,'sphere',j%2?'#b76f67':C.gold,x+Math.cos(j*Math.PI/2)*.15,.76,d/2+.27+Math.sin(j*Math.PI/2)*.15,.16,.16,.16);}
  part(out,'box',C.wood,0,3.83,d/2+.22,5.7,.18,.52);for(let i=0;i<10;i++)part(out,'box',i%2?C.gold:C.dark,-2.5+i*.55,4.04,d/2+.28,.39,.14,.18);
  stats.entrances++;
  const iw=v.iw,id=v.id;function staff(role,gender,x,z,index,context){const p=NPCWardrobe.record(v.key+'-'+role,NPCWardrobe.profile(city,role,index,gender,context));NPCWardrobe.full((t,c,dx,y,dz,w,h,d,rz=0)=>part(inside,t,c,x+dx,y,z+dz,w,h,d,0,0,rz,!!fabric&&[p.color,p.accent,p.leg].includes(c)),p,index);v.colliders.push({x,z,w:.62,d:.55,detail:true});}
  // All venue interiors get wall skirting, structural beams, wall labels and lamps.
  for(const side of [-1,1]){B(C.dark,side*(iw/2-.20),.38,0,.15,.42,id-.3);for(const z of [-id*.30,0,id*.30]){B(C.wood,side*(iw/2-.22),1.7,z,.17,2.7,.21);B(C.gold,side*(iw/2-.38),2.88,z,.24,.34,.34);B(C.dark,side*(iw/2-.42),3.10,z,.25,.11,.45);}}
  sign(inside,0,3.1,id/2-.18,3.6,.8,'EXIT',['Return to the neighborhood'] ,Math.PI);
  if(v.kind===0){
   const rink=city==='tahanan'?40:58,il=city==='tahanan'?20:29;
   // Seated background spectators: staggered, original silhouettes in three rows.
   for(const side of [-1,1])for(let row=0;row<5;row++)for(let j=0;j<30;j++){
    if((j+row+(side===1?1:0))%3===0)continue;
    let x=side*(rink/2+1.3+row*.79),z=-il/2+.46+j*(il/30),seat=.55+row*.64,p=NPCWardrobe.record(v.key+'-fan-'+side+'-'+row+'-'+j,NPCWardrobe.profile(city,'Spectator',j+row*30+(side===1?150:0),'unspecified','spectator')),col=p.color,skin=['#c79470','#b37c59','#dfae89'][j%3];
    part(inside,'box',col,x,seat+.40,z,.38,.52,.40,0,0,0,!!fabric);S(skin,x,seat+.79,z,.26,.26,.26);S(C.dark,x,seat+.90,z,.265,.11,.265);B('#43464b',x-side*.22,seat+.16,z-.12,.30,.14,.17);B('#43464b',x-side*.22,seat+.16,z+.12,.30,.14,.17);const yaw=-side*Math.PI/2;NPCWardrobe.fan((t,c,dx,y,dz,w,h,d,rz=0)=>part(inside,t,c,x+Math.cos(yaw)*dx+Math.sin(yaw)*dz,seat+y,z-Math.sin(yaw)*dx+Math.cos(yaw)*dz,w,h,d,yaw,0,rz,!!fabric),p);stats.spectators++;
   }
   // Equipment rack and puck bins along the rear wall, out of the walking lane.
   for(const side of [-1,1]){const x=side*7.3,z=-id/2+.53;B(C.dark,x,.64,z,2.7,1.27,.60);B(C.wood,x,1.32,z,2.84,.12,.71);for(let j=0;j<6;j++){const p=x-1.08+j*.43;B(C.light,p,1.88,z,.055,1.18,.055,0,0,-.10);B(C.dark,p+.12,1.33,z,.30,.06,.07);Y('#353c43',p,1.40,z+.26,.14,.07,.14);}v.colliders.push({x,z,w:2.9,d:.73,detail:true});}
   // Four original hanging banners, clear of the arena interior.
   for(const side of [-1,1]){for(const x of [-7,7]){B(C.blue,x,6.4,side*(id/2-.3),2.2,1.6,.11);B(C.gold,x,5.85,side*(id/2-.22),1.8,.11,.04);}}
   staff('Arena attendant','woman',3,v.id/2-4,7,'staff');staff('Equipment attendant','man',-v.iw/2+5,-v.id/2+4,8,'staff');for(const side of [-1,1]){const x=side*(v.iw/2-3.5);for(const z of [-14,0,14]){B(C.dark,x,.52,z,3.3,1.04,2.1);B(C.wood,x,1.12,z,3.5,.15,2.3);for(let j=0;j<4;j++)B(j%2?C.gold:C.blue,x-1.25+j*.8,1.38,z,.48,.34,.44);v.colliders.push({x,z,w:3.5,d:2.3,detail:true});}}const title=city==='tahanan'?'COURT SCORE':'PRACTICE SCORE';
   const paint=sign(inside,0,9.75,.41,7.0,2.10,title,['00 shots','Select the practice station']);
   pack.score={last:-1,paint(n){paint(title,[String(n).padStart(2,'0')+' shots','Great work — keep practicing']);}};
   sign(inside,0,9.75,-.41,7.0,2.1,title,['Sports & language practice'],Math.PI);
   sign(inside,-7.3,2.9,id/2-.19,2.5,.72,'TICKETS',['Admission and recall'],Math.PI);sign(inside,7.3,2.9,id/2-.19,2.5,.72,'CONCOURSE',['Follow the learning cards'],Math.PI);
   // Entrance shelves with tidy gear; all pieces above existing displays or at wall.
   for(const x of [-10.75,10.75]){for(let i=0;i<3;i++){B(C.wood,x,.48+i*.45,-id/2+.45,1.45,.08,.51);for(let j=0;j<4;j++)S(j%2?C.red:C.blue,x-.50+j*.33,.65+i*.45,-id/2+.45,.24,.23,.22);}v.colliders.push({x,z:-id/2+.45,w:1.6,d:.7,detail:true});}
  }else if(v.kind===1){
   staff('Heritage host','woman',5.1,2.3,4,'heritage');staff('Gallery attendant','man',-5.1,2.3,1,'staff');if(MapSynthMaterials.enabled){for(const side of [-1,1]){const material=MapSynthMaterials.make(side===-1?'mural_gilded':'mural_vine',{strength:.23,double:true}),geometry=new T.PlaneGeometry(2.35,1.57),panel=new T.Mesh(geometry,material);panel.position.set(side*3.8,3.88,-id/2+.18);panel.name='Original generated decorative ornament study';inside.add(panel);built.push(material,geometry)}}const z=-3.3;
   // Artifacts share V32's five pedestals: replace generic cylinders with detailed upper objects.
   for(let i=0;i<5;i++){
    const x=(i-2)*2.6;
    if(i===0){Y('#a76d4c',x,1.88,z,.40,.34,.40);S('#bb8c63',x,2.06,z,.62,.46,.61);Y('#9a6b4c',x,2.31,z,.32,.14,.32);for(const y of [1.99,2.15])R(C.gold,x,y,z,.56,.56,.56,0,Math.PI/2);}
    else if(i===1){B(C.wood,x,1.78,z,.75,.13,.45);for(let j=0;j<5;j++)B(j%2?C.red:C.gold,x-.24+j*.12,1.90,z,.10,.11,.38);B(C.cream,x,1.99,z,.76,.06,.42);}
    else if(i===2){B(C.wood,x-.35,1.94,z,.10,.82,.10);B(C.wood,x+.35,1.94,z,.10,.82,.10);B(C.wood,x,2.34,z,.80,.11,.12);B(C.wood,x,1.52,z,.80,.11,.12);B(C.red,x,1.94,z,.61,.69,.05);for(let j=0;j<5;j++)B(j%2?C.gold:C.cream,x,1.67+j*.14,z+.04,.52,.045,.025);}
    else if(i===3){for(let j=0;j<3;j++)B([C.dark,C.red,C.blue][j],x,1.55+j*.15,z,.65-j*.05,.12,.43);B(C.cream,x,2.0,z,.58,.07,.40);}
    else{Y(C.wood,x,2.04,z,.075,.89,.075,0,0,.35);for(let j=0;j<4;j++)S(C.dark,x-.13+j*.071,1.88+j*.14,z+.044,.041,.042,.025);B(C.wood,x,1.55,z,.74,.08,.39);}
    sign(inside,x,2.63,z+.58,1.4,.62,['Ceramic study','Pattern study','Textile study','Book collection','Craft study'][i],['Original illustrative object']);
    stats.exhibits++;
   }
   sign(inside,0,2.9,-id/2+.2,5.0,1.15,'HERITAGE GALLERY',['Objects as memory cues','Observe • describe • recall']);
   for(const side of [-1,1])for(let i=0;i<3;i++){const z=-2.8+i*2.5;const x=side*(iw/2-.30);sign(inside,x,2.92,z,1.5,.55,['Material','Shape','Memory'][i],['Look closely'],side===1?-Math.PI/2:Math.PI/2);}
  }else{
   staff('Female teacher','woman',4.9,-3.9,2,'staff');staff('Male teacher','man',-4.5,-.5,3,'staff');const words=v.words.slice(0,2).map(p=>p.word+' = '+p.gloss);
   sign(inside,0,2.00,-id/2+.335,4.88,1.44,'TODAY’S LESSON',words,0,'school');
   // Structured desks, exercise books, pencil/pen holders, schoolbags.
   for(let row=0;row<3;row++)for(const x of [-3,-.95,.95,3]){const z=-2.4+row*1.65;B('#e3d1a3',x,.887,z,.34,.035,.24);for(let j=0;j<3;j++)B('#798283',x-.10+j*.085,.912,z,.050,.012,.17);Y(C.red,x+.28,.86,z,.07,.075,.07);B(row%2?C.blue:C.red,x+.42,.27,z+.73,.22,.39,.25);stats.schoolItems+=5;}
   // Teacher desk essentials and bookcase against side wall.
   B(C.dark,-.63,1.04,-4.2,.51,.12,.32);B(C.cream,.53,1.04,-4.2,.52,.12,.35);Y(C.gold,.02,1.11,-4.2,.19,.26,.19);
   const x=-iw/2+.53,z=-3.3;B(C.wood,x,1.28,z,.80,2.30,2.4);for(let y=.5;y<2.2;y+=.42){B(C.light,x,y,z,.88,.085,2.34);for(let j=0;j<7;j++)B([C.red,C.blue,C.green,C.gold][j%4],x+.22,y+.18,z-.94+j*.28,.36,.31,.17);}v.colliders.push({x,z,w:.9,d:2.5,detail:true});
   sign(inside,iw/2-.2,2.31,-2.5,2.5,1.1,'CLASSROOM',['Practice • recall • repeat','Your local vocabulary'], -Math.PI/2,'school');
   stats.schoolItems+=12;
  }
  for(const b of bins.values()){const mesh=new T.InstancedMesh(geo[b.type],b.cloth?fabric:mat,b.list.length);b.list.forEach((v,i)=>{mesh.setMatrixAt(i,v.matrix);mesh.setColorAt(i,v.color)});mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();b.parent.add(mesh);stats.batches++;}
  last=null;tick(null);
 }
 return {clear,decorate,tick,get info(){return {...stats,packs:packs.length,enabled:last,scoreUpdates:packs.filter(p=>p.score).map(p=>({key:p.key,shots:p.score.last}))}}};
})();
