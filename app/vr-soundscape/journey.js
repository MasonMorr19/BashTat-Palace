'use strict';
const $=id=>document.getElementById(id),scene=document.querySelector('a-scene'),world=$('world'),rig=$('rig');
const STAGES=['Eagle','Gate','Path','Heart','Close','Listen','Lookout'];
const route=(language)=>PALACES.map((d,i)=>d.language===language?i:-1).filter(i=>i>=0);
const PALETTES=[
{sky:'#9db9c8',stone:'#d1be99',trim:'#6d9182',floor:'#8d866c',sun:'#ffe2aa',light:'#fff1da'},
{sky:'#b4c8c7',stone:'#d8c8aa',trim:'#417f78',floor:'#a29b7f',sun:'#ffecc2',light:'#fff6dc'},
{sky:'#b9c5b7',stone:'#bda98a',trim:'#4f7069',floor:'#a38a6c',sun:'#fff0c0',light:'#ffecdb'},
{sky:'#c2c8d0',stone:'#f0e0c5',trim:'#309b9d',floor:'#a7a89b',sun:'#fff0be',light:'#fff3df'},
{sky:'#8297a3',stone:'#ad8e70',trim:'#775746',floor:'#786452',sun:'#ffcf80',light:'#ffddac'},
{sky:'#65788d',stone:'#98a399',trim:'#5d7793',floor:'#777f79',sun:'#ffccab',light:'#cedbed'},
{sky:'#c17e77',stone:'#c2a68d',trim:'#5c777e',floor:'#807666',sun:'#ffd18c',light:'#ffd2a5'}
];
let palace=PALACES.findIndex(x=>x.station==='ufa-evening'),stage=0,seen=new Set(),disposed=[],revealed=false,clockStart=0,clockEnd=0,clockPanel=null;
const p=(x,y,z)=>x+' '+y+' '+z;
function make(tag,props,parent=world){const a=document.createElement(tag);Object.entries(props).forEach(([k,v])=>a.setAttribute(k,v));parent.appendChild(a);return a;}
function box(x,y,z,w,h,d,color,parent=world){return make('a-box',{position:p(x,y,z),width:w,height:h,depth:d,color},parent)}
function walkingStone(e,color){e.setAttribute('material','roughness:.95;color:#c9b999');return e}
function cyl(x,y,z,r,h,color,parent=world){return make('a-cylinder',{position:p(x,y,z),radius:r,height:h,color,'segments-radial':16},parent)}
function sphere(x,y,z,r,color,parent=world){return make('a-sphere',{position:p(x,y,z),radius:r,color,'segments-width':16,'segments-height':12},parent)}
function panel(x,y,z,w,h,heading,lines,action,rot=0,large=false){
 const canvas=document.createElement('canvas');canvas.width=1024;canvas.height=512;const ctx=canvas.getContext('2d');const tex=new THREE.CanvasTexture(canvas);tex.colorSpace=THREE.SRGBColorSpace;
 const geo=new THREE.PlaneGeometry(w,h),mat=new THREE.MeshBasicMaterial({map:tex,side:THREE.DoubleSide,toneMapped:false});const mesh=new THREE.Mesh(geo,mat);const ent=make('a-entity',{position:p(x,y,z),rotation:p(0,rot,0)});
 function attach(){if(ent.object3D&&!ent.getObject3D('mesh'))ent.setObject3D('mesh',mesh)}ent.addEventListener('loaded',attach,{once:true});attach();if(action){ent.classList.add('interactable');ent.addEventListener('click',action)}
 function draw(title,text){ctx.fillStyle='#132b39';ctx.fillRect(0,0,1024,512);ctx.strokeStyle='#dfbd7f';ctx.lineWidth=8;ctx.strokeRect(10,10,1004,492);ctx.textAlign='center';ctx.textBaseline='middle';ctx.font=large?'bold 170px Georgia':'bold 53px Georgia';ctx.fillStyle='#f3d49b';ctx.fillText(title,512,large?175:78,950);ctx.font=large?'82px sans-serif':'43px sans-serif';ctx.fillStyle='#fff4dd';text.forEach((s,i)=>ctx.fillText(s,512,(large?345:175)+i*89,950));tex.needsUpdate=true;}draw(heading,lines);disposed.push(tex,geo,mat);return {draw,ent};
}
function floorDisc(x,z,callback){const e=make('a-circle',{position:p(x,.031,z),rotation:'-90 0 0',radius:.48,color:'#d3ad64',class:'interactable',material:'shader:flat; opacity:0.87; transparent:true'});e.addEventListener('click',callback);}
function home(){if(rig.object3D){rig.setAttribute('position','0 0 4');rig.setAttribute('rotation','0 0 0')}if(!scene.is('vr-mode'))$('camera').setAttribute('position','0 1.65 0')}
function arch(x,z,col,trim){cyl(x-1.5,1.9,z,.25,3.8,col);cyl(x+1.5,1.9,z,.25,3.8,col);box(x,3.82,z,3.5,.23,.6,trim);for(const dx of [-1.5,1.5]){cyl(x+dx,.12,z,.42,.24,trim);cyl(x+dx,3.55,z,.38,.24,trim)}}
function trees(t){for(let j=0;j<7;j++){const x=(j%2?1:-1)*(7+Math.floor(j/2)*1.2),z=-6+j*1.28;
 const trunk=cyl(x,1,z,.12,2,'#6d5944');trunk.setAttribute('material','roughness:1;color:#73604b');
 const crown=sphere(x,2.43,z,.87,t);crown.setAttribute('scale','1 .93 .78');
 const branch=sphere(x+.38,2.23,z+.13,.57,t);branch.setAttribute('scale','1 .94 .87');
 const top=sphere(x-.19,2.82,z-.10,.49,t);top.setAttribute('scale','1 .84 .91');
}}
function skyline(c){for(let i=0;i<12;i++){const x=-16+i*2.9,z=-15-(i%3)*2,h=1.4+(i%4)*.65;box(x,h/2,z,1.8,h,1.45,c.stone);box(x,h+.08,z,1.95,.16,1.6,c.trim);}}
let motionOn=!window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function motionState(){for(const e of world.querySelectorAll('[data-ambient]'))e.emit(motionOn?'resume-motion':'pause-motion');$('motion').textContent=motionOn?'Pause scenery motion':'Resume scenery motion'}
function drift(e,from,to,dur){e.setAttribute('data-ambient','1');e.setAttribute('animation__drift','property:position;from:'+from+';to:'+to+';dur:'+dur+';dir:alternate;loop:true;easing:easeInOutSine;pauseEvents:pause-motion;resumeEvents:resume-motion');if(!motionOn)e.addEventListener('loaded',()=>e.emit('pause-motion'),{once:true});}
function addLivingScenery(c){
 window.LivingWorld.mount(world,panel);
 if(stage===0||stage===6){for(let i=0;i<4;i++){const line=make('a-plane',{position:p(-5+i*3,.023,-13-i*.8),rotation:'-90 0 0',width:3.8,height:.07,color:'#91c0c2',material:'shader:flat;opacity:.42;transparent:true'});drift(line,p(-5+i*3,.023,-13-i*.8),p(-3+i*3,.023,-13.3-i*.8),9000+i*1200)}}
 if(stage===1||stage===2){const flag=make('a-entity',{position:'-1.5 4.0 -2'});cyl(0,1.0,0,.035,2,'#b4a78c',flag);const fabric=box(.49,1.64,0,.94,.45,.025,c.trim,flag);fabric.setAttribute('data-ambient','1');fabric.setAttribute('animation__wave','property:rotation;from:0 -8 0;to:0 8 0;dur:5500;dir:alternate;loop:true;easing:easeInOutSine;pauseEvents:pause-motion;resumeEvents:resume-motion');if(!motionOn)fabric.addEventListener('loaded',()=>fabric.emit('pause-motion'),{once:true})}
 const motionPanel=panel(0,1.65,7.2,2.6,1.3,'Scenery motion',[motionOn?'Gentle motion on':'Motion paused','Select to toggle'],()=>{motionOn=!motionOn;motionState();motionPanel.draw('Scenery motion',[motionOn?'Gentle motion on':'Motion paused','Select to toggle']);},180);
}

