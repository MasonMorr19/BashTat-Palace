'use strict';
(function(root){
 function rows(c){
  if(c.palace)return [['Next room','roomsNext'],['Previous room','roomsPrev'],['Hear words','roomsHear'],['Reveal words','roomsReveal'],...(PalaceRooms.layered?[['Next layer of words','roomsLayer']]:[]),['Nature sounds','roomsSound'],['Story walk: start, stop, continue','storyPlay'],['Return to city','roomsEnter']];
  if(c.bus)return [['Next stop / pause','tourNext'],['Change window seat','tourBoard'],['Replay guide','tourReplay'],['Motion mode','tourMode'],['Auto tour','tourAuto'],['Guide on / off','tourGuide'],['Get off bus','tourExit'],['Visit nearby locus','tourLocus']];
  if(c.dialogue)return [['Say selected topic','dialogueSay'],['Next conversation topic','@topic'],['Repeat recording','dialogueRepeat'],['Finish conversation','dialogueClose']];
  if(c.venue)return [['Talk to venue host','@host'],['Closest learning station','@station'],['Study local words','quickHear'],['Leave building','venueExit'],['Inspect nearby object','@inspect'],['Study object word','@hearProp'],['Feel and hear object','@senses'],['World audio','profileAudio']];
  if(c.room)return [['Interact in room','roomAction'],['Leave room','exitRoom'],['Talk to nearby resident','peopleTalk'],['World audio','profileAudio']];
  return [['Talk to closest resident','peopleTalk'],['Enter nearby building','venueEnter'],['Enter nearby room','enterRoom'],['Visit arena entrance','@arena'],['Visit tour bus','tourVisit'],['Board / change seat','tourBoard'],['Inspect nearby object','@inspect'],['Study object word','@hearProp']];
 }
 const arena={width:84,depth:52,rinkWidth:58,rinkDepth:29,rows:5,seats:30};
 if(typeof module!=='undefined'&&module.exports)module.exports={rows,arena};
 if(typeof document==='undefined')return;
 const T=THREE,$=id=>document.getElementById(id),scene=document.querySelector('a-scene'),world=$('world'),rig=$('rig');
 let open=false,selected=0,cards=[],signature='',lastPaint=0,toastUntil=0;
 function context(){return {palace:!!window.PalaceRooms?.active,bus:!!window.TourBus?.riding,dialogue:!!window.LivingDialogue?.info.visible,venue:!!window.Venues?.inside,room:!!window.InteriorWorld?.info.inside}}
 function current(){return rows(context())}
 function close(){open=false;signature='';selected=0;}
 function toggle(){open=!open;signature='';selected=0;return open}
 function move(n){let r=current();selected=(selected+n+r.length)%r.length;signature=''}
 function perform(id){
  if(id==='@inspect'){if(ExhibitInspection.info.ps4Inspection)return ExhibitInspection.togglePad();WorldProps.nearestChoose(false);return ExhibitInspection.togglePad()}if(id==='@hearProp')return WorldProps.nearestChoose(true);if(id==='@senses')return WordSenses.nearest();if(id==='@topic')return LivingDialogue.cycleTopic();
  if(id==='@arena')return Venues.visitArena();
  if(id==='@host'){let v=Venues.info.venues.find(v=>v.key===Venues.inside);if(v)return LivingDialogue.resident(StreetWalk.city,v.kind===2?'teacher':'guide',v.kind===2?'repeat_word':'culture');return false}
  if(id==='@station'){let info=Venues.info,v=info.venues.find(v=>v.key===info.active);if(!v)return false;let p=rig.object3D.position;let s=v.stations.slice().sort((a,b)=>Math.hypot(p.x-v.ix-a.x,p.z-v.iz-a.z)-Math.hypot(p.x-v.ix-b.x,p.z-v.iz-b.z))[0];if(s)return Venues.activateStation(s.id);return false}
  const e=$(id);if(!e||e.disabled)return false;e.click();return true
 }
 function select(i=selected){const r=current();if(!r[i])return false;let old=JSON.stringify(context());try{const result=perform(r[i][1]);if(result===false){toast('Move closer or action unavailable');return false}if(JSON.stringify(context())!==old){selected=0;signature='';}else signature='';toast(r[i][0]);return true}catch(e){toast(e.message);return false}}
 function toast(s){$('worldActionToast').textContent=s;toastUntil=performance.now()+2500;}
 function discard(){for(let a of cards){a.e.remove();a.geo.dispose();a.mat.dispose();a.tex.dispose()}cards=[]}
 function make(i){let c=document.createElement('canvas');c.width=720;c.height=196;let g=c.getContext('2d'),tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;let geo=new T.PlaneGeometry(.72,.196),mat=new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,depthTest:false,toneMapped:false});let mesh=new T.Mesh(geo,mat);mesh.renderOrder=250;let e=document.createElement('a-entity');e.id='worldAction-'+i;world.append(e);let mounted=()=>e.setObject3D('mesh',mesh);if(e.hasLoaded)mounted();else e.addEventListener('loaded',mounted,{once:true});e.addEventListener('click',()=>i===0?toggle():select(i-1));return {e,geo,mat,tex,draw(title,sub,focus){g.fillStyle=focus?'#274e58':'#112b36';g.fillRect(0,0,720,196);g.strokeStyle=focus?'#ffdb81':'#86b9ba';g.lineWidth=focus?11:6;g.strokeRect(5,5,710,186);g.fillStyle='#fff0cf';g.textAlign='center';g.font='bold 45px system-ui';g.fillText(title,360,77,680);g.fillStyle='#ecf8ff';g.font='31px system-ui';g.fillText(sub||'',360,142,682);tex.needsUpdate=true}}}
 function label(c){return c.palace?'Palace room':c.bus?'Tour bus':c.dialogue?'Conversation':c.venue?'Inside venue':c.room?'Inside room':'Explore'}
 function tick(t,head,fwd){
  if(!window.StreetWalk)return;if(t>=toastUntil)$('worldActionToast').textContent='';
  const vr=scene.is('vr-mode'),ps4=window.PalaceControls?.current()==='ps4';
  if(!open&&!vr){if(cards.length)discard();return}
  if(!cards.length||!cards[0].e.isConnected){discard();cards=Array.from({length:9},(_,i)=>make(i));signature=''}
  let c=context(),r=current(),sig=JSON.stringify([c,r,open,selected,LivingDialogue.info.current?.id,StreetWalk.city]);
  if(sig!==signature&&t-lastPaint>100){lastPaint=t;signature=sig;cards[0].draw(open?label(c)+' · close':'World actions',open?'Select to close':'Point and select',false);r.forEach((a,i)=>cards[i+1].draw(a[0],c.dialogue&&i===0?(LivingDialogue.info.current?.english||'Choose a topic'):'Select',selected===i));}
  let flat=new T.Vector3(fwd.x,0,fwd.z);if(flat.lengthSq()<.001)flat.set(0,0,-1);flat.normalize();let right=new T.Vector3(-flat.z,0,flat.x);
  cards.forEach((a,i)=>{let shown=i===0||open&&i<=r.length,idx=i-1,row=Math.floor(idx/2),col=idx%2;let offset=i===0?0:(col? .39:-.39),dy=i===0?.48:.22-row*.235;
   let p=head.clone().addScaledVector(flat,1.75).addScaledVector(right,(open?0:.65)+offset).add(new T.Vector3(0,dy,0));a.e.object3D.position.copy(p);a.e.object3D.lookAt(head);a.e.object3D.visible=shown;a.e.classList.toggle('interactable',shown)});
 }
 $('worldActionsToggle').onclick=toggle;
 window.addEventListener('keydown',e=>{if(e.target.matches?.('input,select,textarea,button'))return;if(e.key.toLowerCase()==='f'&&!e.repeat){e.preventDefault();toggle()}if(e.key==='Escape'&&open)close()});
 for(const n of ['enter-vr','exit-vr'])scene.addEventListener(n,close);
 window.PalaceWorldActions={toggle,close,move,select,tick,perform,get open(){return open},get info(){return {open,selected,context:context(),actions:current().map(r=>r[0])}}};
})(typeof window!=='undefined'?window:globalThis);