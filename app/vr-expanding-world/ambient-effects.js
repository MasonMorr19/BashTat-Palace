/* Original procedural ambience; no speech recordings or music. */
(() => {
 let audio, output, preset='nature', active=false, layers={}, tickAt=0, visual;
 const names={nature:'Nature',rain:'Rain shower',wind:'Windy overlook',bus:'Passing city bus',city:'Busy city street',quiet:'Quiet'};
 const choices=Object.keys(names);
 function rawNoise(sec){const b=audio.createBuffer(1,Math.floor(audio.sampleRate*sec),audio.sampleRate),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;const n=audio.createBufferSource();n.buffer=b;n.loop=true;return n}
 function noiseLayer(type,hz,q=0.7){const n=rawNoise(3.7),f=audio.createBiquadFilter(),v=audio.createGain(),pan=audio.createStereoPanner?.(); f.type=type;f.frequency.value=hz;f.Q.value=q;v.gain.value=0;n.connect(f).connect(v);if(pan)v.connect(pan).connect(output);else v.connect(output);n.start();return {v,pan,f}}
 function init(a,o){audio=a;output=o;layers.rain=noiseLayer('highpass',1800);layers.rainRoof=noiseLayer('bandpass',510,.75);layers.gust=noiseLayer('lowpass',440);layers.crowd=noiseLayer('bandpass',850,.65);layers.traffic=noiseLayer('lowpass',170);layers.brake=noiseLayer('highpass',2300);
  const osc=audio.createOscillator(),f=audio.createBiquadFilter(),v=audio.createGain(),pan=audio.createStereoPanner?.();osc.type='sawtooth';osc.frequency.value=57;f.type='lowpass';f.frequency.value=195;v.gain.value=0;osc.connect(f).connect(v);if(pan)v.connect(pan).connect(output);else v.connect(output);osc.start();layers.motor={v,pan,osc};
 }
 function val(k,g,pan){const l=layers[k];if(!l)return;l.v.gain.setTargetAtTime(g,audio.currentTime,.22);if(l.pan&&pan!==undefined)l.pan.pan.setTargetAtTime(pan,audio.currentTime,.22);}
 function mix(which,isOn){preset=which;active=isOn;if(!audio)return;
  val('rain',active&&preset==='rain'?.105:0);val('rainRoof',active&&preset==='rain'?.22:0);
  val('gust',active&&preset==='wind'?.45:active&&preset==='rain'?.10:0);val('crowd',active&&preset==='city'?.24:0);
  val('traffic',active&&(preset==='city'||preset==='bus')?.18:0);val('brake',0);val('motor',0);
 }
 function tick(t){if(!audio||!active||t-tickAt<150)return;tickAt=t;const sec=t/1000;
  if(preset==='wind')val('gust',.26+.19*(.5+.5*Math.sin(sec*.6))+.11*(.5+.5*Math.sin(sec*.13)));
  if(preset==='rain'){val('rainRoof',.16+.08*(.5+.5*Math.sin(sec*.7)));}
  if(preset==='city'||preset==='bus'){const progress=(sec%16)/16,x=progress*2-1,near=Math.exp(-x*x*4);val('traffic',.12+.13*near,x*.85);val('motor',(preset==='bus'?.18:.085)*near,x*.9);layers.motor.osc.frequency.setTargetAtTime(53+12*(1-progress),audio.currentTime,.4);val('brake',progress>.48&&progress<.58?.038:0,x*.75);if(preset==='city')val('crowd',.16+.06*Math.sin(sec*.9)+.035*Math.sin(sec*2.3),.18*Math.sin(sec*.2));}
 }
 function mesh(parent){
  const root=new THREE.Group();parent.add(root);
  const n=118, arr=new Float32Array(n*6),coords=[];
  for(let i=0;i<n;i++)coords.push([((i*73)%101)/101*27-13.5,((i*31)%97)/97*10,((i*47)%89)/89*24-13]);
  const geom=new THREE.BufferGeometry();geom.setAttribute('position',new THREE.BufferAttribute(arr,3));const mat=new THREE.LineBasicMaterial({color:0xc8e0ec,transparent:true,opacity:.36});const rain=new THREE.LineSegments(geom,mat);rain.frustumCulled=false;root.add(rain);
  const bus=new THREE.Group(), assets=[];function box(w,h,d,x,y,z,color){const g=new THREE.BoxGeometry(w,h,d),m=new THREE.MeshStandardMaterial({color});const obj=new THREE.Mesh(g,m);obj.position.set(x,y,z);bus.add(obj);assets.push(g,m);}
  box(4.7,1.4,1.6,0,1.08,0,0xc49449);box(4.6,.65,1.61,0,1.98,0,0x244851);box(4.7,.15,1.65,0,2.37,0,0xc6cfba);
  for(const x of [-1.55,1.55])for(const z of [-.72,.72])box(.60,.60,.18,x,.4,z,0x26343c);
  for(const x of [-1.5,-.5,.5,1.5])box(.04,.65,1.64,x,1.98,0,0xe2cda8);root.add(bus);
  return {paint(t){rain.visible=preset==='rain'&&window.SeasonWorld?.info?.mode!=='monsoon';bus.visible=false; if(rain.visible){coords.forEach(([x,y,z],i)=>{const h=(y+10-(t*5)%10)%10;arr.set([x,h,z,x-.14,h-.43,z+.07],i*6)});geom.attributes.position.needsUpdate=true;}if(bus.visible){const x=(t%16)/16*43-21.5;bus.position.set(x,0,-14.5);}},dispose(){parent.remove(root);geom.dispose();mat.dispose();assets.forEach(a=>a.dispose())}};
 }
 window.AmbientEffects={names,choices,init,mix,tick,mesh,setPreset(x){preset=names[x]?x:'nature';},next(x){return choices[(choices.indexOf(x)+1)%choices.length];}};
})();