const EXPLORE_STAGES=['Arrival','Garden','Lantern walk','Bridge','Pavilion','Quiet bench','Overlook'];
function buildExplore(data,r,c){
 const night=data.station==='moonlit-riverside',name=EXPLORE_STAGES[stage],themes={
 'ufa-evening':['#8ea3b1','#d6c9ad','#53786a','#697356'],
 'kazan-courtyard':['#84adc4','#e6d8bd','#267e9e','#b4aa94'],
 'istanbul-waterfront':['#d7a98c','#e1c8a3','#427d87','#ae8a69'],
 'pasig-garden':['#91b2b7','#e0b98b','#8b6247','#6e8753']
 },theme=themes[data.station]||(night?['#172842','#8f9ba6','#53768b','#465754']:['#c08b8b','#d9c4ac','#ac777b','#8e8971']),[sky,stone,trim,floor]=theme;
 $('place').textContent=data.title+' | '+name;$('description').textContent=r.scene;
 const routeList=route('explore');$('routeProgress').textContent=(routeList.indexOf(palace)*7+stage+1)+' / '+(routeList.length*7)+' scenic chambers · shared Explore';
 $('location').value=String(palace);$('studyText').textContent='No vocabulary task. Enjoy the view at your own pace.';$('reveal').disabled=true;$('reveal').textContent='Study optional in learning routes';
 [...$('steps').children].forEach((b,i)=>{{b.setAttribute('aria-current',i===stage?'step':'false');b.title=STAGES[i];b.setAttribute('aria-label',STAGES[i])};b.title=EXPLORE_STAGES[i];b.setAttribute('aria-label',EXPLORE_STAGES[i])});
 scene.setAttribute('background','color:'+sky);scene.setAttribute('fog','type:linear;color:'+sky+';near:24;far:85');
 $('ambient').setAttribute('light','type:ambient;intensity:'+(night?.73:1.0)+';color:'+(night?'#b4c9ef':'#fae0c6'));
 $('sunlight').setAttribute('light','type:directional;intensity:'+(night?.65:1.4)+';color:'+(night?'#98b8ff':'#ffd09e'));
 make('a-plane',{position:'0 -.03 0',rotation:'-90 0 0',width:110,height:110,color:night?'#234340':'#405d48'});
 make('a-plane',{position:'0 .001 0',rotation:'-90 0 0',width:16,height:22,material:'roughness:1;color:'+floor});
 if(!night)make('a-sky',{radius:65,segmentsWidth:48,segmentsHeight:24,material:'src:sky/'+(stage>=4?'dusk':'day')+'.jpg;shader:flat;fog:false;side:back'});
 if(data.station==='kazan-courtyard'){for(const x of [-7,7]){cyl(x,2.0,-9,.5,4,stone);sphere(x,4.3,-9,.9,trim);cyl(x,5.12,-9,.055,.7,'#c6a775')}for(let i=0;i<5;i++){box(-5+i*2.5,1,-11,2.25,2,.5,stone);box(-5+i*2.5,2.1,-11,2.35,.2,.65,trim)}}
 if(data.station==='istanbul-waterfront'){for(let i=0;i<4;i++){const x=-7+i*4.6;box(x,.53,-18,3.2,.55,1.5,'#ede0c8');box(x,1.0,-18,1.5,.48,.9,'#a38769');box(x,.36,-18,3.55,.12,1.65,'#466776')}}
 if(data.station==='pasig-garden'){for(const x of [-6,6])for(const z of [-8,-2,4]){cyl(x,1.7,z,.13,3.4,'#866b45');for(let i=0;i<6;i++){const a=i*Math.PI/3;const leaf=sphere(x+.65*Math.cos(a),3.47,z+.65*Math.sin(a),.5,'#447641');leaf.setAttribute('scale','1.8 .18 .55');leaf.setAttribute('rotation','0 '+(-a*180/Math.PI)+' 0')}}}
 if(data.station==='ufa-evening'){for(let i=0;i<7;i++){const x=-26+i*8,z=-23-(i%3)*5;const h=3+(i%3)*1.8;const hill=sphere(x,-.5,z,5.5,'#526f60');hill.setAttribute('scale','1.6 '+(h/5.5)+' 1.1')}}
 const lum=sphere(-12,13,-25,1.55,night?'#e5eeff':'#ffe3a7');lum.setAttribute('material','shader:flat;color:'+(night?'#e5eeff':'#ffe3a7'));
 // Low-cost stone stepping path and garden beds.
 for(let z=-9;z<=8;z+=1.9)walkingStone(box(0,.035,z,2.65,.07,1.78,stone),stone);
 for(const x of [-4.4,4.4]){
  for(let k=0;k<4;k++){const z=-7+k*3.9;cyl(x,.3,z,.52,.6,'#68574d');cyl(x,.68,z,.55,.14,stone);
   for(let n=0;n<3;n++){const a=n*2.09,cx=x+.26*Math.cos(a),cz=z+.26*Math.sin(a);cyl(cx,.97,cz,.025,.51,'#476f4c');sphere(cx,1.28,cz,.13,night?'#e1adc1':'#b94c69');}
  }
  for(let k=0;k<3;k++){let z=-8+k*6;cyl(x*1.42,1.25,z,.15,2.5,'#514a43');sphere(x*1.42,2.85,z,1.15,night?'#35554f':'#627d55')}
 }
 function lantern(x,z){cyl(x,.69,z,.06,1.36,trim);box(x,1.51,z,.22,.32,.22,'#efce85');const lamp=make('a-box',{position:p(x,1.51,z),width:.28,height:.38,depth:.28,material:'shader:flat;color:#ffe4a4;transparent:true;opacity:.55'});make('a-cone',{position:p(x,1.78,z),radiusBottom:.20,radiusTop:0,height:.19,color:trim});return lamp;}
 for(const x of [-2.4,2.4]){lantern(x,-5.8);lantern(x,1.6)}
 if(stage===0||stage===4){make('a-gltf-model',{src:'models/'+((night||data.station==='kazan-courtyard'||data.station==='istanbul-waterfront')?'kazan-inspired-gate':'ufa-inspired-gate')+'.glb',position:'0 0 -3.8',scale:'0.78 0.78 0.78'})}
 if(stage===1){for(let i=0;i<10;i++){const x=(i%2?1:-1)*(2.9+(i%3)*.2),z=-5.5+Math.floor(i/2)*2.1;cyl(x,.34,z,.035,.65,'#365b40');sphere(x,.72,z,.15,night?'#d4b0c8':'#cd5371')}}
 if(stage===2){for(let i=0;i<4;i++){lantern(-2.3,-7+i*3);lantern(2.3,-7+i*3)}}
 if(stage===3||stage===6||night||['ufa-evening','istanbul-waterfront','pasig-garden'].includes(data.station)){make('a-plane',{position:'0 .012 -13',rotation:'-90 0 0',width:48,height:10,color:night?'#2c526a':'#739ba3',material:'metalness: .13;roughness: .6'});if(stage===3){for(let i=0;i<6;i++)box(0,.32,-6-i,.3+2.6,.14,.92,'#9b8873');for(const x of [-1.55,1.55]){for(let i=0;i<5;i++)cyl(x,.78,-6-i*1.2,.064,1.0,trim);box(x,1.24,-8.35,.12,.12,5.0,trim)}}}
 if(stage===5||stage===4||stage===6){for(const x of [-2.4,2.4]){box(x,.48,-3.1,1.75,.16,.55,'#8f6852');box(x,.86,-3.38,1.75,.55,.13,'#8f6852');for(const dx of [-.64,.64])box(x+dx,.23,-3.1,.12,.46,.45,trim)}}
 if(night){for(let j=0;j<24;j++){const a=j*2.39996, y=8.0+((j*17)%13)*.5;const star=sphere(Math.cos(a)*26,y,Math.sin(a)*26,.045+(j%3)*.015,'#fff4de');star.setAttribute('material','shader:flat;color:#fff4de')}}
 addLivingScenery({sky,stone,trim,floor,sun:night?'#d4e0fb':'#ffd09b',light:'#ffdfbb'});
 panel(3.65,1.75,-3.3,2.5,1.25,name,[stage===6?'Continue to next journey':'Next: '+EXPLORE_STAGES[stage+1],'Select to continue'],()=>go(1),-29);
 panel(-3.65,1.75,-3.3,2.5,1.25,'Return',['Previous scene','Select to revisit'],()=>go(-1),29);
 panel(-3.2,1.75,5.4,2.5,1.25,'Study routes',['Return to Ufa','Select to leave Explore'],()=>changePlace(0),145);
 const nextScene=routeList[(routeList.indexOf(palace)+1)%routeList.length];panel(3.2,1.75,5.4,2.5,1.25,'Scene choices',[PALACES[nextScene].title,'Select to travel'],()=>changePlace(nextScene),-145);
 lastClock='';clockPanel=panel(-.3,3.05,6.5,2.7,1.35,'Journey pace',['No timer set','Take regular breaks'],null,180);updateClock();
 floorDisc(0,-2.3,()=>rig.setAttribute('position','0 0 -2.3'));floorDisc(-3,0,()=>rig.setAttribute('position','-3 0 0'));floorDisc(3,0,()=>rig.setAttribute('position','3 0 0'));floorDisc(0,4,home);
}

