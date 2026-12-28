'use strict';
/* Memory Palace: reversible virtual object inspection. No physics, network or media. */
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory;else root.ExhibitInspection=factory(root.THREE)})(typeof window!=='undefined'?window:globalThis,function(T){
 const controllerSelector='[laser-controls],[oculus-touch-controls],[hand-controls],[tracked-controls],[tracked-controls-webxr]';
 const HAND_REACH=.24,RAY_LIMIT=2.2,HOLD_DISTANCE=.34,MAX_SIZE=.31;
 let scene=null,rig=null,items=[],extraItems=[],hands=new Map(),held=new Map(),nativeSession=null,nativeHeld=new Map(),active=false,selected=null,notify=()=>{},onSelect=()=>{},nextScan=0,gamepad=null,manual=false,stickX=0,stickY=0,lastTime=0;
 const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),Q=()=>new T.Quaternion();
 const usable=r=>r.loaded&&!r.error&&r.e.isConnected&&r.e.object3D&&r.e.object3D.visible&&r.e.object3D.parent;
 const S=r=>r.e.object3D;
 const d=r=>r.meta.meters;
 const biggest=r=>Math.max(d(r).width,d(r).depth,d(r).height);
 const all=()=>[...items,...extraItems];const heldBy=r=>[...held.values(),...nativeHeld.values()].some(h=>h.rec===r)||gamepad?.rec===r;
 function home(rec){const o=S(rec);return {rec,pos:o.position.clone(),rot:o.quaternion.clone(),scale:o.scale.clone()};}
 function restore(h){const o=S(h.rec);o.position.copy(h.pos);o.quaternion.copy(h.rot);o.scale.copy(h.scale);o.updateMatrixWorld(true);}
 function select(id){selected=all().find(r=>r.exhibit?.id===id||r.id===id)||null;return !!selected}
 function label(r){return r.exhibit?.title||r.id}
 function choose(r){selected=r;if(r.onSelect)r.onSelect();else onSelect(r.exhibit);}
 function visible(r){return usable(r)&&[...ancestors(S(r))].every(o=>o.visible!==false)}
 function* ancestors(o){while(o){yield o;o=o.parent}}
 function worldPose(o){o.updateWorldMatrix(true,false);return {p:o.getWorldPosition(V()),q:o.getWorldQuaternion(Q()),s:o.getWorldScale(V())}}
 function center(rec){const o=S(rec);o.updateWorldMatrix(true,false);return o.localToWorld(V(0,d(rec).height/2,0))}
 function radius(rec){const s=worldPose(S(rec)).s,m=d(rec);return Math.hypot(m.width*Math.abs(s.x),m.depth*Math.abs(s.z),m.height*Math.abs(s.y))/2}
 function scope(h){return active&&scene?.is('vr-mode')&&h?.isConnected&&h.object3D&&hands.get(h)?.connected!==false}
 function nearest(hand){return nearestAt(worldPose(hand.object3D))}function nearestAt(pose,aim=pose,limit=RAY_LIMIT){const dir=V(0,0,-1).applyQuaternion(aim.q).normalize();let near=null,best=Infinity,far=null,farDist=Infinity;
  const ray=new T.Raycaster(aim.p,dir,0,limit);
  for(const r of all()){if(!visible(r)||heldBy(r))continue;const surface=Math.max(0,pose.p.distanceTo(center(r))-radius(r));if(surface<HAND_REACH&&surface<best){near=r;best=surface}
   // Raycast actual exhibit geometry, not the display pedestal or card. A conservative
   // near sphere helps select the larger fabric shapes without requiring pixel-perfect aim.
   const o=center(r),along=o.clone().sub(aim.p).dot(dir),generous=along>0&&along<limit&&ray.ray.distanceToPoint(o)<Math.max(.085,radius(r));const hit=ray.intersectObject(S(r),true).find(x=>x.distance<=limit)||(generous?{distance:along}:null);
   if(hit&&hit.distance<farDist){farDist=hit.distance;far=r}
  }return near||far
 }
 function scaled(rec,h,pose,offset,rotation){const o=S(rec),parent=o.parent;if(!parent)return;const ps=worldPose(parent),desiredSize=Math.min(1,MAX_SIZE/biggest(rec));
  // In the gallery the parent is unit scale, but use world/local conversion as well.
  const qLocal=ps.q.clone().invert().multiply(rotation);o.quaternion.copy(qLocal);
  o.scale.set(desiredSize/Math.abs(ps.s.x||1),desiredSize/Math.abs(ps.s.y||1),desiredSize/Math.abs(ps.s.z||1));
  const at=pose.p.clone().add(offset.clone().applyQuaternion(pose.q));const cent=V(0,d(rec).height*.5,0).multiplyScalar(desiredSize).applyQuaternion(rotation);
  o.position.copy(parent.worldToLocal(at.sub(cent)));o.updateMatrixWorld(true)
 }
 function handFrame(hand,h){if(!scope(hand)||!usable(h.rec)){drop(hand);return}const pose=worldPose(hand.object3D);scaled(h.rec,h,pose,V(0,.025,-HOLD_DISTANCE),pose.q.clone().multiply(h.relative));}
 function grab(hand){if(!scope(hand)||nativeSession||held.has(hand)||manual)return false;const r=nearest(hand);if(!r)return false;const h=home(r);h.relative=worldPose(hand.object3D).q.clone().invert().multiply(worldPose(S(r)).q);held.set(hand,h);choose(r);handFrame(hand,h);notify(label(r)+' · hold grip to inspect; release to return');return true}
 function drop(hand){const h=held.get(hand);if(!h)return false;held.delete(hand);restore(h);notify(label(h.rec)+' returned to its display');return true}
 function attach(hand){if(hands.has(hand))return;const h={connected:true,down:()=>grab(hand),up:()=>drop(hand),lost:()=>{h.connected=false;drop(hand)},found:()=>{h.connected=true}};
  // Use A-Frame's grip-specific tracked controller events. Do not intercept trigger,
  // raycaster cursor clicks, thumbsticks, walking or any existing event handlers.
  hand.addEventListener('gripdown',h.down);hand.addEventListener('gripup',h.up);hand.addEventListener('controllerdisconnected',h.lost);hand.addEventListener('controllerconnected',h.found);hands.set(hand,h)}
 function detach(hand,h){drop(hand);hand.removeEventListener('gripdown',h.down);hand.removeEventListener('gripup',h.up);hand.removeEventListener('controllerdisconnected',h.lost);hand.removeEventListener('controllerconnected',h.found);hands.delete(hand)}
 function nativePose(source,frame,ray=false){try{let ref=scene?.renderer?.xr?.getReferenceSpace(),space=ray?source.targetRaySpace:(source.gripSpace||source.targetRaySpace),pose=ref&&space&&frame?.getPose(space,ref);if(!pose||!rig?.object3D)return null;rig.object3D.updateWorldMatrix(true,false);let t=pose.transform;return {p:V(t.position.x,t.position.y,t.position.z).applyMatrix4(rig.object3D.matrixWorld),q:rig.object3D.getWorldQuaternion(Q()).multiply(Q().set(t.orientation.x,t.orientation.y,t.orientation.z,t.orientation.w))}}catch{return null}}
 function nativeDrop(source){let h=nativeHeld.get(source);if(!h)return false;nativeHeld.delete(source);if(h.rec.e.isConnected)restore(h);(h.rec.notify||notify)(label(h.rec)+" returned");return true}
 function squeezeStart(e){let s=e.inputSource;if(!active||manual||!s||s.hand||s.targetRayMode!=="tracked-pointer"||nativeHeld.has(s))return false;let pose=nativePose(s,e.frame),aim=nativePose(s,e.frame,true);if(!pose)return false;let rec=nearestAt(pose,aim||pose,2.5);if(!rec)return false;let h=home(rec);h.relative=pose.q.clone().invert().multiply(worldPose(S(rec)).q);nativeHeld.set(s,h);choose(rec);scaled(rec,h,pose,V(0,.025,-HOLD_DISTANCE),pose.q.clone().multiply(h.relative));(rec.notify||notify)(label(rec)+" held - release grip to return");return true}
 function squeezeEnd(e){nativeDrop(e.inputSource)}
 function nativeChanged(){if(!nativeSession)return;for(let s of nativeHeld.keys())if(![...nativeSession.inputSources].includes(s))nativeDrop(s)}
 function unbindNative(){for(let s of [...nativeHeld.keys()])nativeDrop(s);if(nativeSession){nativeSession.removeEventListener("squeezestart",squeezeStart);nativeSession.removeEventListener("squeezeend",squeezeEnd);nativeSession.removeEventListener("inputsourceschange",nativeChanged);nativeSession.removeEventListener("end",unbindNative);nativeSession=null}}
 function bindNative(){let session=scene?.renderer?.xr?.getSession()||null;if(session===nativeSession)return;unbindNative();if(!session)return;nativeSession=session;session.addEventListener("squeezestart",squeezeStart);session.addEventListener("squeezeend",squeezeEnd);session.addEventListener("inputsourceschange",nativeChanged);session.addEventListener("end",unbindNative)}
 function nativeTick(){bindNative();for(let [source,h] of [...nativeHeld]){if(!active||!visible(h.rec)){nativeDrop(source);continue}let pose=nativePose(source,scene.frame);if(pose)scaled(h.rec,h,pose,V(0,.025,-HOLD_DISTANCE),pose.q.clone().multiply(h.relative))}}
 function scan(){if(!scene)return;const found=new Set(scene.querySelectorAll(controllerSelector));for(const [hand,h] of hands)if(!hand.isConnected||!found.has(hand))detach(hand,h);for(const hand of found)attach(hand)}
 function getCamera(){return scene?.camera||rig?.querySelector?.('[camera]')?.object3D||null}
 function padStart(){if(!active||held.size||nativeHeld.size)return false;const cam=getCamera();if(!cam)return false;const pose=worldPose(cam),aimed=nearestAt(pose,pose,3.2);if(aimed)choose(aimed);if(!selected||!visible(selected)||pose.p.distanceTo(center(selected))>3.5)return false;gamepad=home(selected);gamepad.viewRot=Q();manual=true;(selected.notify||notify)(label(selected)+' · Right stick or D-pad rotates; toggle inspection to return');return true}
 function padStop(){if(!gamepad)return false;restore(gamepad);(gamepad.rec.notify||notify)(label(gamepad.rec)+' returned to its display');gamepad=null;manual=false;stickX=stickY=0;bridgeTime=0;return true}
 function togglePad(){return manual?padStop():padStart()}
 function padFrame(dt){if(!gamepad)return;if(!active||!usable(gamepad.rec)){padStop();return}const cam=getCamera();if(!cam){padStop();return}const p=worldPose(cam);
  // Rotate the object relative to the view; model follows camera at arm's-length, with
  // capped scale. Only in explicit inspection mode. Existing right-stick turning stays intact.
  const yaw=Q().setFromAxisAngle(V(0,1,0),stickX*dt*1.9),pitch=Q().setFromAxisAngle(V(1,0,0),stickY*dt*1.9);
  gamepad.viewRot.premultiply(yaw).multiply(pitch).normalize();scaled(gamepad.rec,gamepad,p,V(.12,-.08,-.63),p.q.clone().multiply(gamepad.viewRot));
 }
 function dead(v){return Math.abs(v)>.18?Math.max(-1,Math.min(1,v)):0}
 function setPadAxes(x,y){stickX=dead(Number(x)||0);stickY=dead(Number(y)||0)}
 // Existing bridge / gamepad loop may call this explicit API. Returns true only when
 // inspection has consumed the supplied rotation input, so callers keep locomotion otherwise.
 function routePad(x,y){if(!manual)return false;bridgeTime=lastTime;setPadAxes(x,y);return true}
 const button=(pad,i)=>!!pad.buttons?.[i]&&(typeof pad.buttons[i]==='object'?pad.buttons[i].pressed:pad.buttons[i]>.5);
 function isDS4(pad){return /dualshock|wireless controller|054c.*(?:05c4|09cc)|sony.*(?:playstation|controller)/i.test(pad.id||'')}
 let padIndex=null,padToggleWas=false,dpadUsed=false,bridgeTime=0,externalMode=false,externalIndex=null,externalToggle=false;
 function routeController(pad){
  externalMode=true;
  if(!pad||!(pad.index==='laptop'||isDS4(pad))){if(externalIndex!==null&&manual)padStop();externalIndex=null;externalToggle=false;return false}
  if(externalIndex!==pad.index){if(externalIndex!==null&&manual)padStop();externalIndex=pad.index;externalToggle=button(pad,6)&&button(pad,7);return manual}
  const was=manual,toggle=button(pad,6)&&button(pad,7);
  if(toggle&&!externalToggle&&active)togglePad();
  externalToggle=toggle;
  if(manual){const x=Number(button(pad,15))-Number(button(pad,14)),y=Number(button(pad,13))-Number(button(pad,12));routePad(x||pad.axes[2],y||pad.axes[3])}
  return was||manual
 }
 function pollPad(){if(typeof navigator==='undefined'||!navigator.getGamepads)return;const pads=Array.from(navigator.getGamepads()||[]).filter(p=>p&&p.connected&&isDS4(p));let pad=pads.find(p=>p.index===padIndex)||pads[0];if(!pad){if(padIndex!==null&&manual)padStop();padIndex=null;padToggleWas=false;dpadUsed=false;return}if(padIndex!==pad.index){padToggleWas=false;padIndex=pad.index}
  // Dual-trigger squeeze toggles explicit inspection without Cross/Circle/L1/R1;
  // D-pad rotates the object without borrowing the existing analog locomotion sticks.
  const toggle=button(pad,6)&&button(pad,7);if(toggle&&!padToggleWas&&active)togglePad();padToggleWas=toggle;
  if(manual){const x=Number(button(pad,15))-Number(button(pad,14)),y=Number(button(pad,13))-Number(button(pad,12));if(x||y){setPadAxes(x,y);dpadUsed=true}else if(dpadUsed){setPadAxes(0,0);dpadUsed=false}}
 }
 function update(opts){const t=Number(opts?.time??(typeof performance!=='undefined'?performance.now():Date.now()));const dt=lastTime?Math.min(.05,Math.max(0,(t-lastTime)/1000)):0;lastTime=t;
  extraItems=window.WorldProps?.inspectionItems||[];active=(!!opts?.gallery&&!opts?.quiz)||extraItems.some(visible);if(!active){for(const s of [...nativeHeld.keys()])nativeDrop(s);for(const hand of [...held.keys()])drop(hand);padStop()}
  if(t>=nextScan){scan();nextScan=t+350}
  if(!scene?.is('vr-mode'))for(const hand of [...held.keys()])drop(hand);
  nativeTick();for(const [hand,h] of [...held])handFrame(hand,h);if(bridgeTime&&t-bridgeTime>250){bridgeTime=0;setPadAxes(0,0)}if(!externalMode)pollPad();padFrame(dt);
 }
 function configure(opts){clear();scene=opts.scene;rig=opts.rig;items=opts.items||[];notify=opts.notify||(()=>{});onSelect=opts.onSelect||(()=>{});scan()}
 function clear(){unbindNative();for(const [hand,h] of [...hands])detach(hand,h);padStop();items=[];extraItems=[];selected=null;active=false;scene=null;rig=null;padIndex=null;padToggleWas=false;dpadUsed=false;bridgeTime=0;externalMode=false;externalIndex=null;externalToggle=false;nextScan=0;lastTime=0;notify=()=>{};onSelect=()=>{}}
 return {configure,clear,update,select,togglePad,padStop,routePad,routeController,get info(){return {active,held:[...held.values(),...nativeHeld.values()].map(h=>h.rec.id),selected:selected?.id||null,ps4Inspection:manual,controllerCount:hands.size,nativeXR:!!nativeSession,extraItems:extraItems.length}}}
});
