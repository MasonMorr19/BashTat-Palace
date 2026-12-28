// Wire the studio voices into the V80A copy. Always starts from untouched V80 files, so it can be run again.
const real=require('fs'),path=require('path'),WRITE=process.argv.includes('--write'),fs={...real};let would=0;if(!WRITE)for(const k of ['writeFileSync','copyFileSync','rmSync','mkdirSync'])fs[k]=()=>{would++};
const R=process.env.PALACE_DIR+'/',SRC=R+'Memory Palace Living Characters V80/',DST=R+'Memory Palace Studio Voices V80A/',HERE=__dirname+'/';
if(!fs.existsSync(DST+'dist/index.html'))throw Error('V80A copy missing');
const L=JSON.parse(fs.readFileSync(HERE+'lines.json','utf8')).filter(b=>!b.id.startsWith('lh_')),BUS=JSON.parse(fs.readFileSync(HERE+'bus_local.json','utf8'));
function patch(file,reps){let s=fs.readFileSync(SRC+file,'utf8');for(const [a,b,n=1] of reps){const c=s.split(a).length-1;if(c!==n)throw Error(file+': expected '+n+' found '+c+' of: '+a.slice(0,90));s=s.split(a).join(b)}fs.writeFileSync(DST+file,s)}
// ---- clips and data
const out=DST+'dist/studio-voices/';fs.rmSync(out,{recursive:true,force:true});
const D={narrator:'Lauren, the Language Practice Tutor voice (ElevenLabs)',note:'English takes: ElevenLabs eleven_v4. Bashkort and Tatar bus announcements: offline MMS computer voices, CC BY-NC 4.0. All local-language announcements are draft translations; native review pending.',clips:{},people:{},words:{},stories:{},peace:{},bus:BUS};
const files=[],missing=[];
function add(key,voice){const f=HERE+'../clips/'+key+'.mp3';if(!fs.existsSync(f)){missing.push(key);return}const rel='studio-voices/'+key+'.mp3';fs.mkdirSync(path.dirname(DST+'dist/'+rel),{recursive:true});fs.copyFileSync(f,DST+'dist/'+rel);D.clips[key]={url:rel,voice};files.push('./'+rel)}
for(const b of L)for(const l of b.lines){add(l.key,b.voice_name);if(b.id==='people_man')D.people[l.text]=l.key.split('/').pop();if(l.gloss)D.words[l.gloss]=l.key;if(l.room)D.stories[l.room]=l.key;if(l.caption)D.peace[l.text]=l.key}
for(const c of ['ufa','kazan'])for(let i=0;i<4;i++)add(`tour/${c}-${i}-local`,'MMS computer voice');
fs.writeFileSync(DST+'dist/studio-voices-data.js','window.STUDIO_VOICE_DATA='+JSON.stringify(D)+';\n');fs.copyFileSync(HERE+'studio-voices.js',DST+'dist/studio-voices.js');
// ---- bus: local announcement, then quieter English, then the regional words
patch('dist/tour-bus.js',[
 ["caption=TOUR_GUIDES[city]?.[index]||'';render(true);","const bi=StudioVoices.bus(city,index),english=TOUR_GUIDES[city]?.[index]||'';caption=bi.localText&&bi.local?bi.localText:english;render(true);"],
 ["let ticket=sequence,a=new Audio('sound/tour/'+city+'-'+index+'.mp3');","let ticket=sequence,a=new Audio(bi.local||bi.english||'sound/tour/'+city+'-'+index+'.mp3');level=1;const toEnglish=()=>{if(!bi.local||!bi.english)return false;const src=bi.english;bi.english=null;level=a.dataset.failed?1:StudioVoices.LOW;caption=english;render(true);a.src=src;a.volume=Number($('tourVolume').value)/100*level;a.play().catch(()=>a.onerror?.());return true};"],
 ["a.onended=async()=>{if(ticket!==sequence)return;a.remove()","a.onended=async()=>{if(ticket!==sequence)return;if(toEnglish())return;a.remove()"],
 ["a.onerror=()=>{if(ticket===sequence){a.remove();audio=null;status('Guide file","a.onerror=()=>{if(ticket===sequence){a.dataset.failed='1';if(toEnglish())return;a.remove();audio=null;status('Guide file"],
 ["await SpeechShelf.playWords(w,lang[city])","await SpeechShelf.playWords(w,lang[city],null,true)"],
 ["if(audio)audio.volume=Number($('tourVolume').value)/100}","if(audio)audio.volume=Number($('tourVolume').value)/100*level}"],
 ["audio=null,sequence=0,","audio=null,level=1,sequence=0,"],
 ["playing:pcm(),","playing:pcm(),audioSrc:audio?.getAttribute('src')||null,audioVolume:audio?.volume??null,"]]);
