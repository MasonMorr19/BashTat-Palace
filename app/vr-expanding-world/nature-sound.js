/* Original local nature simulation from the first VR version (V14): wind, water, birds and footsteps. No recordings, no network. */
window.NatureSound=(()=>{
 'use strict';
 let ctx=null,master=null,wind=null,water=null,timer=0,on=false,scenery={water:false,night:false},lastStep=0,previous=null;
 function noise(seconds,loop=true){
  const b=ctx.createBuffer(1,Math.floor(ctx.sampleRate*seconds),ctx.sampleRate),d=b.getChannelData(0);let last=0;
  for(let i=0;i<d.length;i++){last=.94*last+.06*(Math.random()*2-1);d[i]=last*3}
  const src=ctx.createBufferSource();src.buffer=b;src.loop=loop;return src;
 }
 function layer(hz){
  const src=noise(4),filter=ctx.createBiquadFilter(),vol=ctx.createGain(),pan=ctx.createStereoPanner();
  filter.type='lowpass';filter.frequency.value=hz;vol.gain.value=0;src.connect(filter).connect(vol).connect(pan).connect(master);src.start();return {vol,pan};
 }
 function mix(){
  if(!ctx)return;const t=ctx.currentTime,level=Number(document.getElementById('volume').value)/100;
  master.gain.setTargetAtTime(on&&!document.hidden?level*.78:0,t,.12);
  wind.vol.gain.setTargetAtTime(scenery.night?.075:.13,t,.8);water.vol.gain.setTargetAtTime(scenery.water?.18:0,t,.8);
 }
 function chirp(){
  if(!on||document.hidden||scenery.night)return;
  const t=ctx.currentTime+.02,pan=ctx.createStereoPanner(),v=ctx.createGain();v.gain.value=.11;pan.pan.value=Math.random()*1.5-.75;v.connect(pan).connect(master);
  for(let i=0;i<2+(Math.random()<.35?1:0);i++){
   const a=t+i*.16,osc=ctx.createOscillator(),gain=ctx.createGain(),base=1800+Math.random()*900;
   osc.frequency.setValueAtTime(base,a);osc.frequency.exponentialRampToValueAtTime(base*1.42,a+.035);osc.frequency.exponentialRampToValueAtTime(base*.83,a+.105);
   gain.gain.setValueAtTime(.0001,a);gain.gain.exponentialRampToValueAtTime(.22,a+.025);gain.gain.exponentialRampToValueAtTime(.0001,a+.12);
   osc.connect(gain).connect(v);osc.start(a);osc.stop(a+.13);
  }
  setTimeout(()=>{v.disconnect();pan.disconnect()},1000);
 }
 function schedule(){clearTimeout(timer);if(on)timer=setTimeout(()=>{chirp();schedule()},3000+Math.random()*6500)}
 async function start(){
  if(!ctx){ctx=new(window.AudioContext||window.webkitAudioContext)();master=ctx.createGain();master.gain.value=0;master.connect(ctx.destination);wind=layer(420);water=layer(850)}
  await ctx.resume();on=true;mix();schedule();chirp();
 }
 function stop(){on=false;clearTimeout(timer);mix()}
 function footstep(){
  const t=ctx.currentTime,src=noise(.16,false),f=ctx.createBiquadFilter(),g=ctx.createGain();f.type='lowpass';f.frequency.value=310;
  g.gain.setValueAtTime(.001,t);g.gain.exponentialRampToValueAtTime(.16,t+.022);g.gain.exponentialRampToValueAtTime(.001,t+.15);src.connect(f).connect(g).connect(master);src.start(t);src.stop(t+.17);
 }
 // x and z are the walker's place inside the room.
 function walk(x,z){
  if(!on)return;const now=performance.now();water.pan.pan.setTargetAtTime(Math.max(-.65,Math.min(.65,-x/8)),ctx.currentTime,.25);
  if(!previous){previous=[x,z];return}
  const d=Math.hypot(x-previous[0],z-previous[1]);if(d>2)previous=[x,z];else if(d>.55&&now-lastStep>450){footstep();lastStep=now;previous=[x,z]}
 }
 document.addEventListener('visibilitychange',mix);document.getElementById('volume').addEventListener('input',mix);
 window.addEventListener('pagehide',()=>{stop();ctx?.close();ctx=null});
 return {start,stop,walk,scene(s){scenery=s;previous=null;mix()},get on(){return on}};
})();