function build(){
 $("depthArt").hidden=true;
 
 world.replaceChildren();disposed.forEach(x=>x.dispose());disposed=[];clockPanel=null;revealed=false;const data=PALACES[palace],r=data.rooms[stage],c=PALETTES[stage],label=STAGES[stage];home();window.WordVoice.stop();$('sayWords').replaceChildren();$('voiceStatus').textContent='';window.LivingWorld.scene(data,stage);if(data.language==='explore'){buildExplore(data,r,c);return;}$('reveal').disabled=false;
 $('place').textContent=data.title+' | '+label;const routeList=route(data.language),ordinal=routeList.indexOf(palace)*7+stage+1;$('routeProgress').textContent=ordinal+' / '+(routeList.length*7)+' chambers · '+data.language;$('location').value=String(palace);$('description').textContent=r.scene;$('studyText').textContent='Explore at your own pace.';$('reveal').textContent='Reveal words';[...$('steps').children].forEach((b,i)=>b.setAttribute('aria-current',i===stage?'step':'false'));
 scene.setAttribute('background','color:'+c.sky);scene.setAttribute('fog','type:linear; color:'+c.sky+'; near:22; far:70');
 const photoSky=make('a-sky',{id:'photoSkySphere',radius:65,segmentsWidth:48,segmentsHeight:24,material:'src:sky/'+(stage>=5?'dusk':'day')+'.jpg;shader:flat;fog:false;side:back',visible:$('photoSky').checked});
 $('photoSky').onchange=()=>{const current=$('photoSkySphere');if(current)current.setAttribute('visible',$('photoSky').checked);};
$('ambient').setAttribute('light','type:ambient;intensity:1.15;color:'+c.light);$('sunlight').setAttribute('light','type:directional;intensity:1.4;color:'+c.sun);
 make('a-plane',{position:'0 -.02 0',rotation:'-90 0 0',width:100,height:100,material:'roughness:1;color:#84967f'});make('a-plane',{rotation:'-90 0 0',width:18,height:20,material:stage===4?'roughness:.94;color:#c4bca9':'roughness:1;color:#849b75'}); 
 // Tiled stone path, framed by low railings and planted courtyard edges.
 for(let z=-8;z<=7;z+=2)walkingStone(box(0,.003,z,3.4,.018,1.96,c.stone),c.stone);
 for(const x of [-6.7,6.7]){box(x,.32,-2,0.3,.64,13,c.stone);for(let k=0;k<4;k++){cyl(x,.83,-8+k*4,.21,1.02,c.stone);cyl(x,1.39,-8+k*4,.32,.11,c.trim)}}
 skyline(c);trees(stage>=5?'#365850':'#587b58');sphere(-14,9,-24,1.6,c.sun);addLivingScenery(c);
 if(stage===0||stage===6){make('a-plane',{position:'0 .01 -16',rotation:'-90 0 0',width:28,height:8,color:'#528e9d'});for(let i=0;i<5;i++)box(0,.12+i*.10,-7-i*.8,8,.19+i*.17,.78,c.stone)}
 if(stage===1){make('a-gltf-model',{src:'models/'+(data.language==='bashkir'?'ufa-inspired-gate':'kazan-inspired-gate')+'.glb',position:'0 0 -2.4',scale:'0.86 0.86 0.86'});}if(stage===2){arch(0,-2,c.stone,c.trim);arch(0,-6,c.stone,c.trim);arch(0,1,c.stone,c.trim)}
 if(stage===3){for(const x of [-5.6,5.6]){cyl(x,2.45,-8,.55,4.9,c.stone);make('a-cone',{position:p(x,5.25,-8),radiusBottom:.76,radiusTop:0,height:1.7,color:c.trim})}cyl(0,3,-10,2,6,c.stone);sphere(0,6,-10,2,c.trim)}
 if(stage===4){box(-6,2,-3,.3,4,10,c.stone);box(6,2,-3,.3,4,10,c.stone);box(0,4,-3,12,.22,10,c.stone);cyl(-3,.6,-1,.7,1.2,c.trim);box(-3,1.3,-1,1.2,.18,.8,'#d8b36e')}
 if(stage===5){for(const x of [-4,4]){cyl(x,1.1,-2,.13,2.2,c.trim);sphere(x,2.3,-2,.22,'#f2cd8b')}box(0,.35,-1,1.8,.7,1.0,c.stone);}
 // Existing station art is used at its native aspect ratio; full scene stays under a modest geometry budget.
 box(0,2.9,-6.25,5.8,5.8,.35,c.trim);box(0,2.9,-6.02,5.3,5.3,.1,'#e3d1ad');const picture=make('a-image',{src:'../../palaces/'+data.language+'/pictures/'+data.language+'-'+data.station+'-'+r.zoom+'.jpg',position:'0 2.9 -5.94',width:5.05,height:5.05,material:'shader:flat;side:double',class:'interactable'});picture.addEventListener('click',()=>go(1));box(0,.17,-5.8,6.3,.34,1.2,c.stone);
 const depthAsset=null;
 if(depthAsset){
   const btn=$('depthArt');btn.hidden=false;btn.textContent='Enable AI depth art';
   let relief=null,enabled=false;
   const control=panel(-3.7,3.15,-3.5,2.65,.72,'AI depth art',['Select to view shallow 3D relief'],toggleDepth,31);
   function restore(message='Flat art restored'){
      enabled=false;if(relief){relief.remove();relief=null;}picture.setAttribute('visible',true);picture.classList.add('interactable');btn.textContent='Enable AI depth art';control.draw('AI depth art',[message,'Select to try depth']);
   }
   function toggleDepth(){
      if(enabled){restore();return;}enabled=true;btn.textContent='Return to flat art';control.draw('AI depth art',['Loading local relief…']);
      relief=make('a-entity',{'gltf-model':'url('+depthAsset.model+')',position:'0 2.9 -5.94',scale:'1.25 1.25 1.25',class:'interactable'});
      const target=relief;
      target.addEventListener('model-loaded',()=>{if(enabled&&target===relief&&target.isConnected){picture.setAttribute('visible',false);picture.classList.remove('interactable');control.draw('AI depth art',['Depth view active','Select to return to flat']);}});
      target.addEventListener('model-error',()=>{if(target===relief&&target.isConnected)restore('Depth asset unavailable');});
      target.addEventListener('click',()=>go(1));
   }
   btn.onclick=toggleDepth;
 }

 const words=panel(-3.7,1.9,-3.5,2.8,1.4,'Optional study',[r.words[0].word,r.words[1].word,'Select to reveal'],toggleWords,31);
 function toggleWords(){revealed=!revealed;seen.add(palace+'-'+stage);$('studyText').textContent=revealed?r.words.map(w=>w.word+' = '+w.gloss).join('\n'):'Explore at your own pace.';$('reveal').textContent=revealed?'Hide words':'Reveal words';words.draw('Optional study',revealed?r.words.map(w=>w.word+' = '+w.gloss):[r.words[0].word,r.words[1].word,'Select to reveal'])}
 $('reveal').onclick=toggleWords;
 hearWords(data.language,r.words);
 panel(3.7,1.9,-3.5,2.8,1.4,label+' | '+(stage+1)+'/7',[stage===6?(routeList.indexOf(palace)<routeList.length-1?'Next location':'Journey finale'):'Continues to '+STAGES[stage+1],'Select to continue'],()=>go(1),-31);
 panel(-3.5,1.6,5.5,2.6,1.3,'Previous chamber',[STAGES[(stage+6)%7],'Select to return'],()=>go(-1),145);
 panel(3.5,1.6,5.5,2.6,1.3,'Travel gate',[data.language==='bashkir'?'Kazan':'Ufa','Select to change route'],()=>changePlace(data.language==='bashkir'?1:0),-145);
 lastClock='';clockPanel=panel(-.3,3.05,6.5,2.7,1.35,'Journey pace',['No timer set','Take regular breaks'],null,180);updateClock();
 floorDisc(0,-2.3,()=>rig.setAttribute('position','0 0 -2.3'));floorDisc(-3,0,()=>rig.setAttribute('position','-3 0 0'));floorDisc(3,0,()=>rig.setAttribute('position','3 0 0'));floorDisc(0,4,home);
}
// One sound panel per word, side by side above the study panel, and the same buttons on the page.
function hearWords(language,words){
 words.forEach((w,i)=>{
  const side=i?.72:-.72,turnY=31*Math.PI/180;
  const board=panel(-3.7+side*Math.cos(turnY),3.0,-3.5-side*Math.sin(turnY),1.36,.68,w.word,['Select to hear'],hear,31,true);
  const button=document.createElement('button');button.textContent='🔊 '+w.word;button.onclick=hear;$('sayWords').appendChild(button);
  async function hear(){
   const room=palace+'-'+stage,here=()=>button.isConnected&&room===palace+'-'+stage;
   board.draw(w.word,['Speaking…']);$('voiceStatus').textContent='';
   try{await window.WordVoice.say(language,w.word)}catch(e){if(here()){board.draw(w.word,['Sound unavailable','Select to try again']);$('voiceStatus').textContent=w.word+': '+e.message}return}
   if(here())board.draw(w.word,['Select to hear again']);
  }
 });
}
function go(d){if(PALACES[palace].language==='music')return;const list=route(PALACES[palace].language),at=list.indexOf(palace);if(stage+d>6){if(at===list.length-1){$('status').textContent='Journey complete. Take a breath, pause and return when ready.';return;}palace=list[at+1];stage=0;}else if(stage+d<0){if(at===0){stage=0;return;}palace=list[at-1];stage=6;}else stage+=d;build()}function changePlace(v){palace=v;stage=0;build()}
for(let i=0;i<7;i++){const b=document.createElement('button');b.textContent=i+1;b.title=STAGES[i];b.setAttribute('aria-label',STAGES[i]);b.onclick=()=>{stage=i;build()};$('steps').appendChild(b)}
PALACES.forEach((d,i)=>{const o=document.createElement('option');o.value=String(i);o.textContent=d.title+' ('+d.language+')';$('location').appendChild(o);});$('location').onchange=()=>changePlace(Number($('location').value));$('ufa').onclick=()=>changePlace(0);$('kazan').onclick=()=>changePlace(1);$('explore').onclick=()=>changePlace(route('explore')[0]);$('prev').onclick=()=>go(-1);$('next').onclick=()=>go(1);$('home').onclick=home;$('motion').onclick=()=>{motionOn=!motionOn;motionState();};
$('toggle').onclick=()=>{$('hud').classList.toggle('compact');$('toggle').textContent=$('hud').classList.contains('compact')?'+':'−'};
$('vr').onclick=async()=>{try{if(!isSecureContext)throw Error('Immersive WebXR needs a trusted HTTPS or localhost origin.');await scene.enterVR()}catch(e){$('status').textContent=e.message||'VR not available'}};
scene.addEventListener('enter-vr',()=>document.body.classList.add('vr'));scene.addEventListener('exit-vr',()=>document.body.classList.remove('vr'));
const keys=new Set(),nav=new Set(['w','a','s','d','ArrowUp','ArrowDown','ArrowLeft','ArrowRight']);window.addEventListener('keydown',e=>{let k=e.key.length===1?e.key.toLowerCase():e.key;if(nav.has(k)&&!e.ctrlKey&&!e.altKey&&!e.metaKey&&!scene.is('vr-mode')){keys.add(k);e.preventDefault()}},true);window.addEventListener('keyup',e=>keys.delete(e.key.length===1?e.key.toLowerCase():e.key),true);window.addEventListener('blur',()=>keys.clear());
function move(x,z,n){if(!scene.hasLoaded||scene.is('vr-mode'))return;const q=$('camera').object3D.getWorldQuaternion(new THREE.Quaternion()),f=new THREE.Vector3(0,0,-1).applyQuaternion(q);f.y=0;if(f.lengthSq()<.0001)f.set(0,0,-1);f.normalize();const pos=rig.object3D.position.clone().addScaledVector(f,z*n).addScaledVector(new THREE.Vector3(-f.z,0,f.x),x*n);if(Math.abs(pos.x)<6.1&&pos.z>-5&&pos.z<7)rig.setAttribute('position',p(pos.x,pos.y,pos.z))}
for(const [id,x,z] of [['left',-1,0],['right',1,0],['forward',0,1],['back',0,-1]])$(id).onclick=()=>move(x,z,.5);
let last=performance.now();function frame(t){const dt=Math.min((t-last)/1000,.05);last=t;const x=Number(keys.has('d')||keys.has('ArrowRight'))-Number(keys.has('a')||keys.has('ArrowLeft')),z=Number(keys.has('w')||keys.has('ArrowUp'))-Number(keys.has('s')||keys.has('ArrowDown'));if(x||z)move(x,z,2.1*dt/Math.hypot(x,z));requestAnimationFrame(frame)}requestAnimationFrame(frame);
let lastClock='';function updateClock(){if(!clockStart)return;const elapsed=Math.floor((Date.now()-clockStart)/60000),remain=Math.max(0,Math.ceil((clockEnd-Date.now())/60000));const note=remain===0?'Session complete. Rest your eyes and body.':elapsed>=20&&elapsed%20<2?'Time for a comfort break.':'Move only when comfortable.';const text=remain+' min remaining';$('clock').textContent=text;$('break').textContent=note;const key=text+note;if(clockPanel&&lastClock!==key){clockPanel.draw('Journey pace',[text,note]);lastClock=key}}
$('timer').onclick=()=>{clockStart=Date.now();clockEnd=clockStart+Number($('duration').value)*60000;lastClock='';updateClock();$('timer').textContent='Restart timer'};setInterval(updateClock,1000);
if(scene.hasLoaded)build();else scene.addEventListener('loaded',build,{once:true});


