'use strict';
window.Venues=(()=>{
 const T=THREE,$=id=>document.getElementById(id);let group=null,venues=[],active=null,rig=null,data=null,city='',entered=new Set(),completed=new Set(),cooldown=0,stats={};
 const names={ufa:['Ufa hockey arena','Bashkort cultural gallery','Bashkort language school'],kazan:['Kazan hockey arena','Tatar heritage gallery','Tatar language school'],tahanan:['Tahanan indoor sports hall','Philippine heritage gallery','Tagalog language school']};
 const landmarks={ufa:[3,2,1],kazan:[3,2,1],tahanan:[3,2,1]};
 const colors={wall:'#d9d2bf',trim:'#28515a',floor:'#ad9677',wood:'#8f6945',neutral:'#393e43',ice:'#d7e9e9',blue:'#4a91b0',red:'#b8655e',gold:'#e2ba67',seat:'#406b77'};
 const local=(v,x,z)=>{let dx=x-v.x,dz=z-v.z;return {x:dx*Math.cos(v.yaw)-dz*Math.sin(v.yaw),z:dx*Math.sin(v.yaw)+dz*Math.cos(v.yaw)}};
 const dist=(x,z,p)=>Math.hypot(x-p[0],z-p[1]);
 const wpoint=(v,x,z,y)=>({x:v.x+Math.cos(v.yaw)*x+Math.sin(v.yaw)*z,y,z:v.z-Math.sin(v.yaw)*x+Math.cos(v.yaw)*z});
 function clear(){GrandHall.reset();VenueAssets.clear();group?.removeFromParent();group=null;venues=[];active=null;cooldown=0;stats={};}
 function blocks(x,z){return venues.some(v=>{const p=local(v,x,z);const r=v.w/2,d=v.d/2;if(Math.abs(p.x)>r+.23||Math.abs(p.z)>d+.23)return false;return !(p.z>d-(v.kind===3?2.8:1.4)&&Math.abs(p.x)<(v.kind===3?2.25:.95));});}
 function canMove(x,z){if(!active)return false;const p={x:x-active.ix,z:z-active.iz};if(Math.abs(p.x)>active.iw/2-.36||Math.abs(p.z)>active.id/2-.36)return false;if(active.kind===3&&active.level===1)return GrandHall.upperWalkable(active,p.x,p.z);if((active.kind===1||active.kind===3)&&window.PhysicalCulture?.galleryBlocks(x,z))return false;return !active.colliders.some(b=>(!b.detail||$("venueDetail").checked)&&Math.abs(p.x-b.x)<b.w/2+.26&&Math.abs(p.z-b.z)<b.d/2+.26);}
 function persist(){try{localStorage.setItem('v32-venues',JSON.stringify({entered:[...entered],completed:[...completed]}));}catch(e){}}
 function status(t){$('venueStatus').textContent=t;$('venueCount').textContent=venues.filter(v=>entered.has(v.key)).length+' / '+venues.length+' buildings explored · '+venues.reduce((n,v)=>n+v.stations.filter(s=>completed.has(v.key+'-'+s.id)).length,0)+' learning stations completed';$('venueExit').disabled=!active;$('venueEnter').disabled=!!active;const grand=venues.find(v=>v.kind===3);$('grandHallVisit').disabled=!grand;$('quickGrandHall').disabled=!grand;$('grandHallUpper').disabled=active?.kind!==3||active.level===1;$('grandHallGround').disabled=active?.kind!==3||active.level!==1;$('grandHallExhibits').disabled=active?.kind!==3;if(grand)GrandHall.note(grand.title+' · '+(active===grand?(active.level?'Upper balcony':'Ground floor'):'Visit the checked entrance')+' · '+Math.round(grand.w)+' × '+Math.round(grand.d)+' m exterior');else GrandHall.note(GrandHall.enabledCities.includes(city)?'No clear lot available in this region.':'Grand hall coming in a later phase.');}
 function visible(v,yes){v.insideGroup.visible=yes;for(const c of v.insideCards){c.e.object3D.visible=yes;if(yes)c.e.classList.add('interactable');else c.e.classList.remove('interactable');}}
 function enter(v,force=false){if(!v||active||!rig)return false;const p=rig.object3D.position;const l=local(v,p.x,p.z);if(!force&&Math.hypot(l.x,l.z-v.d/2)>6.5){status('Approach the '+v.title+' entrance first.');return false;}
  active=v;if(v.kind===3)v.level=0;entered.add(v.key);persist();visible(v,true);rig.setAttribute('position',{x:v.ix,y:p.y,z:v.iz+v.id/2-(v.kind===3?3.2:1.8)});rig.setAttribute('rotation',{x:0,y:0,z:0});cooldown=performance.now()+1200;SensoryTrail.pulse('door');status('Inside '+v.title+'. Walk freely and select the learning cards.');return true;}
 function leave(restore=true){if(!active)return false;window.PeaceCommons?.close();const v=active,p=rig.object3D.position,baseY=p.y-(v.kind===3&&v.level===1?4.3:0);visible(v,false);active=null;if(v.kind===3){v.level=0;if(!restore)rig.setAttribute('position',{x:p.x,y:baseY,z:p.z});}cooldown=performance.now()+1600;if(restore){const o=wpoint(v,0,v.d/2+(v.kind===3?2.2:1.1),baseY);rig.setAttribute('position',o);rig.setAttribute('rotation',{x:0,y:v.yaw*180/Math.PI+180,z:0});}SensoryTrail.pulse('door');status('Back on the street near '+v.title+'.');return true;}
 function station(v,s){if(active!==v||v.kind===3&&v.level===1)return false;const p=rig.object3D.position;if(Math.hypot(p.x-v.ix-s.x,p.z-v.iz-s.z)>5.5){status('Walk closer to '+s.title+'.');return false;}
  const key=v.key+'-'+s.id;completed.add(key);persist();const words=v.words.slice(0,2).map(x=>x.word+' = '+x.gloss);s.panel.draw(s.title,words);SpeechShelf.autoWords(v.words.slice(0,2));if(s.id==='shot'&&v.puck){v.shotAt=performance.now();v.shots++;status('Practice shot '+v.shots+'! '+words.join(' | '));}else status(s.title+': '+words.join(' | '));SensoryTrail.pulse('action');SceneSound.cue(s.id==='shot'?'shot':v.kind===0?'ticket':v.kind===1?'gallery':'school');return true;
 }
 function visitGrand(){if(window.DistrictAtlas?.active)DistrictAtlas.exit(true);if(window.TourBus?.riding)TourBus.exit(true);
  const v=venues.find(v=>v.kind===3);if(!v||!rig)return false;if(active)leave(false);if(CityBlock.inside)CityBlock.leave();
  const baseY=document.querySelector('a-scene').is('vr-mode')?StreetWalk.floorOffset:0;
  for(const [x,z] of [[0,v.d/2+2.2],[-1.2,v.d/2+2.2],[1.2,v.d/2+2.2],[0,v.d/2+3.5]]){const q=wpoint(v,x,z,baseY);if(!StreetWalk.canMove(q.x,q.z))continue;StreetWalk.setTarget(v.locus,false);rig.setAttribute('position',q);rig.setAttribute('rotation',{x:0,y:v.yaw*180/Math.PI,z:0});$('venueSelect').value=v.key;status('Grand hall entrance. Select the door or walk forward to enter.');return true}return false
 }
 function visitKind(kind=0){const v=venues.find(v=>v.kind===kind);if(!v||!rig)return false;if(TourBus.riding)TourBus.exit(true);if(DistrictAtlas.active)DistrictAtlas.exit(true);if(active)leave(false);if(CityBlock.inside)CityBlock.leave();if(InteriorWorld.info.inside)$('exitRoom').click();StreetWalk.setTarget(v.locus,false);const baseY=document.querySelector('a-scene').is('vr-mode')?StreetWalk.floorOffset:0;for(const z of [v.d/2+1.6,v.d/2+2.5,v.d/2+3.5]){const q=wpoint(v,0,z,baseY);if(StreetWalk.canMove(q.x,q.z)){rig.setAttribute('position',q);rig.setAttribute('rotation',{x:0,y:v.yaw*180/Math.PI,z:0});$('venueSelect').value=v.key;status(v.title+' entrance. Walk forward or select the door.');return true}}return false}
 function moveHall(level,focus=false){const v=active;if(v?.kind!==3)return false;const before=v.level;v.level=level;
  let x=level===1?-v.iw/2+2.65:0,z=level===1?v.id/2-3:focus?5.4:v.id/2-3.2;
  if(!canMove(v.ix+x,v.iz+z)){v.level=before;return false}
  const y=(document.querySelector('a-scene').is('vr-mode')?StreetWalk.floorOffset:0)+(level===1?4.3:0);rig.setAttribute('position',{x:v.ix+x,y,z:v.iz+z});rig.setAttribute('rotation',{x:0,y:0,z:0});cooldown=performance.now()+1300;status(level===1?'Upper balcony. Walk within the railing or return to ground floor.':focus?'Ground exhibit aisle, facing the central stained glass.':'Ground floor.');return true
 }
 function build({world,data:d,built,canMove:streetMove,city:k,card,rig:player}){
  clear();data=d;city=k;rig=player;group=new T.Group();group.name='Enterable civic venues';world.object3D.add(group);stats={instances:0,batches:0};
  try{const o=JSON.parse(localStorage.getItem('v32-venues')||'{}');entered=new Set(o.entered||[]);completed=new Set(o.completed||[]);}catch(e){entered=new Set();completed=new Set();}
  const geo={box:new T.BoxGeometry(),cyl:new T.CylinderGeometry(.5,.5,1,12),sphere:new T.SphereGeometry(.5,9,6)};built.push(...Object.values(geo));const mat=new T.MeshBasicMaterial({color:'#ffffff',toneMapped:false});built.push(mat);
  const ice=MapSynthMaterials.enabled&&city!=='tahanan'?MapSynthMaterials.make('rink_ice',{strength:.17,repeat:[12,8]}):null;if(ice)built.push(ice);const bins=new Map();
  function part(parent,type,c,x,y,z,w,h,d,yaw=0){const icy=!!ice&&c===colors.ice&&w>10&&h<.2,key=parent.uuid+type+icy;let b=bins.get(key);if(!b){b={parent,type,icy,items:[]};bins.set(key,b)}const o=new T.Object3D();o.position.set(x,y,z);o.scale.set(w,h,d);o.rotation.y=yaw;o.updateMatrix();b.items.push({m:o.matrix.clone(),c:new T.Color(c)});stats.instances++;}
  function box(parent,c,x,y,z,w,h,d,yaw=0){part(parent,'box',c,x,y,z,w,h,d,yaw);}
  function cyl(parent,c,x,y,z,w,h,d){part(parent,'cyl',c,x,y,z,w,h,d);}
  function interior(v){
   const a=v.insideGroup=new T.Group();a.position.set(v.ix,0,v.iz);group.add(a);a.visible=false;
   const w=v.iw,d=v.id,h=v.kind===0?14:5, B=(...r)=>box(a,...r), C=(...r)=>cyl(a,...r);
   const solid=(x,z,w,d)=>v.colliders.push({x,z,w,d});
   if(MapSynthMaterials.enabled){const fg=new T.PlaneGeometry(w,d);fg.rotateX(-Math.PI/2);const fm=MapSynthMaterials.make(v.kind===0?'aged_concrete':'wood_plank',{repeat:[w/3.2,d/3.2],strength:v.kind===0?.25:.32,double:true,color:'#f5ead9'}),floor=new T.Mesh(fg,fm);floor.position.y=.002;floor.name='Baked textured venue floor';a.add(floor);built.push(fg,fm)}else B(colors.floor,0,-.1,0,w,.2,d);B(colors.wall,0,h/2,-d/2,w,h,.24);B(colors.wall,-w/2,h/2,0,.24,h,d);B(colors.wall,w/2,h/2,0,.24,h,d);B(colors.wall,0,h/2,d/2,w,h,.24);B('#65737a',0,h+.12,0,w+.4,.24,d+.4);
   for(const x of [-w*.32,0,w*.32]){B('#f5e4bc',x,h-.18,0,1.8,.15,d*.72);for(const z of [-d*.28,d*.28])B(colors.trim,x,h-.45,z,.12,.28,w*.08);}
   B(colors.trim,0,.25,-d/2+.17,w-.2,.50,.12);B(colors.trim,0,.25,d/2-.17,w-.2,.50,.12);
   if(v.kind===0){
    const iw=city==='tahanan'?40:58,il=city==='tahanan'?20:29;
    // Raised court/ice slab, physically separate markings; low solid boards.
    B(city==='tahanan'?'#c1a078':colors.ice,0,.04,0,iw,.08,il);
    B(colors.red,0,.091,0,.12,.022,il-.25);for(const x of [-iw*.31,iw*.31])B(colors.blue,x,.091,0,.12,.022,il-.25);
    // Center dot and four faceoff dots use raised cylinders, not coplanar decals.
    C(colors.blue,0,.092,0,.29,.026,.29);for(const x of [-iw*.29,iw*.29])for(const z of [-il*.27,il*.27])C(colors.red,x,.092,z,.21,.026,.21);
    for(const x of [-iw/2,iw/2]){B('#f1e8d4',x,.55,0,.17,.95,il);B(colors.blue,x,1.09,0,.23,.14,il);solid(x,0,.22,il);}
    for(const z of [-il/2,il/2]){for(const x of [-iw*.29,iw*.29]){B('#f1e8d4',x,.55,z,iw*.42,.95,.17);B(colors.blue,x,1.09,z,iw*.42,.14,.23);solid(x,z,iw*.42,.22);} }
    // Benches and stepped spectator seating are visible from an accessible concourse.
    for(const side of [-1,1])for(let row=0;row<5;row++){const x=side*(iw/2+1.3+row*.79);B('#827d76',x,.22+row*.32,0,.73,.44+row*.64,il+1);for(let j=0;j<30;j++){const z=-il/2+.46+j*(il/30);B(row%2?colors.seat:'#527f85',x,.49+row*.64,z,.63,.12,.57);B(colors.seat,x+side*.28,.76+row*.64,z,.12,.43,.57);}solid(x,0,.75,il+1);}
    // Goal frames, net lattice, center scoreboard and puck.
    for(const side of [-1,1]){const x=side*(iw/2-.7);for(const z of [-.8,.8])B(colors.red,x,.52,z,.09,.9,.09);B(colors.red,x,1.02,0,.09,.09,1.7);for(let j=0;j<7;j++)B('#bfc7c1',x+side*.20,.52,-.75+j*.25,.02,.9,.025);for(let j=0;j<4;j++)B('#bfc7c1',x+side*.2,.2+j*.22,0,.02,.025,1.54);}
    B(colors.neutral,0,9.75,0,8.1,2.65,.65);B(colors.gold,0,9.75,.37,7.0,1.4,.055);for(const z of [-15,-7.5,0,7.5,15]){B('#63727e',0,13.1,z,w-.65,.44,.32);for(const x of [-w*.35,-w*.12,w*.12,w*.35])B('#fff2cd',x,12.8,z,5,.14,.60);}for(const x of [-w/2+.8,w/2-.8]){for(const z of [-16,0,16]){B('#a8b7b6',x,1.45,z,.18,2.2,3.2);B(colors.blue,x+(x<0?.15:-.15),1.4,z,.18,1.9,2.8);}}
    const puck=new T.Mesh(new T.CylinderGeometry(.16,.16,.09,12),new T.MeshBasicMaterial({color:'#292c2e'}));built.push(puck.geometry,puck.material);a.add(puck);puck.position.set(0,.13,0);v.puck=puck;v.shots=0;v.shotAt=0;
   }else if(v.kind===1){
    for(let i=0;i<5;i++){const x=(i-2)*2.6;B(colors.wood,x,.64,-3.3,1.16,1.28,1.0);B(colors.trim,x,1.33,-3.3,1.27,.08,1.11);solid(x,-3.3,1.2,1.0);}
    for(const x of [-w/2+.48,w/2-.48]){for(let i=0;i<3;i++){const z=i*2.5-2.8;B(colors.wood,x,1.65,z,.25,1.5,1.6);B(i%2?'#8fafa2':'#b9c2bf',x+(x<0?.15:-.15),1.65,z,.09,1.19,1.31);}}
    B(colors.wood,0,.63,.65,2.7,.13,1.4);for(const x of [-1.15,1.15])B(colors.neutral,x,.35,.65,.12,.58,1.2);solid(0,.65,2.7,1.4);
   }else{
    B('#244b42',0,2.0,-d/2+.23,5,1.53,.12);B(colors.wood,0,.86,-d/2+.3,5.2,.12,.32);B('#f7f1de',-1.5,.94,-d/2+.36,.13,.035,.037);
    for(let row=0;row<3;row++)for(const x of [-3,-.95,.95,3]){const z=-2.4+row*1.65;B(colors.wood,x,.76,z,.98,.12,.63);for(const a of [-.39,.39])B(colors.neutral,x+a,.36,z,.075,.70,.51);B('#e5d7bf',x,.85,z,.36,.06,.25);B(colors.trim,x,.46,z+.60,.52,.10,.43);for(const a of [-.18,.18])B(colors.neutral,x+a,.22,z+.60,.075,.42,.35);solid(x,z+.3,1.0,1.05);}
    B(colors.wood,0,.9,-4.2,2.2,.18,.73);solid(0,-4.2,2.2,.75);
   }
  }
  function exterior(v){
   const a=new T.Group();a.position.set(v.x,0,v.z);a.rotation.y=v.yaw;group.add(a);v.exterior=a;const B=(...r)=>box(a,...r),w=v.w,d=v.d,h=v.kind===0?4.8:4;
   B(colors.wall,0,h/2,-d/2,w,h,.28);B(colors.wall,-w/2,h/2,0,.28,h,d);B(colors.wall,w/2,h/2,0,.28,h,d);
   for(const x of [-w*.35,w*.35]){B(colors.wall,x,h/2,d/2,w*.27,h,.28);B(colors.blue,x,2.09,d/2+.18,w*.20,1.5,.075);}
   B(colors.trim,0,h-.51,d/2,w,.83,.30);B(colors.trim,0,h+.05,0,w+.55,.34,d+.50);B(colors.gold,0,h+.29,0,w+.23,.15,d+.15);
   B(colors.floor,0,.08,d/2+.31,2.5,.16,.85);for(const x of [-1.15,1.15])B(colors.trim,x,1.25,d/2+.22,.17,2.5,.22);
   SignLanguage.facade(a,v,built,city);const rows=SignLanguage.venue(city,['Arena','Gallery','School'][v.kind]);const c=card(wpoint(v,1.72,d/2+.43,1.76),rows[0],[...rows.slice(1),'Select to enter'],()=>enter(v),'venue-entry-'+v.kind);c.e.setAttribute('scale','0.64 0.64 0.64');v.entryCard=c;
  }
  const pathDist=(x,z)=>Math.min(...data.route.slice(1).map((b,i)=>{const a=data.route[i],dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz,t=l?Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/l)):0;return Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t)}));
  for(let i=0;i<3;i++){
   const locus=landmarks[city][i],lm=data.landmarks[locus];let sel=null;
   outer:for(const r of [13,17,21,26,31,37])for(let a=0;a<20;a++){const th=(a+i*4)*Math.PI/10,x=lm.point[0]+Math.cos(th)*r,z=lm.point[1]+Math.sin(th)*r;if(pathDist(x,z)<6||!streetMove(x,z)||!Array.from({length:12},(_,j)=>streetMove(x+4.2*Math.cos(j*Math.PI/6),z+4.2*Math.sin(j*Math.PI/6))).every(Boolean)||!venues.every(p=>Math.hypot(x-p.x,z-p.z)>10)||!Neighborhood.info.plots.every(p=>Math.hypot(x-p.x,z-p.z)>5.4)||!Residents.info.people.every(p=>Math.hypot(x-p.x,z-p.z)>4.7)||!InteriorWorld.info.rooms.every(p=>Math.hypot(x-p.x,z-p.z)>8)||!LivingScenes.info.experiences.every(p=>Math.hypot(x-p.pos.x,z-p.pos.z)>7)||data.landmarks.some(p=>dist(x,z,p.spawn)<7||dist(x,z,p.point)<6))continue;sel={x,z};break outer;}
   if(!sel)continue;
   const v={...sel,key:city+'-'+i,title:names[city][i],kind:i,locus,yaw:Math.atan2(lm.point[0]-sel.x,lm.point[1]-sel.z),w:6,d:4.4,ix:2400+i*100,iz:2400,iw:i===0?(city==='tahanan'?64:84):14,id:i===0?(city==='tahanan'?42:52):12,colliders:[],insideCards:[],stations:[],words:lm.words};
   venues.push(v);exterior(v);interior(v);VenueAssets.decorate(v,built,city);
   const list=i===0?[['ticket','Ticket desk',-3,v.id/2-4],['shot',city==='tahanan'?'Court practice':'Hockey practice',0,city==='tahanan'?7:9],['stand','Spectator concourse',0,-v.id/2+5]]:i===1?[['welcome','Gallery welcome',-3,3.5],['display','Artifact study',0,-1.7],['history','Cultural memory',4,3.5]]:[['teacher','Teacher lesson',0,-2.9],['class','Classroom practice',0,.4],['recall','Recall challenge',0,3.8]];
   if(i===0){for(const [id,title,x,z] of [['host','Arena attendant',3,v.id/2-4],['gear','Equipment attendant',-v.iw/2+5,-v.id/2+4]]){const panel=card({x:v.ix+x,y:2,z:v.iz+z},title,['Select to talk'],()=>LivingDialogue.resident(city,'guide','culture'),'venue-staff-'+id);panel.e.setAttribute('scale','.7 .7 .7');v.insideCards.push(panel);}}else{const role=i===2?'teacher':'guide',intent=i===2?'repeat_word':'culture',x=i===2?4.9:5.1,z=i===2?-3.9:2.3;const panel=card({x:v.ix+x,y:2.1,z:v.iz+z},i===2?'Teacher':'Heritage host',['Select to start conversation'],()=>LivingDialogue.resident(city,role,intent),'venue-staff-'+i);panel.e.setAttribute('scale','.55 .55 .55');v.insideCards.push(panel);}for(const [id,title,x,z] of list){const s={id,title,x,z};s.panel=card({x:v.ix+x,y:1.85,z:v.iz+z},title,['Select to reveal words'],()=>station(v,s),'venue-'+i+'-'+id);s.panel.e.setAttribute('scale','0.74 0.74 0.74');v.stations.push(s);v.insideCards.push(s.panel);}
   const exit=card({x:v.ix,y:2.15,z:v.iz+v.id/2-0.55},SignLanguage.interior(city,'EXIT')[0],[...SignLanguage.interior(city,'EXIT').slice(1),'Select or walk to door'],()=>leave(),'venue-exit-'+i);exit.e.setAttribute('scale','0.8 0.8 0.8');v.insideCards.push(exit);visible(v,false);
  }
  const site=GrandHall.findSite(city,data,streetMove,venues);if(site){const v={...site,key:city+'-3',kind:3,ix:2700,iz:2400,level:0,colliders:[],upperColliders:[],insideCards:[],stations:[],words:data.landmarks[site.locus].words};venues.push(v);const outside=new T.Group();outside.position.set(v.x,0,v.z);outside.rotation.y=v.yaw;group.add(outside);v.exterior=outside;GrandHall.exterior(v,outside,built,city);
   const inside=new T.Group();inside.position.set(v.ix,0,v.iz);inside.visible=false;group.add(inside);v.insideGroup=inside;GrandHall.interior(v,inside,built,city);
   const entry=card(wpoint(v,2.4,v.d/2+.65,2.2),v.title,['Grand cultural hall','Select to enter'],()=>enter(v),'venue-entry-3');entry.e.setAttribute('scale','0.82 0.82 0.82');v.entryCard=entry;
   for(const [id,title,x,z] of [['glass','Stained glass and iconography',0,-9.8],['ornament','Ornamental study',-6.4,-13],['language','Cultural language study',6.4,-13]]){const st={id,title,x,z};st.panel=card({x:v.ix+x,y:1.85,z:v.iz+z},title,['Select to reveal words'],()=>station(v,st),'venue-3-'+id);st.panel.e.setAttribute('scale','0.65 0.65 0.65');v.stations.push(st);v.insideCards.push(st.panel)}
   const up=card({x:v.ix-3.6,y:1.85,z:v.iz+v.id/2-4.0},'Upper balcony',['Comfortable teleport','Select to ascend'],()=>moveHall(1),'venue-3-up');up.e.setAttribute('scale','0.68 0.68 0.68');v.insideCards.push(up);
   const down=card({x:v.ix-v.iw/2+2.45,y:6.05,z:v.iz+v.id/2-4.1},'Return to ground floor',['Select to descend'],()=>moveHall(0),'venue-3-down');down.e.setAttribute('scale','0.68 0.68 0.68');v.insideCards.push(down);
   const focus=card({x:v.ix+3.6,y:1.85,z:v.iz+v.id/2-4},'Exhibits and glass',['Select to visit the central aisle'],()=>moveHall(0,true),'venue-3-focus');focus.e.setAttribute('scale','0.68 0.68 0.68');v.insideCards.push(focus);
   const exit=card({x:v.ix,y:2.2,z:v.iz+v.id/2-.7},'EXIT',['Return to the street'],()=>leave(),'venue-exit-3');exit.e.setAttribute('scale','0.8 0.8 0.8');v.insideCards.push(exit);window.PeaceCommons?.attach(v,card,city);visible(v,false)
  }
  for(const {parent,type,icy,items} of bins.values()){const mesh=new T.InstancedMesh(geo[type],icy?ice:mat,items.length);items.forEach((v,i)=>{mesh.setMatrixAt(i,v.m);mesh.setColorAt(i,v.c)});mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;mesh.computeBoundingSphere();parent.add(mesh);stats.batches++;}
  const s=$('venueSelect');s.replaceChildren();for(const v of venues){const o=document.createElement('option');o.value=v.key;o.textContent=v.title+' · locus '+(v.locus+1);s.appendChild(o);}
  $('venueFind').onclick=()=>{const v=venues.find(x=>x.key===s.value);if(v){if(v.kind===3)visitGrand();else{StreetWalk.setTarget(v.locus,true);status('Find the entrance to '+v.title+'.');}}};
  $('venueEnter').onclick=()=>{const selected=venues.find(v=>v.key===$('venueSelect').value);if(selected?.kind===3&&enter(selected))return;const p=rig.object3D.position;const nearest=[...venues].sort((a,b)=>Math.hypot(p.x-a.x,p.z-a.z)-Math.hypot(p.x-b.x,p.z-b.z))[0];enter(nearest);};
  $('grandHallVisit').onclick=visitGrand;$('grandHallUpper').onclick=()=>moveHall(1);$('grandHallGround').onclick=()=>moveHall(0);$('grandHallExhibits').onclick=()=>moveHall(0,true);$('venueExit').onclick=()=>leave();status('Walk through a venue doorway or use its entrance card.');
 }
 function tick(p,head,t,motion){VenueAssets.tick(active);
  if(active){const v=active,x=p.x-v.ix,z=p.z-v.iz;if(v.level!==1&&performance.now()>cooldown&&Math.abs(x)<1.2&&z>v.id/2-1.06){leave();return;}if(v.puck&&v.shotAt&&motion){const f=Math.min(1,(performance.now()-v.shotAt)/900);v.puck.position.x=f*(city==='tahanan'?18.7:27.6);}}
  else if(performance.now()>cooldown){for(const v of venues){const q=local(v,p.x,p.z);if(Math.abs(q.x)<(v.kind===3?2.0:.82)&&q.z<v.d/2+.18&&q.z>v.d/2-(v.kind===3?2.4:1.22)){enter(v);break;}}}
 }
 return {build,clear,blocks,canMove,tick,leave,visitGrand,visitArena:()=>visitKind(0),visitKind,moveHall,get hallLevel(){return active?.kind===3?active.level:0},get hallHeight(){return active?.kind===3&&active.level===1?4.3:0},enterKey:key=>enter(venues.find(v=>v.key===key)),activateStation:id=>active?station(active,active.stations.find(s=>s.id===id)):false,get inside(){return active?.key||null},get info(){return {...stats,venues:venues.map(v=>({key:v.key,title:v.title,kind:v.kind,level:v.level||0,locus:v.locus,x:v.x,z:v.z,yaw:v.yaw,w:v.w,d:v.d,ix:v.ix,iz:v.iz,iw:v.iw,id:v.id,contacts:v.colliders.map(b=>({x:b.x,z:b.z,w:b.w,d:b.d})),stations:v.stations.map(s=>({id:s.id,x:s.x,z:s.z})),shots:v.shots||0})),active:active?.key||null,entered:[...entered],completed:[...completed]}}};
})();
