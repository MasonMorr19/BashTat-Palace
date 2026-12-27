'use strict';
window.SeasonWorld=(()=>{
 const T=THREE,$=id=>document.getElementById(id);
 const options={ufa:[['winter','Snowy winter'],['spring','Spring thaw'],['summer','Summer green'],['autumn','Autumn color']],kazan:[['autumn','Autumn color'],['winter','Snowy winter'],['spring','Spring thaw'],['summer','Summer green']],tahanan:[['monsoon','Tropical rain'],['dry','Dry tropical day']]};
 const moods={winter:{label:'Snowy winter',effect:'snow',sound:'wind'},spring:{label:'Spring thaw',effect:'none',sound:'city'},summer:{label:'Summer green',effect:'none',sound:'city'},autumn:{label:'Golden autumn',effect:'leaves',sound:'wind'},monsoon:{label:'Tropical rain',effect:'rain',sound:'rain'},dry:{label:'Dry tropical day',effect:'none',sound:'city'}};
 let root=null,particles=null,lines=null,assets=[],city='ufa',mode='winter',elapsed=0,points=[],last=0;
 function clear(){root?.removeFromParent();root=null;particles=null;lines=null;assets.forEach(a=>a.dispose());assets=[];points=[];last=0}
 function set(m){if(!options[city].some(x=>x[0]===m))return false;mode=m;$('seasonMode').value=m;try{localStorage.setItem('palace-season-'+city,m)}catch{}
  StreetDetail.setSeason(m);RoadNetwork.setSeason(m);Neighborhood.setSeason(m);if(particles){particles.material.color.set(m==='autumn'?'#d8a04c':'#f1f5ff');particles.material.size=m==='autumn'?.093:.055;particles.material.opacity=m==='autumn'?.72:.80}
  if($('seasonSound').checked){const select=$('preset');select.value=moods[m].sound;select.dispatchEvent(new Event('change'))}
  $('seasonInfo').textContent=moods[m].label+' · '+(m==='monsoon'?'Darker wet roads and local rain':m==='winter'?'Snow-covered grass and soft snowfall':m==='autumn'?'Warm foliage and drifting leaves':m==='spring'?'Pale green and thawing ground':'Green foliage and open skies')+' · illustrative seasonal setting, not live weather';
  return true
 }
 function build({world,city:k}){
  clear();city=k;root=new T.Group();root.name='Seasonal atmosphere';world.object3D.add(root);
  let seed=2017;const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647};
  let pa=new Float32Array(360*3),li=new Float32Array(360*6);
  for(let i=0;i<360;i++){let q=[rand()*20-10,rand()*7.4+.15,rand()*20-10,.68+rand()*.64,rand()*6.28];points.push(q);pa.set(q.slice(0,3),i*3)}
  let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pa,3));let mat=new T.PointsMaterial({color:'#eaf5ff',size:.055,transparent:true,opacity:.8,depthWrite:false,sizeAttenuation:true});particles=new T.Points(g,mat);particles.frustumCulled=false;root.add(particles);assets.push(g,mat);
  let h=new T.BufferGeometry();h.setAttribute('position',new T.BufferAttribute(li,3));let lm=new T.LineBasicMaterial({color:'#c4dae1',transparent:true,opacity:.36,depthWrite:false});lines=new T.LineSegments(h,lm);lines.frustumCulled=false;root.add(lines);assets.push(h,lm);
  let select=$('seasonMode');select.replaceChildren();for(const [key,name] of options[city]){let o=document.createElement('option');o.value=key;o.textContent=name;select.append(o)}
  let choice=options[city][0][0];try{let s=localStorage.getItem('palace-season-'+city);if(options[city].some(x=>x[0]===s))choice=s}catch{}
  select.onchange=()=>set(select.value);$('seasonSound').onchange=()=>{if($('seasonSound').checked)set(mode)};set(choice);tick(0,{x:0,z:0},false);
 }
 function cycle(){let a=options[city].map(x=>x[0]);return set(a[(a.indexOf(mode)+1)%a.length])}
 function tick(dt,p,motion){if(!root)return;if(motion)elapsed+=dt;let effect=moods[mode].effect,inside=Venues.inside||CityBlock.inside||InteriorWorld.info?.inside,show=$('seasonParticles').checked&&!inside;
  // Existing manual rain effects take precedence, avoiding double rain.
  particles.visible=show&&(effect==='snow'||effect==='leaves');lines.visible=show&&effect==='rain'&&SensoryTrail.info.weather!=='Rain';
  root.position.set(p.x,0,p.z);let now=performance.now();if(!motion||now-last<46)return;last=now;if(!particles.visible&&!lines.visible)return;
  const a=particles.geometry.attributes.position.array,b=lines.geometry.attributes.position.array,leaves=effect==='leaves';
  for(let i=0;i<points.length;i++){let [x,y,z,s,ph]=points[i],h=7.4-((7.4-y+elapsed*s*(effect==='rain'?5:leaves?.80:.53))%7.4),drift=Math.sin(elapsed*.43+ph)*(leaves?.7:.31);
   if(particles.visible){a.set([x+drift,h,z+Math.cos(elapsed*.3+ph)*.20],i*3);}
   else if(lines.visible){b.set([x+drift,h,z,x+drift-.15,h-.52,z+.09],i*6)}
  }
  if(particles.visible)particles.geometry.attributes.position.needsUpdate=true;if(lines.visible)lines.geometry.attributes.position.needsUpdate=true;
 }
 return {build,clear,set,cycle,tick,get info(){return {city,mode,effect:moods[mode].effect,particles:!!particles?.visible,rain:!!lines?.visible}}}
})();
