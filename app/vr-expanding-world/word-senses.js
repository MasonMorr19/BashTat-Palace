/* What a picked-up object feels and sounds like, and the door to memory-levels/ ("Touch and taste").
   ExhibitInspection still does the picking up and the app still says the word. This only adds the object's own sound and a controller buzz. */
'use strict';
window.WordSenses=(()=>{
 const $=id=>document.getElementById(id);
 // model -> [its own sound, or null, and its surface]. Names are from memory-levels/senses.js.
 const OBJECTS={honey_jar_display:['honey','sticky'],chakchak_display:['crunch','sticky'],rice_basket_display:[null,'weave'],bashkir_quray:['flute','wood'],mindanao_kulintang:['gongs','metal'],kazan_samovar:['simmer','metal'],philippine_banig:[null,'weave'],tatar_kalfak_display:[null,'velvet'],tatar_tubeteyka_display:[null,'velvet'],bashkir_dress_display:[null,'cloth'],pina_textile_display:[null,'cloth'],tatar_chitek:[null,'velvet'],bashkir_selter:[null,'metal'],
  tea_cup:['pour','metal'],teapot:['pour','metal'],bread_loaf:['crust','crust'],apple:['crunch','wood'],carrot:['crunch','wood'],market_basket:[null,'weave'],textbook:[null,'cloth'],school_satchel:[null,'cloth'],pencil:[null,'wood'],hockey_stick:[null,'wood'],hockey_puck:[null,'metal'],spoon:[null,'metal']};
 const BUZZ={weave:[6,55,.35],metal:[2,20,.2],velvet:[1,90,.1],cloth:[1,90,.1],sticky:[1,220,.25],wood:[3,45,.3],crust:[5,35,.45]};
 // Words on screen for each surface, so nothing depends on hearing or a controller that shakes.
 const TEXT={weave:'Flat strips, over and under.',metal:'Smooth, hard and cool.',velvet:'Soft one way, a little rough the other way.',cloth:'Thin and light. It slides under your finger.',sticky:'Slow and sticky.',wood:'Dry, light and hard.',crust:'A dry, rough crust.'};
 const words=id=>{const x=(self.WORD_TABLE||[]).find(x=>x.model.endsWith('/'+id+'.glb'));return x?[x.feel[1],(x.hear||x.taste||[])[1]].filter(Boolean).join(' '):TEXT[OBJECTS[id][1]]};
 const show=id=>{for(const s of ['propsStatus','culture49InspectStatus']){const e=$(s);if(e)e.textContent=words(id)}};
 const tune=()=>{if(window.Senses){Senses.files={pour:'memory-levels/media/pour.mp3'};Senses.volume=Math.min(1,Number($('volume')?.value??60)/60)}};
 let before=new Set(),timers=[],count={sounds:0,buzzes:0};
 const inHand=()=>{const i=window.ExhibitInspection?.info;return new Set(!i?[]:[...i.held,...(i.ps4Inspection&&i.selected?[i.selected]:[])])};
 function shake(ms,power){let did=false;
  for(const s of document.querySelector('a-scene')?.renderer?.xr?.getSession?.()?.inputSources||[]){const a=s.gamepad?.hapticActuators?.[0];if(a?.pulse)try{Promise.resolve(a.pulse(power,ms)).catch(()=>{});did=true}catch{}}
  if(!did)for(const p of navigator.getGamepads?.()||[])if(p?.connected&&p.vibrationActuator?.playEffect)try{p.vibrationActuator.playEffect('dual-rumble',{duration:ms,weakMagnitude:power,strongMagnitude:power/2}).catch(()=>{});did=true}catch{}
  if(did)count.buzzes++}
 const stop=()=>{timers.forEach(clearTimeout);timers=[];window.Senses?.stop()};
 function pick(id,wait=1500){stop();const o=OBJECTS[id];if(!o)return false;tune();const [n,ms,power]=BUZZ[o[1]];
  if($('haptics')?.checked)for(let i=0;i<n;i++)timers.push(setTimeout(shake,120+i*(ms+70),ms,power));
  // The app says the word first, so the object waits its turn.
  if(window.Senses){const play=()=>{if(wait&&!inHand().has(id))return;count.sounds++;show(id);o[0]?Senses.sound(o[0]):Senses.stroke(o[1])};wait?timers.push(setTimeout(play,wait)):play()}return true}
 // Without picking anything up: the chosen object, or the closest one.
 function prop(){const p=$('propSelect')?.value;return OBJECTS[p]?p:null}
 function nearest(){window.WorldProps?.nearestChoose(false);const id=prop();return id?pick(id,0):false}
 function exhibit(){const d=Object.values(window.PALACE_CULTURE||{}).flat().find(d=>d.id===$('culture49Select')?.value);if(d&&OBJECTS[d.model])return pick(d.model,0);const s=$('culture49InspectStatus');if(s)s.textContent='This one has nothing to feel. Choose another exhibit.';return false}
 const b1=$('propSenses'),b2=$('culture49Senses');if(b1)b1.onclick=()=>{const id=prop();return id?pick(id,0):nearest()};if(b2)b2.onclick=exhibit;
 function tend(){const held=inHand();for(const id of held)if(!before.has(id))pick(id);if(before.size&&!held.size)stop();before=held}
 const near=$('quickRoad')||$('quickRooms');if(near){const b=document.createElement('button');b.id='quickSenses';b.textContent='Touch and taste';b.title='Stop at one thing: turn it, rub it, hear it, think of its taste';b.onclick=()=>{stop();window.SpeechShelf?.stop();location.href='memory-levels/'};near.after(b)}
 setInterval(tend,120);return{OBJECTS,pick,nearest,stop,get info(){return{...count,held:[...before]}}};
})();
