'use strict';
window.SceneSound=(()=>{
 const $=id=>document.getElementById(id),out=$('musicTrack');
 const original={ufa:['ufa','Ufa · River morning'],kazan:['kazan','Kazan · Courtyard steps'],tahanan:['tahanan','Tahanan · Garden morning']};
 const titles={outdoor:'Outdoor walk',arena:'Arena · practice rhythms',gallery:'Gallery · quiet discovery',school:'Classroom · learning',cafe:'Café · warm conversation',home:'Home · evening rest'};
 let enabled=false,zone='outdoor',region='ufa',ctx=null,score=null,bed=null,gen=0,fade=0,playPending=false,playingRoom='',lastError='',cues=0,ticks=0,lastTick=performance.now(),custom={},worldDucking=1;
 function path(n){return 'sound/score/'+n+'.ogg';}
 function sceneZone(){const v=Venues.inside;if(v){const kind=Number(v.split('-').pop());return ['arena','gallery','school'][kind]||'gallery';}if(window.CityBlock?.inside)return 'cafe';const i=InteriorWorld.info.inside;if(i){const r=InteriorWorld.info.rooms.find(r=>r.id===i);return r?.type||'home';}return 'outdoor';}
 function status(message){$('soundtrackToggle').textContent=enabled?'Pause adaptive soundtrack':'Enable adaptive soundtrack';$('musicPlay').textContent=enabled?'Pause soundtrack':'Play soundtrack';$('soundtrackStatus').textContent=message||(!enabled?'Soundtrack paused. Choose a track or enable original themes.':titles[zone]+(custom[zone]?' (your local file)':' (original local theme)')+(lastError?' · '+lastError:''));}
 function originalOutdoor(force=false){const [name,title]=original[region]||original.ufa;return CultureWalk.useOriginal(path(name),title,force);}
 function tryOut(){if(!enabled||zone!=='outdoor'||!CultureWalk.sourceURL||playPending||!out.paused)return;playPending=true;out.play().catch(e=>{lastError='Press Play to allow music: '+e.message;status();}).finally(()=>{playPending=false;});}
 function ensureCtx(){if(!ctx)ctx=new(window.AudioContext||window.webkitAudioContext)();return ctx.resume();}
 function fadeSlot(slot){if(!slot||!ctx)return;try{const t=ctx.currentTime;slot.gain.gain.cancelScheduledValues(t);slot.gain.gain.setTargetAtTime(0,t,.10);slot.source.stop(t+.48);}catch(e){}}
 function removeRoom(){fadeSlot(score);fadeSlot(bed);score=null;bed=null;playingRoom='';}
 async function bufferFor(name,file){const a=file?await file.arrayBuffer():await fetch(path(name)).then(r=>{if(!r.ok)throw Error('Missing sound asset '+name);return r.arrayBuffer();});return ctx.decodeAudioData(a);}
 function playBuffer(buffer,volume){const source=ctx.createBufferSource(),gain=ctx.createGain();source.buffer=buffer;source.loop=true;gain.gain.value=0;source.connect(gain);gain.connect(ctx.destination);source.start(0);gain.gain.setTargetAtTime(volume,ctx.currentTime,.12);source.onended=()=>{try{source.disconnect();gain.disconnect();}catch{}};return {source,gain};}
 async function startRoom(which){const ticket=++gen;removeRoom();if(!enabled||which==='outdoor')return;try{await ensureCtx();const [a,b]=await Promise.all([bufferFor(which,custom[which]),bufferFor(which+'-bed')]);if(ticket!==gen||!enabled||zone!==which)return;score=playBuffer(a,Number($('roomMusicVolume').value)/100*.62);bed=playBuffer(b,Number($('roomFXVolume').value)/100*.38);playingRoom=which;lastError='';status();}catch(e){if(ticket===gen){lastError='Room audio unavailable: '+e.message;status();}}}
 function route(next,newRegion,force=false){const changed=next!==zone||newRegion!==region;zone=next;region=newRegion;if(changed||force){
   worldDucking=zone==='outdoor'?1:.28;window.StreetWalk?.refreshMix();
   if(!enabled){++gen;removeRoom();status();return;}
   if(zone==='outdoor'){++gen;removeRoom();originalOutdoor();tryOut();}
   else startRoom(zone);
   status();
  }}
 async function toggle(){if(enabled){stop();return false;}enabled=true;lastError='';region=window.StreetWalk?.city||'ufa';zone=sceneZone();worldDucking=zone==='outdoor'?1:.28;const unlock=ensureCtx().catch(e=>{lastError=e.message;status();});if(zone==='outdoor'){originalOutdoor();out.volume=0;tryOut();}else startRoom(zone);
  window.StreetWalk?.ensureAmbient();window.StreetWalk?.refreshMix();status();await unlock;return true;
 }
 function stop(){enabled=false;++gen;removeRoom();fade=0;out.volume=0;out.pause();status();return false;}
 function selectionChanged(){if(enabled&&zone==='outdoor')tryOut();}
 function tick(dt){if(!window.StreetWalk)return;
  const next=sceneZone(),reg=StreetWalk.city;if(next!==zone||reg!==region)route(next,reg);
  const target=enabled&&zone==='outdoor'?1:0;const now=performance.now(),seconds=Math.min(.6,Math.max(.001,(now-lastTick)/1000));lastTick=now;const step=Math.min(1,seconds*1.9);fade=target>fade?Math.min(target,fade+step):Math.max(target,fade-step);
  out.volume=Math.min(1,Math.max(0,Number($('musicVolume').value)/100*fade*(window.TourBus?.speaking?.valueOf()?0.26:1)));
  if(target===0&&fade<.001&&!out.paused)out.pause();
  if(ctx?.state==='running'){if(score)score.gain.gain.setTargetAtTime(Number($('roomMusicVolume').value)/100*.62,ctx.currentTime,.10);if(bed)bed.gain.gain.setTargetAtTime(Number($('roomFXVolume').value)/100*.38,ctx.currentTime,.10);}
  if(++ticks%120===0)status();
 }
 function cue(type){if(!enabled||!ctx||ctx.state!=='running')return false;const n=Math.floor(ctx.sampleRate*(type==='shot'?.65:.20)),a=ctx.createBuffer(1,n,ctx.sampleRate),v=a.getChannelData(0);for(let i=0;i<n;i++){const t=i/ctx.sampleRate;let noise=(Math.random()*2-1)*Math.exp(-t*(type==='shot'?8:28));const f=type==='shot'?95:type==='school'?230:type==='cafe'?690:460;v[i]=(noise*.26+Math.sin(2*Math.PI*f*t)*Math.exp(-t*20)*.21)*Math.min(1,t/.004);}const s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=a;g.gain.value=Number($('roomFXVolume').value)/100*.45;s.connect(g);g.connect(ctx.destination);s.start();s.onended=()=>{s.disconnect();g.disconnect();};cues++;return true;}
 $('soundtrackToggle').onclick=toggle;
 $('originalScore').onclick=()=>{originalOutdoor(true);if(enabled&&zone==='outdoor')tryOut();status('Original outdoor score selected.');};
 $('roomMusicFile').onchange=()=>{const f=$('roomMusicFile').files[0],which=$('roomMusicZone').value;if(!f)return;custom[which]=f;if(enabled&&zone===which)startRoom(which);status('Local override selected for '+which+'. No upload.');};
 $('roomMusicReset').onclick=()=>{const which=$('roomMusicZone').value;delete custom[which];$('roomMusicFile').value='';if(enabled&&zone===which)startRoom(which);status('Original '+which+' theme restored.');};
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&!document.querySelector('a-scene').is('vr-mode')){if(ctx?.state==='running')ctx.suspend().catch(()=>{});out.pause();}else if(enabled){ctx?.resume().catch(()=>{});if(zone==='outdoor')tryOut();}});
 return {toggle,stop,tick,cue,selectionChanged,allowOutdoor:()=>enabled&&zone==='outdoor',get worldFactor(){return worldDucking},get info(){return {enabled,zone,region,playingRoom,outdoorTime:out.currentTime,outdoorPaused:out.paused,outdoorGain:fade,source:CultureWalk.sourceName,ctx:ctx?.state||'off',cues,custom:Object.keys(custom),worldDucking,roomScore:!!score,roomBed:!!bed,lastError}}};
})();
