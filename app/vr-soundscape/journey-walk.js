/* Optional local locomotion. No remote input, no automatic motion, no MIDI output. */
(function(root){
'use strict';
const DEAD=.20,TURN=30;
function stick(x,y){x=Number(x)||0;y=Number(y)||0;const mag=Math.min(1,Math.hypot(x,y));if(mag<=DEAD)return{x:0,y:0};const raw=Math.hypot(x,y),strength=(mag-DEAD)/(1-DEAD);return{x:x/raw*strength,y:y/raw*strength}}
function enhanced(){return typeof window!=='undefined'&&window.MusicRoom?.enhanced}
function bounds(mode){return mode==='music'?(enhanced()?{x:3.5,minZ:-4.0,maxZ:4.0}:{x:5.1,minZ:-5.5,maxZ:5.4}):{x:6.0,minZ:-5.0,maxZ:7.0}}
function insideDesk(x,z){return enhanced()?((Math.abs(x)<1.55&&z>-2.98&&z<-.50)||(x>2.04&&x<3.0&&z>-1.7&&z<.0)):(Math.abs(x)<2.5&&z>-3.05&&z< -1.05)}
function canMove(oldX,oldZ,x,z,room){const lim=bounds(room);return Number.isFinite(x)&&Number.isFinite(z)&&Math.abs(x)<=lim.x&&z>=lim.minZ&&z<=lim.maxZ&&(room!=='music'||!insideDesk(x,z)||insideDesk(oldX,oldZ))}
function nextTurn(axis,latched){if(Math.abs(axis)<.35)return{latched:false,degrees:0};if(!latched&&Math.abs(axis)>.74)return{latched:true,degrees:axis>0?-TURN:TURN};return{latched,degrees:0}}
const core={stick,bounds,canMove,nextTurn};if(typeof module==='object'&&module.exports){module.exports=core;return}
const scene=document.querySelector('a-scene'),rig=document.getElementById('rig'),world=document.getElementById('world'),mode=document.getElementById('walkMode'),enablePad=document.getElementById('enableGamepad'),haptic=document.getElementById('walkHaptic'),status=document.getElementById('walkStatus');
if(!scene||!rig||!world||!mode)return;
const THREEjs=root.THREE,forward=new THREEjs.Vector3(),right=new THREEjs.Vector3(),pos=new THREEjs.Vector3(),head=new THREEjs.Vector3(),localHead=new THREEjs.Vector3(),quat=new THREEjs.Quaternion(),ray=new THREEjs.Raycaster();
ray.far=25;
let latched=false,previousButtons=[],lastDevice=null,neutral=false,board=null,boardMode='',lastStatus='';
function walking(){return mode.value!=='teleport'}
function speed(){return mode.value==='walk-normal'?1.05:.65}
function message(s){if(s!==lastStatus){status.textContent=s;lastStatus=s}}
function reset(){latched=false;previousButtons=[];lastDevice=null;neutral=false}
function room(){return PALACES[palace].language}
function haptics(pad){if(!haptic.checked||!pad)return;try{if(pad.hapticActuators?.[0]?.pulse)pad.hapticActuators[0].pulse(.16,55).catch(()=>{});else if(pad.vibrationActuator?.playEffect)pad.vibrationActuator.playEffect('dual-rumble',{duration:55,strongMagnitude:.12,weakMagnitude:.14}).catch(()=>{})}catch{}}
function viewPose(){try{const ref=scene.renderer?.xr?.getReferenceSpace();return ref&&scene.frame?.getViewerPose(ref)?.transform||null}catch{return null}}
function view(outForward,outHead){
 const pose=scene.is('vr-mode')?viewPose():null;
 if(pose){rig.object3D.updateWorldMatrix(true,false);outForward.set(0,0,-1).applyQuaternion(quat.set(pose.orientation.x,pose.orientation.y,pose.orientation.z,pose.orientation.w)).transformDirection(rig.object3D.matrixWorld);outHead.set(pose.position.x,pose.position.y,pose.position.z).applyMatrix4(rig.object3D.matrixWorld)}
 else{const camera=document.getElementById('camera').object3D;camera.updateWorldMatrix(true,false);outForward.set(0,0,-1).applyQuaternion(camera.getWorldQuaternion(quat));camera.getWorldPosition(outHead)}
 return pose;
}
function walk(x,y,dt){
 if(!walking()||dt<=0)return;
 const v=stick(x,y);if(!v.x&&!v.y)return;
 view(forward,head);forward.y=0;if(forward.lengthSq()<.0001)return;forward.normalize();right.set(-forward.z,0,forward.x);
 pos.copy(rig.object3D.position);const pace=speed()*Math.min(dt,0.05),dx=(right.x*v.x-forward.x*v.y)*pace,dz=(right.z*v.x-forward.z*v.y)*pace;
 let nx=pos.x+dx,nz=pos.z+dz,r=room();
 // Stay within each room and slide along simple boundaries instead of cutting through the studio desk.
 if(!canMove(pos.x,pos.z,nx,nz,r)){nx=canMove(pos.x,pos.z,pos.x+dx,pos.z,r)?pos.x+dx:pos.x;nz=canMove(nx,pos.z,nx,pos.z+dz,r)?pos.z+dz:pos.z}
 if(canMove(pos.x,pos.z,nx,nz,r))rig.setAttribute('position',p(nx,pos.y,nz));
}
function snap(deg){
 if(!deg||!walking())return;
 view(forward,head);
 rig.object3D.updateWorldMatrix(true,false);localHead.copy(head);rig.object3D.worldToLocal(localHead);
 let angle=rig.object3D.rotation.y+THREEjs.MathUtils.degToRad(deg),posBefore=rig.object3D.position.clone();
 const r=room(),rot=rig.getAttribute('rotation');rig.setAttribute('rotation',p(rot.x,THREEjs.MathUtils.radToDeg(angle),rot.z));
 rig.object3D.updateWorldMatrix(true,false);pos.copy(localHead);rig.object3D.localToWorld(pos);
 const nx=posBefore.x+head.x-pos.x,nz=posBefore.z+head.z-pos.z;
 if(canMove(posBefore.x,posBefore.z,nx,nz,r))rig.setAttribute('position',p(nx,posBefore.y,nz));
 else rig.setAttribute('rotation',p(rot.x,THREEjs.MathUtils.radToDeg(angle-THREEjs.MathUtils.degToRad(deg)),rot.z));
}
function gazeSelect(){
 view(forward,head);ray.set(head,forward.normalize());world.object3D.updateWorldMatrix(true,true);
 const items=[...world.querySelectorAll('.interactable')].filter(e=>e.object3D?.visible).map(e=>e.object3D);
 for(const hit of ray.intersectObjects(items,true)){
  let o=hit.object;while(o&&!o.el?.classList?.contains('interactable'))o=o.parent;
  const el=o?.el;if(!el?.isConnected)continue;
  if(el.classList.contains('midi-key'))return; // never play instrument notes through a navigation button
  el.emit('click',{intersection:hit,input:'standard-gamepad'},false);return;
 }
}
function xrSticks(session){
 const srcs=[...session.inputSources].filter(s=>!s.hand&&s.gamepad&&s.gamepad.mapping==='xr-standard');
 // xr-standard thumbstick axes 2 and 3 are distinct from touchpad axes 0 and 1.
 const left=srcs.find(s=>s.handedness==='left'&&s.gamepad.axes.length>=4),right=srcs.find(s=>s.handedness==='right'&&s.gamepad.axes.length>=4);
 if(!left&&!right)return null;
 return{id:'xr-touch',x:left?.gamepad.axes[2]||0,y:left?.gamepad.axes[3]||0,turn:right?.gamepad.axes[2]||0,buttons:[],pad:right?.gamepad||left?.gamepad};
}
function detectPad(session){

 let pads=[];try{pads=[...(navigator.getGamepads?.()||[])]}catch{}
 if(session)pads.push(...[...session.inputSources].map(s=>s.gamepad));
 const g=pads.find(p=>p?.connected!==false&&p?.mapping==='standard'&&p.axes?.length>=4);if(!g)return null;
 return{id:'standard-'+(g.index??'xr'),x:g.axes[0],y:g.axes[1],turn:g.axes[2],buttons:g.buttons.map(b=>!!b.pressed),pad:g};
}
function standardPad(session){return enablePad.checked?detectPad(session):null;}
let diagAt=0;function gamepadDiagnostics(session,t){if(t-diagAt<250)return;diagAt=t;const el=document.getElementById('gamepadDiag'),g=detectPad(session);if(!el)return;if(!g){el.textContent='Gamepad: none detected. Pair USB/Bluetooth and press a button.';return;}const p=g.pad,id=String(p.id||'Standard gamepad').slice(0,100),buttons=g.buttons.map((v,i)=>v?i:null).filter(v=>v!==null).join(', ');el.textContent=(enablePad.checked?'Gamepad active: ':'Gamepad detected (disabled): ')+id+' | Left '+g.x.toFixed(2)+', '+g.y.toFixed(2)+' | Turn '+g.turn.toFixed(2)+' | Buttons '+(buttons||'none');}
function updateBoard(){
 if(!board||!world.contains(board.ent)){
  board=panel(-4.55,3.15,2.65,2.5,1.15,'Comfort walking',[walking()?'Walking enabled':'Teleport only','Left stick · walk','Select to toggle'],()=>{mode.value=walking()?'teleport':'walk-slow';mode.dispatchEvent(new Event('change'));},90);
  board.ent.setAttribute('data-walking-panel','1');const padPanel=panel(-4.65,2.0,2.65,2.45,.9,'PlayStation / gamepad',[enablePad.checked?'External gamepad enabled':'Quest Touch default','Select to toggle'],()=>{enablePad.checked=!enablePad.checked;enablePad.dispatchEvent(new Event('change'));padPanel.draw('PlayStation / gamepad',[enablePad.checked?'External gamepad enabled':'Quest Touch default','Select to toggle']);},90);boardMode=mode.value;
 }else if(boardMode!==mode.value){board.draw('Comfort walking',[walking()?'Walking enabled':'Teleport only','Left stick · walk','Select to toggle']);boardMode=mode.value;}
}
mode.onchange=()=>{reset();updateBoard();message(walking()?'Walking enabled. Start slowly.':'Teleport only. Walk controls disabled.')};
enablePad.onchange=()=>{reset();message(enablePad.checked?'Press a controller button to expose a standard gamepad.':'External controller off.')};
new MutationObserver(()=>updateBoard()).observe(world,{childList:true});
scene.addEventListener('loaded',updateBoard,{once:true});if(scene.hasLoaded)updateBoard();
window.addEventListener('blur',reset);document.addEventListener('visibilitychange',reset);scene.addEventListener('enter-vr',reset);scene.addEventListener('exit-vr',reset);
AFRAME.registerComponent('journey-comfort-walk',{tick:function(t,dt){
 const immersive=scene.is('vr-mode'),session=immersive?scene.renderer?.xr?.getSession():null;
 if((immersive&&(!session||session.visibilityState!=='visible'))||(!immersive&&(document.hidden||!document.hasFocus()))){reset();return}
 gamepadDiagnostics(session,t);
 const input=standardPad(session)||(session?xrSticks(session):null);
 if(!input){reset();return}
 if(lastDevice!==input.id){reset();lastDevice=input.id}
 if(!neutral){if(Math.hypot(input.x,input.y)<DEAD&&Math.abs(input.turn)<.35&&!input.buttons.some(Boolean)){neutral=true;message('Controller ready. '+(walking()?'Walk enabled.':'Teleport only.'))}else message('Centre the sticks and release buttons.');return}
 walk(input.x,input.y,dt/1000);
 const turn=nextTurn(input.turn,latched);latched=turn.latched;if(turn.degrees&&walking()){snap(turn.degrees);haptics(input.pad)}
 const pressed=i=>input.buttons[i]&&!previousButtons[i];
 if(pressed(0))gazeSelect();if(pressed(4)&&room()!=='music')go(-1);if(pressed(5)&&room()!=='music')go(1);
 if(pressed(3))home();previousButtons=input.buttons;
}});
scene.setAttribute('journey-comfort-walk','');
root.JourneyWalkCore=Object.freeze(core);
})(typeof window==='object'?window:globalThis);
