(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.PalaceDialogueDeck=api})(typeof globalThis==='object'?globalThis:this,function(){
 'use strict';
 function create(manifest,random=Math.random){const groups=new Map(),ids=new Map(),bags=new Map(),last=new Map(),local=new Map();let current=null,player=null,speaking=false;const mix=()=>globalThis.StreetWalk?.refreshMix?.();
  for(let e of manifest.entries||[]){if(!e.id||!e.lang||!e.intent||!e.filename||ids.has(e.id))throw new Error('Invalid or duplicate dialogue entry');const k=e.lang+':'+e.intent;ids.set(e.id,e);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(e)}
  for(const [k,items] of groups){if(items.length<1||new Set(items.map(e=>e.next_state)).size!==1||new Set(items.map(e=>e.filename)).size!==items.length)throw Error('Inconsistent intent '+k)}
  function refill(k){let a=groups.get(k).slice();for(let i=a.length-1;i>0;i--){let j=Math.floor(Math.max(0,Math.min(.999999999,random()))*(i+1));[a[i],a[j]]=[a[j],a[i]]}if(a.length>1&&a[0].id===last.get(k)){let j=a.findIndex(e=>e.id!==last.get(k));[a[0],a[j]]=[a[j],a[0]]}bags.set(k,a);return a}
  function stop(){let old=player;player=null;speaking=false;if(old){old.pause();old.removeAttribute('src')}mix()}
  function choose(lang,intent){const k=lang+':'+intent;if(!groups.has(k))return null;stop();let b=bags.get(k);if(!b?.length)b=refill(k);current=b.shift();last.set(k,current.id);return current}
  function replay(){return current}
  function registerFiles(files,makeURL=URL.createObjectURL,revoke=URL.revokeObjectURL){let matched=[],unknown=[];for(let f of files){let name=f.name.replace(/\\/g,'/').split('/').pop().toLowerCase(),e=[...ids.values()].find(x=>x.filename.toLowerCase()===name);if(!e||!(f.size>0)){unknown.push(f.name);continue}if(local.has(e.id))revoke(local.get(e.id));local.set(e.id,makeURL(f));matched.push(e.id)}return{matched,unknown}}
  function available(e=current){return !!e&&(local.has(e.id)||typeof e.recorded==='string'&&/^(public-speech\/)?dialogue\/[a-z]{2}\/[a-z0-9_.]+\.(wav|mp3|ogg)$/i.test(e.recorded))}
  // who: the voice of the person speaking (cast-speech.js); without it, the line's usual recording
  async function play(e=current,who=null){stop();if(!available(e))return {played:false,reason:'No matching take recorded yet'};let src=local.get(e.id)||e.voices?.[who]||e.recorded;let a=new Audio(src);player=a;a.preload='auto';a.volume=Math.max(0,Math.min(1,Number(globalThis.document?.getElementById('speechVolume')?.value||85)/100));const finish=()=>{if(player===a){player=null;speaking=false;mix()}};a.onended=finish;a.onerror=finish;try{await a.play();if(player===a){speaking=true;mix()}return {played:true,id:e.id,src}}catch(err){finish();return {played:false,reason:String(err.message||err)}}}
  function topics(lang,role){return [...groups.entries()].filter(([k,v])=>k.startsWith(lang+':')&&(!role||v[0].role===role||v[0].intent==='farewell')).map(([k,v])=>({intent:v[0].intent,role:v[0].role,choice:v[0].choice,takes:v.length,next_state:v[0].next_state}))}
  function coverage(){return {takes:ids.size,intents:groups.size,recorded:[...ids.values()].filter(available).length}}
  return {choose,replay,stop,play,registerFiles,available,topics,coverage,get speaking(){return speaking},get current(){return current}}
 }
 return {create};
});
