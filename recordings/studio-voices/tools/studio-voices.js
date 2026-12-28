'use strict';
/* Bilingual speech, like a city bus: the local language first, then a quieter English version.
   Narrator: the voice of Mason's ElevenLabs Language Practice Tutor. Data: studio-voices-data.js. */
(function(root){
 const D=root.STUDIO_VOICE_DATA||{clips:{},people:{},words:{},stories:{},peace:{},bus:{}},LOW=.45;let on=true;
 try{on=localStorage.getItem('palace-english-voices')!=='off'}catch{}
 const url=k=>on&&D.clips[k]?.url||null;
 const api={LOW,
  get enabled(){return on},
  narrator:k=>url('narrator/'+k),
  cast:id=>url('cast/'+id),
  person(e,who){if(!e)return null;const v=who?.voice||(e.lang==='tl'?'woman_a':'man'),s=D.people[e.english];return s?url('people/'+v+'/'+s):null},
  word:g=>D.words[g]?url(D.words[g]):null,
  story:id=>D.stories[id]?url(D.stories[id]):null,
  peace:(key,text)=>url(D.clips['cast/peace_'+key]?'cast/peace_'+key:D.peace[text]),
  phrase:k=>url('phrase/'+k),
  /* The bus always needs its English guide; switching English off leaves the local announcement only. */
  bus(city,i){const local=D.clips['tour/'+city+'-'+i+'-local'],b=D.bus[city];return {local:local?.url||null,localText:b?.lines[i]||'',english:url('tour/'+city+'-'+i)}},
  set(v){on=!!v;try{localStorage.setItem('palace-english-voices',on?'on':'off')}catch{}for(const c of document.querySelectorAll('[data-english-voices]'))c.checked=on;root.dispatchEvent(new Event('english-voices'));return on},
  toggle(){return api.set(!on)},
  get info(){return {on,low:LOW,clips:Object.keys(D.clips).length,narrator:D.narrator}}
 };
 root.StudioVoices=api;
 for(const id of ['tourPanel','mediationPanel','dialoguePanel','peacePanel','perchPanel']){const p=document.getElementById(id);if(!p)continue;const l=document.createElement('label');l.style.cssText='display:block;margin-top:8px';const c=document.createElement('input');c.type='checkbox';c.checked=on;c.setAttribute('data-english-voices','');c.onchange=()=>api.set(c.checked);l.append(c,' English after the local language (quieter)');p.append(l)}
})(globalThis);
