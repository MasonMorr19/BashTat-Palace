'use strict';
window.LivingScenes=(()=>{
 const $=id=>document.getElementById(id);
 const plans={
 ufa:[['welcome','Welcome plaza','Collect a welcome stamp','Aygul is nearby'],['cafe','Tea café','Choose tea and honey','A small original café'],['museum','Museum gallery','View the heritage exhibit','Architecture-inspired display'],['hockey','Hockey practice','Take a practice shot','Watch the puck glide'],['garden','Garden corner','Light a lantern','Original flowers and trees'],['music','Listening lounge','Mark a listening visit','Use the existing music panel'],['home','Evening apartment','Collect a homecoming stamp','A place to pause']],
 kazan:[['welcome','Kazan arrival','Collect a welcome stamp','Tatar learning route'],['cafe','Tea courtyard','Choose tea','Practice a greeting'],['museum','Heritage gallery','View the exhibit','Original architectural study'],['garden','Courtyard garden','Light a lantern','Rest by the flowers'],['market','Market stall','Pick a souvenir','A small original shop'],['music','Listening pavilion','Mark a listening visit','Use the existing music panel'],['home','Kazan lookout','Collect a homecoming stamp','Watch the city']],
 tahanan:[['bahay','Bulacan hearth','Welcome home','Original bahay-inspired courtyard'],['water','Pasig riverside','Visit the water garden','Imagined riverside vignette'],['market','Laguna market','Pick a souvenir','Original market stall'],['museum','Maynila square','View the exhibit','Stylized heritage building'],['cafe','Pampanga kitchen','Choose a meal','Original community kitchen'],['garden','Cebu garden','Light a lantern','Tropical plantings'],['home','Baguio retreat','Collect a homecoming stamp','An imagined hill-town retreat']]
 };
 let list=[],collected=new Set(),nearest=null,worldCity='',shots=0,dirty=true,lastHead=null,rigEntity=null;
 try{const p=JSON.parse(localStorage.getItem('living-world-v28-experiences')||'{}');collected=new Set((p.tokens||[]).filter(x=>typeof x==='string'));shots=Number.isInteger(p.shots)?p.shots:0;}catch(e){}
 function save(){try{localStorage.setItem('living-world-v28-experiences',JSON.stringify({tokens:[...collected],shots}));}catch(e){}}
 function build({entity,card,canMove,built,world,data,city,rig}){
 worldCity=city;rigEntity=rig;const colors={wood:'#936d45',cream:'#e9d9ad',teal:'#247f78',gold:'#f1c275',olive:'#688651',pink:'#c47888',blue:'#649db9',ice:'#dcf1ee',red:'#a94f4c',dark:'#304a5b',palm:'#447c52'};
 const mats=new Map(),geos={box:new THREE.BoxGeometry(),sphere:new THREE.SphereGeometry(1,12,8),cylinder:new THREE.CylinderGeometry(.5,.5,1,12),cone:new THREE.ConeGeometry(.5,1,12)};
 built.push(...Object.values(geos));
 function mesh(parent,type,c,x,y,z,w,h,d){if(!mats.has(c)){const m=new THREE.MeshStandardMaterial({color:c,roughness:.88});mats.set(c,m);built.push(m);}const m=new THREE.Mesh(geos[type],mats.get(c));m.position.set(x,y,z);m.scale.set(w,h,d);parent.add(m);return m;}
 const box=(o,c,x,y,z,w,h,d)=>mesh(o,'box',c,x,y,z,w,h,d), orb=(o,c,x,y,z,w,h,d)=>mesh(o,'sphere',c,x,y,z,w,h,d), cyl=(o,c,x,y,z,w,h,d)=>mesh(o,'cylinder',c,x,y,z,w,h,d), cone=(o,c,x,y,z,w,h,d)=>mesh(o,'cone',c,x,y,z,w,h,d);
 function palm(g,x,z){cyl(g,colors.wood,x,1.4,z,.18,2.8,.18);for(let i=0;i<6;i++){const a=i*Math.PI/3,m=orb(g,colors.palm,x+Math.sin(a)*.7,2.8,z+Math.cos(a)*.7,.22,.06,.95);m.rotation.y=a;}}
 function lantern(g,x,z){cyl(g,colors.dark,x,.9,z,.09,1.8,.09);box(g,colors.gold,x,1.82,z,.3,.35,.3);cone(g,colors.dark,x,2.08,z,.44,.22,.44);}
 function bench(g,x,z){box(g,colors.wood,x,.43,z,1.4,.1,.42);box(g,colors.wood,x,.73,z-.2,1.4,.31,.08);for(const d of [-.55,.55])box(g,colors.dark,x+d,.22,z,.08,.43,.3);}
 function create(kind,g){
 let puck=null,lanternHead=null;
 box(g,colors.cream,0,.055,0,4.2,.1,3.5);
 if(kind==='welcome'||kind==='garden'){for(let x of [-1.4,1.4]){if(worldCity==='tahanan')palm(g,x,-.75);else{cyl(g,colors.wood,x,1,-.75,.18,2,.18);orb(g,colors.olive,x,2,-.75,.5,.75,.5)}}bench(g,0,-.2);for(let x of [-1,1]){cyl(g,colors.wood,x,.24,1.15,.4,.48,.4);orb(g,colors.pink,x,.49,1.15,.25,.25,.25)}lantern(g,1.65,1.2);}
 if(kind==='cafe'||kind==='market'){for(let x of [-1.4,1.4])box(g,colors.wood,x,1.13,-.82,.10,2.26,.10);for(let i=0;i<8;i++){const m=box(g,i%2?colors.cream:colors.red,-1.55+i*.44,2.45,-.43,.45,.12,1.65);m.rotation.x=.15}box(g,colors.wood,0,.74,-.72,3.2,.66,.62);for(let x of [-.9,0,.9]){cyl(g,colors.cream,x,1.15,-.6,.17,.2,.17);box(g,colors.gold,x,1.28,-.6,.18,.025,.18)}cyl(g,colors.wood,0,.51,.7,.75,.12,.75);cyl(g,colors.dark,0,.28,.7,.1,.45,.1);}
 if(kind==='museum'){box(g,colors.red,0,1.2,-.7,3.8,2.4,.7);box(g,colors.cream,0,2.42,-.7,4,.19,.85);for(let x of [-1.25,0,1.25]){box(g,colors.teal,x,.93,-.32,.55,1.45,.06);box(g,colors.cream,x+.34,1.05,-.28,.09,1.9,.12);orb(g,colors.gold,x,1.69,-.25,.14,.14,.05)}box(g,colors.wood,0,.68,.75,1.35,.13,.67);box(g,colors.dark,0,.35,.75,1.1,.6,.55);box(g,colors.gold,0,.84,.75,.48,.18,.3);}
 if(kind==='hockey'){box(g,colors.ice,0,.12,0,3.8,.15,3.0);box(g,colors.red,0,.21,0,3.7,.025,.06);for(let x of [-1.5,1.5])box(g,colors.dark,x,.37,0,.09,.35,2.8);for(let x of [-.55,.55])box(g,colors.red,x,.52,-1.05,.07,.65,.07);box(g,colors.red,0,.84,-1.05,1.17,.07,.07);puck=cyl(g,'#171e27',0,.25,1.05,.23,.06,.23);for(let x of [-.6,.7]){cyl(g,colors.teal,x,.49,-.2,.22,.46,.22);orb(g,colors.cream,x,.78,-.2,.13,.13,.13)}}
 if(kind==='music'){bench(g,0,-.4);for(let x of [-1.4,1.4]){box(g,colors.dark,x,.8,-.45,.5,1.4,.5);orb(g,colors.teal,x,.9,-.17,.15,.17,.05);}box(g,colors.wood,0,.8,.55,.85,.13,.45);box(g,colors.dark,0,.88,.55,.8,.05,.4);}
 if(kind==='home'||kind==='bahay'){box(g,colors.cream,0,1.28,-.5,3.2,2.45,1.65);for(const side of [-1,1]){const r=box(g,kind==='bahay'?colors.wood:colors.red,side*.85,2.83,-.5,1.92,.15,1.98);r.rotation.z=-side*.35;}box(g,colors.wood,0,.98,.36,.72,1.87,.08);for(let x of [-1,1])box(g,colors.blue,x,1.59,.36,.55,.6,.09);for(let x of [-1.65,1.65])if(kind==='bahay')palm(g,x,.9);else lantern(g,x,1);}
 if(kind==='water'){box(g,colors.blue,0,.115,-.36,3.6,.06,2.1);for(let i=0;i<4;i++)box(g,colors.ice,-1.2+i*.77,.15,-.45+i*.15,.4,.015,.018);bench(g,0,1.1);for(let x of [-1.6,1.6])palm(g,x,-1);}
 return {puck,lanternHead};
 }
 data.landmarks.forEach((lm,i)=>{
 const [kind,title,action,caption]=plans[city][i],p=lm.point,dx=lm.look[0]-lm.spawn[0],dz=lm.look[1]-lm.spawn[1],l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l,nx=-uz,nz=ux;
 let spot=null;
 // Select a clear footprint outside the route and its existing panels.
 for(const side of [7.2,-7.2,9.2,-9.2,11.2,-11.2,5.7,-5.7]){
  const x=p[0]+nx*side+ux*.8,z=p[1]+nz*side+uz*.8;
  if([0,-2.2,2.2].every(a=>[0,-1.9,1.9].every(b=>canMove(x+a,z+b)))){spot={x,y:0,z};break;}
 }
 if(!spot){for(const side of [4,-4,6,-6]){const x=p[0]+nx*side,z=p[1]+nz*side;if(canMove(x,z)){spot={x,y:0,z};break;}}}
 if(!spot)return;
 const node=entity('a-entity',{id:'living-'+i,position:spot});const g=new THREE.Group();
 g.rotation.y=Math.atan2(p[0]-spot.x,p[1]-spot.z);node.setObject3D('mesh',g);
 const visual=create(kind,g),key=city+'-'+i;StaticMerge.bake(g,{keep:[visual.puck],built});
 const dxp=p[0]-spot.x,dzp=p[1]-spot.z,dd=Math.hypot(dxp,dzp)||1;
 const entry={id:key,title,action,caption,kind,pos:spot,landmark:i,visual,shotStart:null,card:null};
 entry.card=card({x:spot.x+dxp/dd*1.8,y:1.65,z:spot.z+dzp/dd*1.8},title,[caption,collected.has(key)?'Visited • select again':action,'Approach within 7 m'],()=>perform(entry),'experienceCard'+i);entry.card.e.setAttribute('scale','0.58 0.58 0.58');list.push(entry);
 });
 dirty=true;update();
 }
 function perform(e){
 if(!e||!rigEntity)return false;
 const p=rigEntity.object3D.position; if(Math.hypot(p.x-e.pos.x,p.z-e.pos.z)>7){$('experienceStatus').textContent='Walk to '+e.title+' before interacting.';return false;}
 collected.add(e.id);SensoryTrail.pulse('experience');if(e.kind==='hockey'){shots++;e.shotStart=null;e.visual.puck.position.z=1.05;e.shotStart=lastHead?.time??0;}
 save();e.card.draw(e.title,[e.kind==='hockey'?'Shot '+shots+' • puck moving':'Experience added to passport',e.action,'Explore the next memory stop']);$('experienceStatus').textContent=e.title+': '+(e.kind==='hockey'?'Practice shot!':'Visited.');dirty=true;update();return true;
 }
 function update(){if(!dirty)return;dirty=false;$('experienceCount').textContent=collected.size+' / 21 cultural experiences • '+shots+' hockey shots';$('experienceAction').disabled=!nearest;$('experienceAction').textContent=nearest?nearest.action:'Approach an experience';}
 $('experienceAction').onclick=()=>perform(nearest);
 function tick(time,p,head,motion){
 lastHead={time};let best=null,d=7;
 for(const e of list){const delta=Math.hypot(p.x-e.pos.x,p.z-e.pos.z);if(delta<d){best=e;d=delta;}if(e.shotStart!==null&&e.visual.puck&&motion){const t=Math.max(0,Math.min(1,(time-e.shotStart)/1.0));e.visual.puck.position.z=1.05-2.15*t;if(t>=1){e.shotStart=null;e.card.draw(e.title,['Practice shot complete','Score: '+shots,'Select again to play']);}}}
 if(best!==nearest){nearest=best;dirty=true;if(best)$('experienceStatus').textContent=best.title+' nearby. '+best.action+'.';}
 update();
 }
 function clear(){list=[];nearest=null;rigEntity=null;dirty=true;update();}
 return {build,clear,tick,get info(){return {city:worldCity,count:list.length,experiences:list.map(e=>({id:e.id,title:e.title,pos:e.pos,landmark:e.landmark})),collected:collected.size,shots}},perform};
})();
