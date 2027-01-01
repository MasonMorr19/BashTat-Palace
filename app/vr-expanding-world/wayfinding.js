'use strict';
window.Wayfinding=(()=>{
 const T=THREE,$=id=>document.getElementById(id);const tracked=new Map();let posts=null,menu=null,buttons=[],opened=false,page=0,sceneRef=null,rigRef=null,cardFn=null,mode='calm',lastMode='',lastHead=new T.Vector3(),lastFwd=new T.Vector3(0,0,-1),ready=false,stats={};
 const controlIds=new Set(['recallPanel','nextPanel','walkPanel','soundPanel','cityPanel','teleportNext','musicPanel','localPlaylistPanel','qualityPanel','lightPanel','scenicPanel','weatherPanel','floorDownPanel','floorUpPanel']);
 const pages=[
 {name:"World atlas",items:[["Next district","@atlasNext"],["Travel district","@atlasGo"],["Sun on / off","@sunToggle"],["Advance time","@sunStep"],["Talk to guide","@dialogueWelcome"],["Next dialogue","@dialogueNext"]]},
 {name:"Palace rooms",items:[["Bashkort rooms","@room:station_ufa_1"],["Kazan rooms","@room:st_kul_sharif"],["Ufa evening walk","@room:ufa-evening"],["Kazan courtyard","@room:kazan-courtyard"],["Bosphorus terrace","@room:istanbul-waterfront"],["Pasig garden","@room:pasig-garden"]]},
 {name:"Tour bus",items:[["Visit bus","@tourVisit"],["Board / seat","@tourBoard"],["Next / pause","@tourNext"],["Motion mode","@tourMode"],["Guide audio","@tourGuide"],["Get off safely","@tourExit"]]},
  {name:'Walk / learn',items:[['Recall words','recallPanel'],['Next stop','nextPanel'],['Teleport next','teleportNext'],['Walk speed','walkPanel'],['Raise eye','floorUpPanel'],['Lower eye','floorDownPanel']]},
  {name:'World',items:[['Travel region','cityPanel'],['Graphics','qualityPanel'],['Daylight','lightPanel'],['Weather','weatherPanel'],['Visit junction','@junction'],['Exit venue','@exit']]},
  {name:'City block',items:[['Visit living block','@block'],['Street sounds','@blocksound'],['Tea house','@blockcafe'],['Order tea','@blockorder'],['Exit tea house','@blockexit'],['Toggle signs','@signs']]},
  {name:'Media / sound',items:[['City ambience','soundPanel'],['Music play','musicPanel'],['Next track','localPlaylistPanel'],['Spatial sound','@spatial'],['Pause scenery','@motion'],['Venue details','@details']]}
 ];
 function register(e){const id=e.id;if(!id||id.startsWith('wayMenu'))return;tracked.set(e,{e,id,orig:null,post:null});}
 function setVisible(e,yes){if(!e?.object3D)return;e.object3D.visible=!!yes;e.classList.toggle('interactable',!!yes);}
 function clear(){tracked.clear();posts?.removeFromParent();posts=null;menu=null;buttons=[];opened=false;ready=false;stats={};lastMode='';}
 function modeNow(){return $('wayfindingMode')?.value||'calm';}
 function changeMode(){mode=modeNow();lastMode='';try{localStorage.setItem('v34-wayfinding-mode',mode);}catch{}}
 function invoke(action){
 if(action.startsWith("@room:")){toggle();return PalaceRooms.visitStation(action.slice(6))}
 if(action==="@atlasNext")return DistrictAtlas.cycleDistrict(1);if(action==="@atlasGo")return DistrictAtlas.open();if(action==="@sunToggle")return DayCycle.toggle();if(action==="@sunStep")return DayCycle.step();if(action==="@dialogueWelcome"){LivingDialogue.open();return LivingDialogue.say("welcome")}if(action==="@dialogueNext")return LivingDialogue.cycleTopic();
 if(action==="@tourVisit")return TourBus.visit();if(action==="@tourBoard")return TourBus.board();if(action==="@tourNext")return TourBus.next();if(action==="@tourMode")return TourBus.changeMode();if(action==="@tourGuide")return TourBus.toggleGuide();if(action==="@tourExit")return TourBus.exit(true);
  if(action==='@blocksound')return BlockDetails.toggleAudio();
  if(action==='@block')return CityBlock.visit();
  if(action==='@blockcafe')return CityBlock.nearCafe();
  if(action==='@blockorder')return CityBlock.order();
  if(action==='@blockexit')return CityBlock.leave();
  if(action==='@junction')return RoadNetwork.nextJunction();
  if(action==='@signs'){$('wayfindingMode').value=modeNow()==='calm'?'full':'calm';changeMode();return true;}
  if(action==='@exit'){if(Venues.inside)Venues.leave();else $('exitRoom').click();return true;}
  if(action==='@spatial'){$('spatialSound').click();return true;}
  if(action==='@motion'){$('motion').click();return true;}
  if(action==='@details'){$('venueDetail').checked=!$('venueDetail').checked;return true;}
  const e=$(action);if(!e||!e.isConnected)return false;
  // Prevent accidental exterior teleport/travel while inside a civic venue.
  if(Venues.inside&&['nextPanel','teleportNext','cityPanel'].includes(action))Venues.leave();
  e.emit('click',{input:'wayfinding-menu'},false);return true;
 }
 function drawMenu(){
  if(!menu)return;menu.draw('Menu',[opened?'Select to close':'Select to open']);
  const current=pages[page];for(let i=0;i<6;i++)buttons[i]?.draw(current.items[i][0],[i===3&&page===0?'Cycle pace':'Select']);
  buttons[6]?.draw('Next page',[current.name]);buttons[7]?.draw('Close menu',['Return to walk']);
  $('wayfindingMenu').textContent=opened?'Close VR menu (M)':'Open VR menu (M)';
 }
 function toggle(){opened=!opened;drawMenu();return opened;}
 function mount({world,data,built,card,rig,scene,canMove}){
  sceneRef=scene;rigRef=rig;cardFn=card;try{const stored=localStorage.getItem('v34-wayfinding-mode');if(stored==='full'||stored==='calm')$('wayfindingMode').value=stored;}catch{}mode=modeNow();
  $('wayfindingMode').onchange=changeMode;$('wayfindingMenu').onclick=toggle;
  posts=new T.Group();posts.name='Physical wayfinding posts';world.object3D.add(posts);
  const geom=new T.BoxGeometry(.11,1.15,.12),capGeo=new T.BoxGeometry(.18,.12,.18),mat=new T.MeshBasicMaterial({color:'#725b43'}),capMat=new T.MeshBasicMaterial({color:'#c9ab6d'});built.push(geom,capGeo,mat,capMat);
  for(let i=0;i<data.landmarks.length;i++){
   const lm=data.landmarks[i],e=$('stopCard'+i),r=tracked.get(e);if(!r)continue;
   const dx=lm.point[0]-lm.spawn[0],dz=lm.point[1]-lm.spawn[1],l=Math.hypot(dx,dz)||1,ux=dx/l,uz=dz/l;
   let point=null;outer:for(const d of [2.4,3.1,3.8])for(const s of [1,-1]){const x=lm.point[0]-uz*s*d,z=lm.point[1]+ux*s*d;if(canMove(x,z)){point=new T.Vector3(x,1.37,z);break outer;}}if(!point)point=new T.Vector3(lm.point[0]-uz*2.4,1.37,lm.point[1]+ux*2.4);
   r.stopPoint=point;r.stopLook=new T.Vector3(lm.point[0],1.37,lm.point[1]);
   const pole=new T.Mesh(geom,mat);pole.position.set(point.x,.575,point.z);posts.add(pole);const cap=new T.Mesh(capGeo,capMat);cap.position.set(point.x,1.18,point.z);posts.add(cap);
  }
  StaticMerge.bake(posts,{built});
  menu=card({x:0,y:1.2,z:0},'Menu',['Select to open'],toggle,'wayMenuToggle');menu.e.setAttribute('scale','0.135 0.135 0.135');
  for(let i=0;i<8;i++){const idx=i,action=()=>{if(idx===6){page=(page+1)%pages.length;drawMenu();}else if(idx===7){toggle();}else{invoke(pages[page].items[idx][1]);if(!opened)return;drawMenu();}};const c=card({x:0,y:1,z:0},'Control',['Select'],action,'wayMenuButton'+i);c.e.setAttribute('scale','0.115 0.115 0.115');buttons.push(c);setVisible(c.e,false);}
  ready=true;drawMenu();lastMode='';
 }
 function leftGrip(head){
  try{const sess=sceneRef.renderer?.xr?.getSession(),frame=sceneRef.frame,ref=sceneRef.renderer?.xr?.getReferenceSpace();if(!sess||!frame||!ref)return null;
   const source=[...sess.inputSources].find(s=>s.handedness==='left'&&s.targetRayMode==='tracked-pointer');const joint=source?.hand?.get('wrist');const pose=joint&&frame.getJointPose?frame.getJointPose(joint,ref):source?.gripSpace?frame.getPose(source.gripSpace,ref):null;if(!pose)return null;
   const q=pose.transform.position;rigRef.object3D.updateWorldMatrix(true,false);const v=new T.Vector3(q.x,q.y,q.z).applyMatrix4(rigRef.object3D.matrixWorld);v.y+=.10;return v.distanceTo(head)>.26&&v.distanceTo(head)<1.6?v:null;
  }catch(e){return null;}
 }
 function placeMenu(head,fwd){
  let flat=new T.Vector3(fwd.x,0,fwd.z);if(flat.lengthSq()<.01)flat.copy(lastFwd);else flat.normalize();lastFwd.copy(flat);
  const right=new T.Vector3(-flat.z,0,flat.x);
  const p=leftGrip(head)||head.clone().addScaledVector(flat,.72).addScaledVector(right,-.39).add(new T.Vector3(0,-.37,0));
  menu.e.object3D.position.copy(p);menu.e.object3D.lookAt(head);setVisible(menu.e,true);
  const center=head.clone().addScaledVector(flat,1.09).add(new T.Vector3(0,-.18,0));
  for(let i=0;i<buttons.length;i++){const b=buttons[i],col=i%2,row=Math.floor(i/2);const v=center.clone().addScaledVector(right,(col-.5)*.29).add(new T.Vector3(0,(1.5-row)*.155,0));b.e.object3D.position.copy(v);b.e.object3D.lookAt(head);setVisible(b.e,opened);}
 }
 function tick(head,fwd){
  if(!ready||!menu?.e?.isConnected)return;
  mode=modeNow();const calm=mode==='calm',changed=mode!==lastMode,scenic=SensoryTrail.info.scenic,indoor=Venues.inside;
  if(posts)posts.visible=calm&&!indoor;
  let floating=0,hidden=0,signs=0;
  for(const [key,r] of tracked){const e=r.e,id=r.id;if(!e.isConnected){tracked.delete(key);continue;}if(!e.object3D)continue;
   if(!r.orig)r.orig={position:e.object3D.position.clone(),scale:e.object3D.scale.clone()};
   const isStop=id.startsWith('stopCard');
   if(isStop&&r.stopPoint){if(calm){e.object3D.position.copy(r.stopPoint);e.object3D.scale.setScalar(.47);e.object3D.lookAt(r.stopLook);signs++;}else if(changed){e.object3D.position.copy(r.orig.position);e.object3D.scale.copy(r.orig.scale);}}
   const p=e.object3D.position,d=Math.hypot(head.x-p.x,head.z-p.z);let show=true;
   if(controlIds.has(id))show=!calm&&!scenic&&!indoor;
   else if(isStop)show=!indoor&&(calm?d<15:!scenic);
   else if(id.startsWith('venue-entry'))show=!indoor&&(calm?d<11:true);
   else if(id.startsWith('venue-')){const n=id.startsWith('venue-exit-')?Number(id.split('-')[2]):Number(id.split('-')[1]);show=!!indoor&&Number(indoor.split('-').pop())===n&&(calm?d<(id.startsWith('venue-exit-')?13:8):true);if(n===3){if(id==='venue-3-down')show=show&&Venues.hallLevel===1;else show=show&&Venues.hallLevel!==1;}}
   else if(id.startsWith('resident-'))show=!indoor&&$('peopleMode').checked&&!scenic&&d<(calm?5.3:28);
   else if(id.startsWith('interiorDoor'))show=!indoor&&(calm?d<9:true);
   else if(id.startsWith('interiorExit')||id.startsWith('interiorAction')||id.startsWith('interiorSound')||id.startsWith('videoScreen'))show=!indoor&&(calm?d<5.8:true);
   else if(id.startsWith('experienceCard')||id==='guideCard')show=!indoor&&(calm?d<6.5:true);
   else show=!indoor&&(calm?d<7:true);
   setVisible(e,show);if(show&&!isStop)floating++;if(!show)hidden++;
  }
  placeMenu(head,fwd);lastHead.copy(head);lastMode=mode;stats={mode,visibleFloating:floating,hidden,signs,menuOpen:opened,menuPage:pages[page].name};
  if(changed)$('wayfindingStatus').textContent=calm?'Natural signs: controls are in the small left-hand menu. Approach residents, locations and doors.':'All learning cards: original layout. Toggle Natural signs anytime.';
 }
 return {register,clear,mount,tick,toggle,invoke,get info(){return {...stats,tracked:tracked.size,menuButtons:buttons.length}}};
})();
