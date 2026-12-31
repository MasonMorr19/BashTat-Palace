'use strict';
/* Story walks: The Two Brothers and the Sky, and three short scenes, told inside the palace rooms.
   Each stop plays by itself. Moving to another room is always the visitor's choice: select Continue.
   Lines come from story-walks-data.js (tools/build_vr_story_walks.py). */
window.StoryWalks=(()=>{
 const $=id=>document.getElementById(id),walks=STORY_WALKS;
 let walk=null,stop=0,state='idle',run=0,moving=false,audio=null,done=null,timer=null,ctx=null,caption=null,control=null;
 const wrap=(text,max)=>text.split(' ').reduce((a,w)=>{if(a.length&&(a.at(-1)+' '+w).length<=max)a[a.length-1]+=' '+w;else a.push(w);return a},[]);
 const chosen=()=>walks[Number($('storyPick').value)||0],here=()=>walk?.stops[stop];
 function label(){return state==='playing'?'Stop the story':state==='waiting'?'Continue: '+walk.stops[stop+1].name:'Start the story'}
 function show(who='',text='',english=''){
  $('storyLine').textContent=(who?who+': ':'')+text+(english?' = '+english:'');
  if(caption)caption.e.object3D.visible=!!text; // the narrator's line uses the same spot between stories
  if(text){const main=wrap(text,38),sub=english?wrap('= '+english,38):[];caption?.draw(who||'Word',[...main,...sub].slice(0,4))}
  window.StreetWalk?.refreshMix();$('storyPlay').textContent=label();control?.draw('Story walk',[wrap((walk||chosen()).title,30)[0],label()]);
 }
 function hush(){clearTimeout(timer);const f=done;done=null;if(audio){audio.onended=audio.onerror=null;audio.pause();audio=null}f?.(false)}
 function stopStory(forget=false){ // between stops the place in the story is kept
  if(moving||state==='idle'||(state==='waiting'&&!forget))return false;run++;state='idle';walk=null;hush();show();return true}
 const pause=s=>new Promise(ok=>{done=ok;timer=setTimeout(()=>{done=null;ok(true)},s*1000)});
 function clip(url,pan=0,quiet=1){return new Promise(ok=>{
  const a=audio=new Audio(url);done=ok;a.volume=Math.min(1,Number($('speechVolume').value)/100*quiet);
  if(pan&&ctx?.state==='running')try{const p=ctx.createStereoPanner();p.pan.value=pan;ctx.createMediaElementSource(a).connect(p).connect(ctx.destination)}catch{}
  const end=good=>{if(audio!==a)return;audio=null;done=null;ok(good)};
  a.onended=()=>end(true);a.onerror=()=>end(false);a.play().catch(()=>end(false));
 })}
 async function tell(){
  const ticket=++run,at=here();state='playing';
  if(!PalaceRooms.active||PalaceRooms.info.station!==at.place||PalaceRooms.info.stage!==at.room){moving=true;try{PalaceRooms.visitStation(at.place,at.room)}finally{moving=false}}
  window.PalaceNarrator?.stop();window.TourBus?.interruptNarration?.();
  for(const c of at.cues){
   show(c.who,c.text,c.english);
   const heard=c.url?await clip(c.url,c.pan):await pause(c.wait);if(ticket!==run)return;
   if(c.en){await clip(c.en,c.pan,.45);if(ticket!==run)return}
   if(c.url&&!heard)await pause(Math.max(2.5,c.text.length*.06)); // no sound: leave time to read
   if(ticket!==run)return;await pause(.55);if(ticket!==run)return;
  }
  if(stop>=walk.stops.length-1){state='idle';walk=null;show();$('storyLine').textContent='The story is finished.';return}
  if(walk.stops[stop+1].room===at.room){stop++;return tell()}
  state='waiting';show(here().name,'Select Continue when you are ready.');
 }
 function play(){
  if(state==='playing')return stopStory();
  try{ctx=ctx||new AudioContext();ctx.resume()}catch{}
  if(state==='waiting')stop++;else{walk=chosen();stop=0;window.SpeechShelf?.stop();window.LivingDialogue?.stopAudio();window.PeaceCommons?.stopSpeech()}
  tell();return true;
 }
 // PalaceRooms calls this for each new room, with its own panel maker.
 function mount(panel,station){
  caption=control=null;const i=walks.findIndex(w=>w.stops[0].place===station);
  if(!walk&&i<0)return;
  if(!walk&&chosen().stops[0].place!==station)$('storyPick').value=String(i);
  caption=panel(0,7.5,-5.8,6,3,'',[]);control=panel(4.7,1.75,-.2,2.2,1.1,'',[],play,-62);show();
 }
 walks.forEach((w,i)=>{const o=document.createElement('option');o.value=i;o.textContent=w.title;$('storyPick').append(o)});
 $('storyPlay').onclick=play;$('storyPick').onchange=()=>{stopStory(true);show()};window.addEventListener('pagehide',()=>stopStory(true));show();
 return {play,stop:()=>stopStory(),mount,get speaking(){return state==='playing'},get info(){return {state,walk:walk?.id||null,stop:here()?.name||null,line:$('storyLine').textContent,playing:audio?.getAttribute('src')||null}}};
})();