// ---- everyone you talk to (residents, venue staff, guides, hosts)
patch('dist/dialogue-deck.js',[
 ["a.onended=finish;a.onerror=finish;try{await","a.onended=()=>{const src=globalThis.StudioVoices?.person(e,who);if(player!==a||!src){finish();return}const b=new Audio(src);player=b;b.volume=a.volume*StudioVoices.LOW;const end=()=>{if(player===b){player=null;speaking=false;mix()}};b.onended=b.onerror=end;b.play().catch(end)};a.onerror=finish;try{await"],
 ["get speaking(){return speaking}","get speaking(){return speaking},get playing(){return player?{src:player.getAttribute('src'),volume:player.volume}:null}"]]);
patch('dist/living-dialogue.js',[["get speaking(){return deck.speaking}","get speaking(){return deck.speaking},get playing(){return deck.playing}"]]);
// ---- words practised with a person or on the bus; quizzes and recall stay local-language only
patch('dist/quick-nav.js',[
 ["function playOne(clip,ticket){","function playOne(clip,ticket,level=1){"],
 ["now=a;a.volume=Number($('speechVolume').value)/100;","now=a;a.volume=Number($('speechVolume').value)/100*level;"],
 ["a.playbackRate=Number($('speechPace').value)","a.playbackRate=level<1?1:Number($('speechPace').value)"],
 ["report('Playback did not start. Select Play again.');return false}}","report('Playback did not start. Select Play again.');return false}if(c.english&&!await playOne({url:c.english},ticket,StudioVoices.LOW)&&ticket!==seq)return false}"],
 ["function playWords(words,language=langCity[StreetWalk.city],who=null){","function playWords(words,language=langCity[StreetWalk.city],who=null,bilingual=!!who){"],
 ["return who?CastIdentity.word(language,text,who,base):base}).filter(Boolean)","const clip=who?CastIdentity.word(language,text,who,base):base,english=bilingual&&typeof w!=='string'?StudioVoices.word(w.gloss):null;return clip&&english?{...clip,english}:clip}).filter(Boolean)"],
 ["c=exact(l,phrase)||exact(l,fallback);if(c)playClips([c])}","c=exact(l,phrase)||exact(l,fallback);if(c)playClips([{...c,english}])}"],
 ["function autoPhrase(phrase,fallback){","function autoPhrase(phrase,fallback,english=null){"]]);
