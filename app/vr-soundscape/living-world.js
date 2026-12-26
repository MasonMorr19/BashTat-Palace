/* Original local nature simulation; no recordings, music, network, or microphone. */
(() => {
'use strict';
let ctx, master, wind, water, waterPan, timer, on=false, current={station:'',language:''}, phase=0, lastStep=0, previous=null, statusPanel=null, presetPanel=null, preset="nature";
const $ = id => document.getElementById(id);
const watery = () => /evening|waterfront|riverside|pasig/.test(current.station) || phase===0 || phase===6 || (current.language==='explore' && phase===3);
const night = () => current.station==='moonlit-riverside';
function noise(seconds){
 const b=ctx.createBuffer(1, Math.floor(ctx.sampleRate*seconds), ctx.sampleRate);
 const d=b.getChannelData(0); let last=0;
 for(let i=0;i<d.length;i++){last=.94*last+.06*(Math.random()*2-1);d[i]=last*3;}
 const src=ctx.createBufferSource();src.buffer=b;src.loop=true;return src;
}
function layer(hz, gain, spatial){
 const src=noise(4), filter=ctx.createBiquadFilter(), vol=ctx.createGain();
 filter.type='lowpass';filter.frequency.value=hz;vol.gain.value=gain;
 src.connect(filter).connect(vol);
 let panner;
 if(spatial&&ctx.createStereoPanner){panner=ctx.createStereoPanner();vol.connect(panner).connect(master);}
 else vol.connect(master);
 src.start();return {vol,filter,panner};
}
function label(){
 const label=on?'Nature sounds on':'Nature sounds off'; const chosen=AmbientEffects.names[preset]; if(presetPanel)presetPanel.draw('Soundscape',[chosen,'Select for next']);
 if($('natureSound')) $('natureSound').textContent=on?'Mute nature sounds':'Enable nature sounds';
 if($('natureStatus')) $('natureStatus').textContent=label+' · '+chosen+' (original generated ambience)';
 if(statusPanel) statusPanel.draw('Nature sounds',[label,'Select to toggle']);
}
function updateMix(){
 AmbientEffects.setPreset(preset); if(!ctx)return;
 const t=ctx.currentTime, enabled=on&&current.language!=='music'&&!document.hidden;
 master.gain.setTargetAtTime(enabled?Number($('natureVolume')?.value||35)/100*.78:0,t,.12); AmbientEffects.mix(preset,enabled);
 wind.vol.gain.setTargetAtTime(preset==='nature'?(night()?.075:.13):0,t,.8);
 water.vol.gain.setTargetAtTime(preset==='nature'&&watery()?.18:0,t,.8);
}
function chirp(){
 if(!ctx||!on||document.hidden||current.language==='music'||night()||preset!=='nature')return;
 const t=ctx.currentTime+.02, pan=ctx.createStereoPanner?.(), v=ctx.createGain();
 v.gain.value=.11;
 if(pan){pan.pan.value=Math.random()*1.5-.75;v.connect(pan).connect(master);}else v.connect(master);
 for(let i=0;i<2+(Math.random()<.35?1:0);i++){
 const a=t+i*.16, osc=ctx.createOscillator(), gain=ctx.createGain();
 const base=1800+Math.random()*900;
 osc.type='sine';osc.frequency.setValueAtTime(base,a);osc.frequency.exponentialRampToValueAtTime(base*1.42,a+.035);osc.frequency.exponentialRampToValueAtTime(base*.83,a+.105);
 gain.gain.setValueAtTime(.0001,a);gain.gain.exponentialRampToValueAtTime(.22,a+.025);gain.gain.exponentialRampToValueAtTime(.0001,a+.12);
 osc.connect(gain).connect(v);osc.start(a);osc.stop(a+.13);
 }
 setTimeout(()=>{v.disconnect();pan?.disconnect()},1000);
}
function schedule(){clearTimeout(timer); if(on)timer=setTimeout(()=>{chirp();schedule()},3000+Math.random()*6500);}
async function toggle(){
 if(on){on=false;clearTimeout(timer);updateMix();label();return;}
 try {
  if(!ctx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)throw Error('Web Audio unavailable');ctx=new AC();master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);wind=layer(420,.13,false);water=layer(850,.18,true);waterPan=water.panner;AmbientEffects.init(ctx,master);}
  await ctx.resume();if(ctx.state!=='running')throw Error('Sound is suspended; use the Enable button again.');
  on=true;updateMix();schedule();label();chirp();
 }catch(e){on=false;label();if($('natureStatus'))$('natureStatus').textContent='Sound could not start: '+e.message;}
}
function footstep(){
 if(!on||!ctx||current.language==='music'||document.hidden||preset==='quiet')return;
 const t=ctx.currentTime, src=noise(.16), f=ctx.createBiquadFilter(), g=ctx.createGain();
 src.loop=false;f.type='lowpass';f.frequency.value=310;g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(.16,t+.022);g.gain.exponentialRampToValueAtTime(.001,t+.15);
 src.connect(f).connect(g).connect(master);src.start(t);src.stop(t+.17);
}
AFRAME.registerComponent('living-sky',{
 init(){
  this.elapsed=0;this.clouds=[];this.birds=[];this.timeLast=0;
  this.root=new THREE.Group(); this.el.setObject3D('mesh',this.root);
  const canvas=document.createElement('canvas');canvas.width=256;canvas.height=128;const c=canvas.getContext('2d');
  for(const [x,y,r] of [[60,74,44],[100,58,53],[146,66,48],[188,79,36],[116,88,49]]){
   const g=c.createRadialGradient(x,y,4,x,y,r);g.addColorStop(0,'rgba(255,250,239,0.88)');g.addColorStop(.45,'rgba(245,243,237,0.62)');g.addColorStop(1,'rgba(220,225,232,0)');c.fillStyle=g;c.fillRect(0,0,256,128);
  }
  this.tex=new THREE.CanvasTexture(canvas);this.tex.colorSpace=THREE.SRGBColorSpace;
  this.cloudMat=new THREE.SpriteMaterial({map:this.tex,transparent:true,opacity:night()?.20:.72,depthWrite:false,fog:true,color:night()?0x6382a8:0xffffff});
  const count=night()?4:7;
  for(let i=0;i<count;i++){const s=new THREE.Sprite(this.cloudMat);s.scale.set(9+i%3*2.6,3+i%3*.72,1);this.root.add(s);this.clouds.push(s);}
  if(!night()){
   const geom=new THREE.BufferGeometry();geom.setAttribute('position',new THREE.Float32BufferAttribute([0,0,0,.36,.02,.08,.60,0,.25, 0,0,0,.60,0,.25,.20,0,.28],3));geom.computeVertexNormals();
   this.wingGeometry=geom;this.birdMat=new THREE.MeshBasicMaterial({color:0x344551,side:THREE.DoubleSide,fog:true});
   for(let i=0;i<5;i++){const b=new THREE.Group(),l=new THREE.Mesh(geom,this.birdMat),r=new THREE.Mesh(geom,this.birdMat);l.scale.x=-1;b.add(l,r);this.root.add(b);this.birds.push({b,l,r});}
  }
  this.effects=AmbientEffects.mesh(this.root); this.paint();
 },
 paint(){
  const t=this.elapsed; this.effects?.paint(t);
  this.clouds.forEach((s,i)=>{const a=i*2.39996+t*(.0027+i%3*.0007);s.position.set(Math.cos(a)*(29+i%3*6),9+i%4*2.6,Math.sin(a)*(29+i%3*6));});
  this.birds.forEach(({b,l,r},i)=>{const a=t*.075+i*.10;const radius=15+i*.65;b.position.set(Math.cos(a)*radius,6.8+i*.34+Math.sin(a*2+i)*.25,Math.sin(a)*radius-3);b.rotation.y=-a+Math.PI; const flap=Math.sin(t*4.5+i*.65)*.45;l.rotation.z=-flap;r.rotation.z=flap;});
 },
 tick(t,dt){
  if(typeof motionOn!=='undefined'&&motionOn){this.elapsed+=Math.min(dt||0,100)/1000;this.paint();}else this.effects?.paint(this.elapsed);
  AmbientEffects.tick(t); if(on&&ctx&&t-this.timeLast>180){this.timeLast=t;const rig=document.getElementById('rig')?.object3D?.position;if(rig){const d=previous?rig.distanceTo(previous):0;if(waterPan)waterPan.pan.setTargetAtTime(Math.max(-.65,Math.min(.65,-rig.x/8)),ctx.currentTime,.25);if(preset==='nature'&&watery())water.vol.gain.setTargetAtTime(Math.min(.26,.07+Math.max(0,9-rig.z)*.013),ctx.currentTime,.5);if(d>.07&&d<.55&&t-lastStep>620){footstep();lastStep=t;}previous=rig.clone();}}
 },
 remove(){this.effects?.dispose();this.el.removeObject3D('mesh');this.tex.dispose();this.cloudMat.dispose();this.wingGeometry?.dispose();this.birdMat?.dispose();}
});
function choose(x){preset=AmbientEffects.names[x]?x:'nature';if($('soundscapePreset'))$('soundscapePreset').value=preset;updateMix();label();} window.LivingWorld={
 scene(data,s){current=data;phase=s;previous=null;statusPanel=null;presetPanel=null;updateMix();},
 mount(parent,panelFactory){const el=document.createElement('a-entity');el.setAttribute('living-sky','');el.id='livingSky';parent.appendChild(el);statusPanel=panelFactory(-1.75,1.18,5.9,1.85,.74,'Nature sounds',[on?'Nature sounds on':'Nature sounds off','Select to toggle'],toggle,165);presetPanel=panelFactory(3.7,3.0,-3.5,2.5,.75,'Soundscape',[AmbientEffects.names[preset],'Select for next'],()=>choose(AmbientEffects.next(preset)),-31);}
};
document.addEventListener('DOMContentLoaded',()=>{if($('natureSound'))$('natureSound').onclick=toggle;if($('natureVolume'))$('natureVolume').oninput=updateMix;if($('soundscapePreset'))$('soundscapePreset').onchange=e=>choose(e.target.value);document.addEventListener('visibilitychange',updateMix);label();});
window.addEventListener('pagehide',()=>{on=false;clearTimeout(timer);updateMix();ctx?.close();});
})();