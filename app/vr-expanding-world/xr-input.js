/* Offline point-and-pinch + controller selection. Uses native WebXR target rays. */
(function(){
 'use strict';
 const scene=document.querySelector('a-scene'),rig=document.getElementById('rig'),world=document.getElementById('world');
 if(!scene||!rig||!world)return;
 const raycaster=new THREE.Raycaster();raycaster.far=30;
 const origin=new THREE.Vector3(),direction=new THREE.Vector3(),rotation=new THREE.Quaternion();
 function elementFor(obj){while(obj){if(obj.el?.classList?.contains('interactable'))return obj.el;obj=obj.parent}return null}
 function trace(pose){if(!pose?.transform||!rig.object3D)return null;rig.object3D.updateWorldMatrix(true,false);
  const tr=pose.transform;origin.set(tr.position.x,tr.position.y,tr.position.z).applyMatrix4(rig.object3D.matrixWorld);
  rotation.set(tr.orientation.x,tr.orientation.y,tr.orientation.z,tr.orientation.w);
  direction.set(0,0,-1).applyQuaternion(rotation).transformDirection(rig.object3D.matrixWorld);
  raycaster.set(origin,direction);world.object3D.updateWorldMatrix(true,true);
  const candidates=[...world.querySelectorAll('.interactable')].filter(e=>e.object3D?.visible).map(e=>e.object3D);
  const hits=raycaster.intersectObjects(candidates,true);for(const h of hits){const el=elementFor(h.object);if(el&&el.isConnected)return{el,hit:h}}
  return null
 }
 function selectPose(pose){const target=trace(pose);if(!target)return false;target.el.emit('click',{intersection:target.hit,input:'webxr-select'},false);return true}
 // In VR each tracked pointer has its own reticle/ray. A single completed select
 // activates one target. Palm/system gestures are left to the headset.
 let session=null;const pointers=new Map(),last=new WeakMap(),pressed=new Map();
 function clear(source){const line=pointers.get(source);if(!line)return;scene.object3D.remove(line);line.geometry.dispose();line.material.dispose();pointers.delete(source)}
 function makeLine(source){const geometry=new THREE.BufferGeometry();geometry.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(6),3));const material=new THREE.LineBasicMaterial({color:source.hand?0xffd38a:0x76d8e6,transparent:true,opacity:.85,depthTest:true});const line=new THREE.Line(geometry,material);line.frustumCulled=false;line.visible=false;scene.object3D.add(line);pointers.set(source,line);return line}
 function poseFor(frame,source){try{const ref=scene.renderer?.xr?.getReferenceSpace();return ref&&frame&&source.targetRaySpace?frame.getPose(source.targetRaySpace,ref):null}catch(_){return null}}
 function select(e){if(pressed.has(e.inputSource))return;if(!e.inputSource||e.inputSource.targetRayMode!=='tracked-pointer')return;const now=performance.now();if(now-(last.get(e.inputSource)??-Infinity)<250)return;last.set(e.inputSource,now);const pose=poseFor(e.frame,e.inputSource);if(pose){const target=trace(pose);if(target&&!target.el.classList.contains('midi-key'))selectPose(pose)}}
 function selectStart(e){if(!e.inputSource||e.inputSource.targetRayMode!=='tracked-pointer')return;const pose=poseFor(e.frame,e.inputSource),hit=pose&&trace(pose);if(hit?.el.classList.contains('midi-key')){pressed.set(e.inputSource,hit.el);hit.el.emit('xrdown',{source:e.inputSource},false)}}
 function selectEnd(e){const pressedKey=pressed.get(e.inputSource);if(pressedKey){pressed.delete(e.inputSource);pressedKey.emit('xrup',{source:e.inputSource},false)}}
 function changed(){for(const source of [...pointers.keys()])if(![...session.inputSources].includes(source))clear(source);for(const source of [...pressed.keys()])if(![...session.inputSources].includes(source))selectEnd({inputSource:source});}
 function detach(){for(const source of [...pressed.keys()])selectEnd({inputSource:source});if(session){session.removeEventListener('selectstart',selectStart);session.removeEventListener('selectend',selectEnd);session.removeEventListener('select',select);session.removeEventListener('inputsourceschange',changed);session=null}for(const source of [...pointers.keys()])clear(source)}
 function attach(){const now=scene.renderer?.xr?.getSession();if(!now||now===session)return;detach();session=now;session.addEventListener('select',select);session.addEventListener('selectstart',selectStart);session.addEventListener('selectend',selectEnd);session.addEventListener('inputsourceschange',changed);session.addEventListener('end',detach,{once:true})}
 scene.addEventListener('enter-vr',attach);scene.addEventListener('exit-vr',detach);
 AFRAME.registerComponent('journey-xr-rays',{tick:function(){
  if(!scene.is('vr-mode'))return;
  attach();if(!session||!scene.frame)return;
  let hovered=null;for(const source of session.inputSources){if(source.targetRayMode!=='tracked-pointer')continue;const line=pointers.get(source)||makeLine(source);const pose=poseFor(scene.frame,source);if(!pose){line.visible=false;continue}
   const target=trace(pose);const end=target?target.hit.point:origin.clone().addScaledVector(direction,5);if(target?.el?.id?.startsWith("quickVR-"))hovered=target.el;
   const a=line.geometry.attributes.position;a.setXYZ(0,origin.x,origin.y,origin.z);a.setXYZ(1,end.x,end.y,end.z);a.needsUpdate=true;line.visible=true;line.material.opacity=target?.hit?.point?.isVector3?.valueOf()?1:.4;
  }window.QuickNav?.hover(hovered);
 }});
 scene.setAttribute('journey-xr-rays','');
 // Deterministic local QA can exercise the ray math without hardware or biometrics.
 window.JourneyXRInput=Object.freeze({selectFromPose:selectPose});
})();