patch('dist/city-block.js',[["({ufa:'сәй',kazan:'чәй',tahanan:'tsaa'})[city])","({ufa:'сәй',kazan:'чәй',tahanan:'tsaa'})[city],StudioVoices.phrase('tea_please'))"]]);
// ---- the five debates
patch('dist/perch-mediation.js',[
 [" function stopClock(){"," /* Tutor narrator: spoken to the listener, not from a place in the room. */\n function narrate(key){let u=cfg&&window.StudioVoices?.narrator(cfg.id+'_'+key);if(!u)return false;stopAudio();let a=new Audio(u);narratorAudio=a;a.volume=.85;a.onended=a.onerror=()=>{if(narratorAudio===a){narratorAudio=null;playing=false;window.StreetWalk?.refreshMix?.()}};playing=true;window.StreetWalk?.refreshMix?.();a.play().catch(()=>a.onerror?.());return true}\n function stopClock(){"],
 ["if(!url)throw Error('Exact character recording unavailable');let q=await fetch(url);if(!q.ok)throw Error('Missing audio');b=await ctx.decodeAudioData(await q.arrayBuffer());","let eng=window.StudioVoices?.cast(t.id);if(!url&&!eng)throw Error('Exact character recording unavailable');const get=async u=>{let q=await fetch(u);if(!q.ok)throw Error('Missing audio');return ctx.decodeAudioData(await q.arrayBuffer())};let e=eng?await get(eng).catch(()=>null):null;b=url?await get(url):e;if(!b)throw Error('Missing audio');if(!url)e=null;"],
 ["s.onended=()=>{if(stamp===localEpoch&&run===epoch)advance()};s.start();","s.onended=()=>{if(stamp!==localEpoch||run!==epoch)return;if(!e){advance();return}let s2=ctx.createBufferSource();s2.buffer=e;source=s2;gain.gain.value=.85*StudioVoices.LOW;s2.connect(pan);s2.onended=()=>{if(stamp===localEpoch&&run===epoch)advance()};s2.start(ctx.currentTime+.25);phase='english'};phase='local';s.start();"],
 ["Math.max(2000,b.duration*1000+1200)","Math.max(2000,(b.duration+(e?e.duration+.25:0))*1000+1200)"],
 ["popup();render();clockTimer=","popup();render();narrate('bridge');clockTimer="],
 ["stopClock();restoreCards();state=reducer","stopClock();stopAudio();restoreCards();state=reducer"],
 ["cursor=0;render();if(state==='narrating')return true;","cursor=0;render();if(state==='narrating'){narrate('narratorLine');return true}"],
 ["api.save(outcome,cfg.id);render();return}","api.save(outcome,cfg.id);render();narrate(outcome);return}"],
 ["'Say the line yourself, or continue silently. Your microphone is not captured.'","'Hear your tutor say the line, then say it yourself and continue. Your microphone is not captured.'"],
 ["latest.castAudio?'Recorded draft':'Caption only'","latest.castAudio?'Recorded draft':StudioVoices.cast(latest.id)?'English voice only, local recording missing':'Caption only'"],
 ["portraitClock=0,sequence=''","portraitClock=0,phase='',sequence=''"],
 ["voiceCount,actors:","voiceCount,voicePhase:phase,narratorSrc:narratorAudio?.getAttribute('src')||null,level:gain?.gain.value??null,actors:"],
 ["['Return to perch study','@perch-med-back','Keep room']","['English voices: '+(StudioVoices.enabled?'on':'off'),'@perch-med-english','After the local language'],['Return to perch study','@perch-med-back','Keep room']"],
 ["if(action==='narrator-play')","if(action==='english'){StudioVoices.toggle();return true}if(action==='narrator-play')"],
 ["get signature(){return [state,","get signature(){return [StudioVoices.enabled,state,"]]);
// ---- Peace Commons
patch('dist/peace-commons.js',[
 ["async function play(url,side,t){","async function play(url,side,t,level=1){"],
 ["a.volume=.86;","a.volume=.86*level;"],
 ["if(key)await play(spoken[key].url,side,t);else await delay(4200,t);","const eng=StudioVoices.peace(key,text);if(key){await play(spoken[key].url,side,t);if(t!==token)return false;if(eng)await play(eng,side,t,StudioVoices.LOW)}else if(eng)await play(eng,side,t);else await delay(4200,t);"],
 ["latest={side,line:item?.line||text,english:item?.english||'',url:item?.url||''}","latest={side,line:item?.line||text,english:item?.english||'',url:item?.url||StudioVoices.peace(key,text)||'',englishOnly:!key}"],
 ["latest?.url?'Recorded speech","latest?.englishOnly&&latest.url?'English voice only · local-language line awaits a native speaker':latest?.url?'Recorded speech"],
 ["draw();timer=setInterval(()=>{if(t!==token){clear","draw();{const n=StudioVoices.narrator('peace_prompt');if(n)play(n,'narrator',t)}timer=setInterval(()=>{if(t!==token){clear"],
 ["else await delay(4200,t);if(t!==token)return false}return true}","else await delay(4200,t);if(t!==token)return false}return true}",0],
 ["localStorage.setItem('palace-peace-outcomes-v59',JSON.stringify(h.slice(-50)))}catch{}draw()}","localStorage.setItem('palace-peace-outcomes-v59',JSON.stringify(h.slice(-50)))}catch{}draw();{const n=StudioVoices.narrator('peace_'+branch);if(n)play(n,'narrator',t)}}"],
 ["finish('intervened',t)});}return true}","finish('intervened',t)});}else{const n=StudioVoices.narrator('peace_line');if(n)play(n,'narrator',t);else cancelAudio()}return true}"],
 ["'Say this line yourself, then select Continue.","'Hear your tutor say this line, say it yourself, then select Continue."],
 ["speaker,latest,narratorLoaded","speaker,latest,playing,audioSrc:activeAudio?.getAttribute('src')||null,audioVolume:activeAudio?.volume??null,narratorLoaded"]].filter(r=>r[2]!==0));
