'use strict';
(function(root){
 const clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
 const dead=(x,d)=>Math.sign(x)*clamp((Math.abs(x)-d)/(1-d),0,1);
 const defaults={dead:.14,yaw:125,pitch:90,invert:false,snap:false,speed:'normal'};
 function curve(raw,d){let m=Math.hypot(raw[0],raw[1]);if(m<=d)return [0,0];let scale=clamp((m-d)/(1-d),0,1)/m;return [raw[0]*scale,raw[1]*scale]}
 function motion(axes,dt,opt,prior){const [x,y]=curve(axes.slice(0,2),opt.dead),[rx,ry]=curve(axes.slice(2,4),opt.dead);
 const alpha=1-Math.exp(-dt*18);const smooth=(a,b)=>Math.abs(b)<.0001?0:a+(b-a)*alpha;
 return {x:smooth(prior.x,x),y:smooth(prior.y,-y),yaw:smooth(prior.yaw,rx),pitch:smooth(prior.pitch,ry)}}
 function pitchNext(current,axis,dt,opt){return clamp(current-axis*opt.pitch*dt*(opt.invert?-1:1),-80,80)}
 function deviceMode(vr,choice){return vr?'vr':choice==='vr'?'desktop':choice}
 const math={curve,motion,pitchNext,deviceMode,defaults};
 if(typeof module!=='undefined'&&module.exports)module.exports=math;
 if(typeof document==='undefined')return;
 const $=id=>document.getElementById(id),scene=document.querySelector('a-scene');
 let settings={...defaults},mode='ps4',vrSpeed='teleport',state={x:0,y:0,yaw:0,pitch:0},lastMode='',lastStatus='',lastHud=0;
 try{const saved=JSON.parse(localStorage.getItem('palace-controller-v62')||'{}');mode=['ps4','desktop'].includes(saved.mode)?saved.mode:mode;vrSpeed=['teleport','walk','normal','brisk','fast','sprint'].includes(saved.vrSpeed)?saved.vrSpeed:vrSpeed;for(const [k,v] of Object.entries(saved.settings||{})){if(k in defaults&&typeof v===typeof defaults[k])settings[k]=v;}settings.dead=clamp(settings.dead,.05,.35);settings.yaw=clamp(settings.yaw,40,220);settings.pitch=clamp(settings.pitch,30,180);if(!['teleport','walk','normal','brisk','fast','sprint'].includes(settings.speed))settings.speed='normal';}catch{}
 function save(){try{localStorage.setItem('palace-controller-v62',JSON.stringify({mode,vrSpeed,settings}))}catch{}}
 function current(){return deviceMode(scene.is('vr-mode'),mode)}
 function reset(){state={x:0,y:0,yaw:0,pitch:0}}
 function show(){const active=current();$('inputProfile').value=mode;$('profileActive').textContent=active==='vr'?'Quest VR: head tracking and comfort controls':active==='ps4'?'DualShock 4 desktop: smooth two-stick camera':'Keyboard / mouse desktop';$('ps4Settings').hidden=active!=='ps4';$('padReticle').hidden=active!=='ps4';$('padDead').value=settings.dead*100;$('padYaw').value=settings.yaw;$('padPitch').value=settings.pitch;$('padInvert').checked=settings.invert;$('padSnap').checked=settings.snap;
 if(lastMode!==active){$('walkMode').value=active==='vr'?vrSpeed:settings.speed;lastMode=active;reset();}
 if(active==='ps4')$('gamepad').checked=true;else $('gamepad').checked=false;
 }
 function changeMode(value){mode=value;save();show();}
 $('inputProfile').onchange=e=>changeMode(e.target.value);
 for(const [id,key] of [['padDead','dead'],['padYaw','yaw'],['padPitch','pitch']])$(id).oninput=e=>{settings[key]=Number(e.target.value)/(key==='dead'?100:1);save()};
 $('padInvert').onchange=e=>{settings.invert=e.target.checked;save()};
 $('padSnap').onchange=e=>{settings.snap=e.target.checked;save();reset()};
 $('padDefaults').onclick=()=>{settings={...defaults};$('walkMode').value=settings.speed;show();save()};
 $('walkMode').addEventListener('change',()=>rememberSpeed());
 function rememberSpeed(){if(current()==='vr')vrSpeed=$('walkMode').value;else settings.speed=$('walkMode').value;save()}
 function setSpeed(step){const speeds=['walk','normal','brisk','fast','sprint'];$('walkMode').value=speeds[(Math.max(0,speeds.indexOf($('walkMode').value))+step+speeds.length)%speeds.length];rememberSpeed()}
 function lookPitch(axis,dt){const cam=$('camera'),lc=cam.components['look-controls'];if(!lc?.pitchObject)return;let d=lc.pitchObject.rotation.x*180/Math.PI;lc.pitchObject.rotation.x=pitchNext(d,axis,dt,settings)*Math.PI/180;}
 function center(){const lc=$('camera').components['look-controls'];if(lc?.pitchObject)lc.pitchObject.rotation.x=0;reset()}
 function analog(axes,dt){state=motion(axes,dt,settings,state);return state}
 function status(pad,t){if(t-lastHud<250)return;lastHud=t;const a=pad?pad.axes.slice(0,4).map(n=>Number(n).toFixed(2)).join(' / '):'';const msg=pad?(pad.index==='laptop'?'USB bridge: ':'Browser: ')+pad.id+' | axes '+a:'Press a controller button with the app focused. USB bridge is optional.';if(msg!==lastStatus){$('padStatus').textContent=msg;lastStatus=msg}}
 async function audio(){let msg=$('profileAudioStatus');try{const result=await window.StreetWalk?.ensureAmbient();const track=$('ambientTrack');if(track.paused)await track.play();msg.textContent=track.paused?'Audio still paused. Click again with the app focused.':'World audio playing. If silent, check Windows output device (Speakers, not Wireless Controller).';}catch(e){msg.textContent='Audio could not start: '+e.message+' — check volume and output.'}}
 $('profileAudio').onclick=audio;
 $('profileAudioTest').onclick=async()=>{let out=$('profileAudioStatus');try{const ctx=new (window.AudioContext||window.webkitAudioContext)();await ctx.resume();const o=ctx.createOscillator(),g=ctx.createGain();o.frequency.value=440;g.gain.value=.045;o.connect(g);g.connect(ctx.destination);o.start();o.stop(ctx.currentTime+.4);o.onended=()=>ctx.close();out.textContent='Test tone sent. If unheard, check Windows output / Volume mixer (Chrome).'}catch(e){out.textContent=e.message}};
 for(const e of ['enter-vr','exit-vr'])scene.addEventListener(e,()=>{show();reset();if(e==='exit-vr')center()});
 window.PalaceControls={current,get settings(){return {...settings}},analog,lookPitch,center,status,reset,setSpeed,rememberSpeed,math};
 show();
})(typeof window!=='undefined'?window:globalThis);