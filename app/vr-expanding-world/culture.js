'use strict';
window.CultureWalk=(()=>{
 const $=id=>document.getElementById(id),audio=$('musicTrack'),status=$('musicStatus');
 let blob=null,name='',source='',sourceKind='',npc=null,wave=null,guideCard=null,lesson=0,panel=null,queuePanel=null,musicPlaying=false,plazaAt=null,queue=[],queueIndex=-1,libraryEntries=[];
 const phrases=[['Хәйерле көн!','Good day!','Select for the next phrase'],['Һаумыһығыҙ!','Hello! (polite)','Select for the next phrase'],['Рәхмәт!','Thank you!','Select for the next phrase'],['Һау булығыҙ!','Goodbye! (polite)','Select to repeat']];
 function lines(){return [name?name.slice(0,42):'Choose a track before VR',audio.paused?'Select to play':'Select to pause','Independent of city ambience'];}
 function queueLines(){return [queue.length?'Track '+(queueIndex+1)+' / '+queue.length:'No local playlist',name?name.slice(0,40):'Choose your audio','Select for next track'];}
 function queueSync(){const s=$('musicQueueStatus');s.textContent=queue.length?'Local playlist: '+(queueIndex+1)+' / '+queue.length:'No local playlist selected.';$('musicPrev').disabled=$('musicNext').disabled=!queue.length;if(queuePanel?.e?.isConnected)queuePanel.draw('Local playlist',queueLines());}
 function sync(){queueSync();musicPlaying=!audio.paused;$('musicPlay').textContent=audio.paused?'Play music':'Pause music';if(panel?.e?.isConnected)panel.draw('Music lounge',lines());}
 async function toggle(){if(window.SceneSound)return SceneSound.toggle();if(!source){status.textContent='Choose an audio file or authorized stream before entering VR.';return;}if(!audio.paused){audio.pause();return;}try{await audio.play();status.textContent='Playing: '+name;}catch(e){status.textContent='Playback unavailable: '+e.message;}sync();}
 function choose(url,title,type){audio.pause();audio.removeAttribute('src');audio.load();if(blob){URL.revokeObjectURL(blob);blob=null;}source=url;name=title;sourceKind=type;audio.loop=type==='original';if(type==='file')blob=url;audio.src=url;status.textContent='Ready: '+name;sync();if(type!=='original')window.SceneSound?.selectionChanged();}
 $('musicPlay').onclick=toggle;
 $('musicStop').onclick=()=>{window.SceneSound?.stop();audio.pause();if(Number.isFinite(audio.duration))audio.currentTime=0;status.textContent=source?'Stopped: '+name:'No track selected';sync();};
 $('musicVolume').oninput=()=>{if(!window.SceneSound)audio.volume=Number($('musicVolume').value)/100;};
 audio.volume=.35;audio.addEventListener('play',sync);audio.addEventListener('pause',sync);audio.addEventListener('ended',()=>{sync();if($('musicAuto').checked&&queueIndex>=0&&queueIndex+1<queue.length)selectQueue(queueIndex+1,true)});
 audio.addEventListener('error',()=>{if(source)status.textContent='This track or stream could not be played by this browser.';sync();});
 function setQueue(items){queue=items;queueIndex=items.length?0:-1;const sel=$('musicQueue');sel.replaceChildren(new Option(items.length?'Choose track':'No tracks queued',''));items.forEach((v,i)=>sel.add(new Option(v.name,String(i))));if(items.length)selectQueue(0,false);else queueSync();}
 async function selectQueue(i,play){if(i<0||i>=queue.length)return false;queueIndex=i;const v=queue[i];$('musicQueue').value=String(i);choose(v.file?URL.createObjectURL(v.file):v.url,v.name,v.file?'file':'library');if(play&&(!window.SceneSound||SceneSound.allowOutdoor())){try{await audio.play()}catch(e){status.textContent='Playback unavailable: '+e.message;}}queueSync();return true;}
 function advance(d=1){if(!queue.length){status.textContent='Choose your own audio files first.';return false;}return selectQueue((queueIndex+d+queue.length)%queue.length,true);}
 $('musicQueue').onchange=()=>{const i=$('musicQueue').value;if(i!=='')selectQueue(Number(i),!audio.paused);};
 $('musicNext').onclick=()=>advance(1);$('musicPrev').onclick=()=>advance(-1);
 $('musicUseFolder').onclick=()=>{if(libraryEntries.length)setQueue(libraryEntries.map(v=>({name:v.name,url:v.url})));else status.textContent='No audio recordings in laptop music folder.';};
 $('musicFile').onchange=()=>{const fs=[...$('musicFile').files];if(fs.length)setQueue(fs.map(f=>({name:f.name,file:f})));};

 $('musicLoad').onclick=()=>{try{const u=new URL($('musicStream').value.trim());if(u.protocol!=='https:'||u.username||u.password)throw Error('Use an authorized HTTPS audio URL.');setQueue([]);choose(u.href,u.hostname,'stream');}catch(e){status.textContent=e.message;}};
 async function refresh(){try{let r=await fetch('/api/music',{cache:'no-store'});if(!r.ok)throw Error('Local library unavailable');let entries=await r.json();libraryEntries=entries;const select=$('musicLibrary'),selected=select.value;select.replaceChildren(new Option(entries.length?'Choose laptop audio':'No files in laptop music folder',''));for(let item of entries)select.add(new Option(item.name,item.url));select.value=selected; }catch(e){status.textContent='Laptop music library needs the local V19 server. Local file selection still works.';}}
 $('musicRefresh').onclick=refresh;$('musicLibrary').onchange=()=>{const s=$('musicLibrary');if(s.value){setQueue(libraryEntries.map(v=>({name:v.name,url:v.url})));const i=queue.findIndex(v=>v.url===s.value);if(i>=0)selectQueue(i,false);}};
 queueSync();refresh();window.addEventListener('pagehide',()=>{audio.pause();if(blob)URL.revokeObjectURL(blob);});
 function build({entity,card,canMove,built,world,data}){
  const a=data.landmarks[0],p=a.point,dx=a.look[0]-a.spawn[0],dz=a.look[1]-a.spawn[1],l=Math.hypot(dx,dz),ux=dx/l,uz=dz/l,nx=-uz,nz=ux;
  let spot=null;for(const side of [-3.6,3.6,-4.5,4.5,-2.4,2.4]){const x=p[0]+nx*side-ux*1.2,z=p[1]+nz*side-uz*1.2;if(canMove(x,z)&&canMove(x+.55,z)&&canMove(x-.55,z)){spot={x,y:0,z};break;}}
  if(!spot)return;plazaAt=spot;
  const e=entity('a-entity',{id:'aygulGuide',position:spot});npc=new THREE.Group();
  const m=(color)=>{let o=MapSynthMaterials.enabled&&['#16736c','#312c39','#f5e5c8'].includes(color)?MapSynthMaterials.make('cloth_neutral',{color,repeat:[4,4],strength:.25}):new THREE.MeshStandardMaterial({color,roughness:.83});built.push(o);return o;};
  const skin=m('#c99573'),hair=m('#342320'),coat=m('#16736c'),trim=m('#e2b46b'),cream=m('#f5e5c8'),dark=m('#312c39'),boot=m('#3e3034'),white=m('#fff7e9'),eye=m('#392622'),rose=m('#ad655e'),wood=m('#835634'),leaf=m('#65834c'),flower=m('#d9a1bc');
  function shape(geo,mat,x,y,z,sx=1,sy=1,sz=1,parent=npc){let v=new THREE.Mesh(geo,mat);built.push(geo);v.position.set(x,y,z);v.scale.set(sx,sy,sz);parent.add(v);return v;}
  const ball=(mat,x,y,z,sx,sy,sz,parent=npc)=>shape(new THREE.SphereGeometry(1,16,10),mat,x,y,z,sx,sy,sz,parent);
  const box=(mat,x,y,z,sx,sy,sz,parent=npc)=>shape(new THREE.BoxGeometry(1,1,1),mat,x,y,z,sx,sy,sz,parent);
  const cyl=(mat,x,y,z,top,bottom,height,parent=npc)=>shape(new THREE.CylinderGeometry(top,bottom,height,14),mat,x,y,z,1,1,1,parent);
  // Original stylized adult, imagined local guide in modern winter layers.
  for(const x of [-.11,.11]){box(dark,x,.37,0,.16,.61,.18);box(boot,x,.09,.035,.19,.17,.3);}
  cyl(coat,0,.89,0,.19,.31,.62);ball(coat,0,1.22,0,.26,.33,.145);box(trim,0,1.03,.145,.024,.65,.02);
  for(let i=0;i<5;i++)ball(trim,0,1.39-i*.11,.155,.023,.023,.022);
  cyl(skin,0,1.46,0,.07,.075,.16);ball(skin,0,1.62,.03,.126,.166,.122);ball(hair,0,1.67,-.028,.139,.15,.125);
  ball(hair,-.107,1.48,-.038,.043,.18,.045);ball(hair,.107,1.48,-.038,.043,.18,.045);
  for(const x of [-.047,.047]){ball(white,x,1.64,.139,.028,.014,.01);ball(eye,x,1.64,.148,.012,.012,.005);const b=box(hair,x,1.671,.136,.042,.008,.008);b.rotation.z=x<0?.08:-.08;}
  ball(skin,0,1.606,.15,.02,.028,.022);ball(rose,0,1.568,.138,.037,.009,.006);
  const scarf=shape(new THREE.TorusGeometry(.108,.033,8,24),cream,0,1.453,.007,1,1,1);scarf.rotation.x=Math.PI/2;box(cream,.064,1.26,.157,.13,.28,.038);
  for(const side of [-1,1]){let arm=new THREE.Group();arm.position.set(side*.225,1.365,0);npc.add(arm);
   let sleeve=cyl(coat,0,-.16,0,.088,.066,.33,arm);cyl(trim,0,-.33,0,.068,.064,.055,arm);ball(skin,0,-.40,0,.065,.092,.05,arm);
   arm.rotation.z=side*.14;if(side===1)wave=arm;}
  const attire=NPCWardrobe.record('ufa-aygul',{...NPCWardrobe.profile('ufa','Heritage guide',4,'woman','guide'),label:'Heritage-inspired teal coat and selter accents'});box(rose,0,1.14,.177,.205,.34,.055);for(let j=0;j<3;j++)for(let k=0;k<3;k++)ball(trim,(k-1)*.063,1.24-j*.080,.215,.023,.023,.014);box(trim,0,.78,.206,.22,.045,.028);e.setObject3D('mesh',npc);
  const make=()=>guideCard=card({x:spot.x+nx*1.8,y:1.95,z:spot.z+nz*1.8},'Aygul | Bashkir guide',phrases[lesson],()=>{lesson=(lesson+1)%phrases.length;guideCard.draw('Aygul | Bashkir guide',phrases[lesson]);},'guideCard');
  make();guideCard.e.setAttribute('scale','0.62 0.62 0.62');
  // Small optional plaza vignette, separate from mapped architecture.
  const decor=entity('a-entity',{id:'culturalTeaCorner',position:{x:spot.x+nx*1.5,y:0,z:spot.z+nz*1.5}});
  const group=new THREE.Group();decor.setObject3D('mesh',group);
  box(wood,0,.39,0,1.1,.08,.37,group);for(const x of [-.45,.45])box(dark,x,.19,0,.08,.38,.25,group);
  for(let i=0;i<3;i++){box(wood,0,.55+i*.1,-.17,1.1,.065,.055,group);}
  for(const x of [-.82,.82]){cyl(wood,x,.18,-.05,.19,.13,.36,group);ball(leaf,x,.49,-.05,.23,.27,.23,group);for(let j=0;j<5;j++){let t=j*1.25;ball(flower,x+Math.cos(t)*.14,.64,-.05+Math.sin(t)*.14,.045,.06,.045,group);}}
 }
 function tick(time,head,motion){if(!npc||!plazaAt)return;let d=Math.hypot(head.x-plazaAt.x,head.z-plazaAt.z);if(d<20)npc.rotation.y=Math.atan2(head.x-plazaAt.x,head.z-plazaAt.z);if(wave)wave.rotation.z=motion&&d<8?-.68-.15*Math.sin(time*3.1):.14;}
 function clear(){npc=null;wave=null;guideCard=null;panel=null;plazaAt=null;}
 return {build,tick,clear,toggle,lines,advance,queueLines,get sourceKind(){return sourceKind},get sourceURL(){return source},get sourceName(){return name},useOriginal(url,title,force=false){if(sourceKind&&sourceKind!=='original'&&!force)return false;if(source!==url){setQueue([]);choose(url,title,'original');}return true;},get queuePanel(){return queuePanel},set queuePanel(v){queuePanel=v},get queueInfo(){return {length:queue.length,index:queueIndex,name,playing:!audio.paused}},get panel(){return panel},set panel(p){panel=p;},get musicPlaying(){return musicPlaying},get hasGuide(){return !!npc}};
})();
