/* Speaks one word at a time with the palace's own recordings (word-audio.js). Sound starts only when the learner selects a word. */
window.WordVoice=(()=>{
 'use strict';
 let ctx=null,limiter=null,current=null,turn=0;
 const buffers=new Map();
 function clipFor(lang,word){const set=self.WORD_AUDIO?.[lang],key=set?.clips[word];return key?{url:set.folder+key+'.mp3',gain:10**(set.gainDb/20)}:null}
 // A few recordings are far quieter than the rest of their language: lift those, by 20 dB at most.
 function loudEnough(buffer,gain){let peak=0;for(const v of buffer.getChannelData(0))peak=Math.max(peak,Math.abs(v));return peak*gain<.2?Math.max(gain,Math.min(.5/(peak||1),10)):gain}
 function stop(){turn++;if(current){try{current.stop()}catch(_){}current=null}}
 async function load(url){
  if(!buffers.has(url)){
   const wait=fetch(url).then(r=>{if(!r.ok)throw Error('Recording not found');return r.arrayBuffer()}).then(b=>ctx.decodeAudioData(b));
   buffers.set(url,wait);wait.catch(()=>buffers.delete(url));
  }
  return buffers.get(url);
 }
 // Resolves true when the word has finished, false when another word or room took over.
 async function say(lang,word){
  stop();const mine=turn,clip=clipFor(lang,word);if(!clip)throw Error('No recording for this word');
  if(!ctx){const AC=window.AudioContext||window.webkitAudioContext;if(!AC)throw Error('Sound is unavailable here');ctx=new AC();limiter=ctx.createDynamicsCompressor();limiter.threshold.value=-3;limiter.ratio.value=20;limiter.connect(ctx.destination)}
  const ready=ctx.resume(),buffer=await load(clip.url);await ready;if(mine!==turn)return false;
  const source=ctx.createBufferSource(),gain=ctx.createGain();source.buffer=buffer;gain.gain.value=loudEnough(buffer,clip.gain);source.connect(gain);gain.connect(limiter);current=source;
  return new Promise(done=>{source.onended=()=>{gain.disconnect();if(current===source)current=null;done(mine===turn)};source.start()});
 }
 window.addEventListener('pagehide',()=>{stop();ctx?.close();ctx=null;buffers.clear()});
 return {say,stop};
})();