// ---- room stories
patch('dist/perch-projects.js',[
 ["await audio.play();status((keepStory","if(keepStory){const own=audio,n=StudioVoices.story(room().id);if(n)own.onended=()=>{if(audio===own)tellStory(n,StudioVoices.LOW)}}await audio.play();status((keepStory"],
 [" function story(){"," function tellStory(src,level=1){stop();let a=new Audio(src);audio=a;a.volume=Number($('speechVolume')?.value||85)/100*level;a.play().catch(()=>status('Audio did not start. Try Hear again.'));return true}\n function story(){"],
 ["else status(r.story+' · This reflection has no exact recording.');return true}","else{const n=StudioVoices.story(r.id);if(n)tellStory(n);status(r.story)}return true}"],
 ["quiz,propIndex,","quiz,audioSrc:audio?.getAttribute?.('src')||null,audioVolume:audio?.volume??null,propIndex,"]]);
// ---- page, offline cache, server
patch('dist/index.html',[
 ['V80 | Living Characters','V80A | Studio Voices'],
 ['<script src="tour-guide-data.js">','<script src="studio-voices-data.js"></script><script defer src="studio-voices.js"></script><script src="tour-guide-data.js">'],
 ['Narration: offline synthetic English + existing regional word recordings.','Announcements: local language first (draft, native review pending), then quieter English by your tutor voice.']]);
const swap=s=>s.replaceAll('memory-walks-city-v80-unified-1','memory-walks-city-v80a-1').replaceAll('memory-walks-city-v80-','memory-walks-city-v80a-').replaceAll('__offline-ready-v80','__offline-ready-v80a');
let sw=fs.readFileSync(SRC+'dist/sw.js','utf8'),m=sw.match(/URLS=(\[[\s\S]*?\]);/),urls=[...new Set(JSON.parse(m[1]).concat('./studio-voices-data.js','./studio-voices.js',files))];
const gone=!WRITE?[]:urls.filter(u=>!fs.existsSync(DST+'dist/'+decodeURI(u.slice(2))));if(gone.length)throw Error('Offline list has missing files: '+gone.slice(0,3));if(urls.some(u=>/real-voice|salauat-vc|private-voice/i.test(u)))throw Error('Private voice in offline list');
fs.writeFileSync(DST+'dist/sw.js',swap(sw.replace(m[0],()=>'URLS='+JSON.stringify(urls)+';')));
for(const f of ['offline-cache.js','offline-prep.html'])fs.writeFileSync(DST+'dist/'+f,swap(fs.readFileSync(SRC+'dist/'+f,'utf8')));
patch('listening-server.py',[["('127.0.0.1',8702)","('127.0.0.1',8703)"]]);
console.log(WRITE?'WRITTEN to '+DST:'PREVIEW ONLY, nothing changed ('+would+' file operations planned). Add --write to apply.');
console.log(files.length,'clips,',urls.length,'offline files; missing:',missing.length?missing.join(' '):'none');
