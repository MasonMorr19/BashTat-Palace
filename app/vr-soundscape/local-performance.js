/* Local-only scene performance indicator. No network or stored telemetry. */
(function(){
'use strict';
const scene=document.querySelector('a-scene'),toggle=document.getElementById('perfToggle'),out=document.getElementById('perfStatus');
if(!scene||!toggle||!out||!window.AFRAME)return;
AFRAME.registerComponent('palace-local-perf',{
 init:function(){this.samples=[];this.elapsed=0;this.panel=null;this.last='';},
 tick:function(_time,dt){
  if(!toggle.checked){this.samples.length=0;this.elapsed=0;if(this.panel)this.panel.setAttribute('visible',false);out.textContent='Performance meter off.';return;}
  if(dt>0&&dt<250){this.samples.push(dt);if(this.samples.length>180)this.samples.shift();}
  this.elapsed+=dt;if(this.elapsed<1000||this.samples.length<4)return;this.elapsed=0;
  const sorted=[...this.samples].sort((a,b)=>a-b),mean=this.samples.reduce((a,b)=>a+b,0)/this.samples.length,p95=sorted[Math.min(sorted.length-1,Math.floor(sorted.length*.95))];
  const r=scene.renderer?.info?.render||{};
  const title='Local render loop: '+Math.round(1000/mean)+' fps';
  const report=title+' | p95 '+p95.toFixed(1)+' ms | '+(r.calls??'?')+' draws | '+(r.triangles??'?')+' triangles';
  out.textContent=report+(scene.is('vr-mode')?' | XR active':' | desktop');
  if(!this.panel){
   this.panel=document.createElement('a-text');this.panel.setAttribute('position','-.52 -.38 -1.35');this.panel.setAttribute('align','left');this.panel.setAttribute('width','1.65');this.panel.setAttribute('color','#f6e6b5');this.panel.setAttribute('visible',false);document.getElementById('camera').appendChild(this.panel);
  }
  this.panel.setAttribute('value',title+'\nP95 '+p95.toFixed(1)+' ms | draws '+(r.calls??'?'));
  this.panel.setAttribute('visible',scene.is('vr-mode'));
 }
});
scene.setAttribute('palace-local-perf','');
})();

