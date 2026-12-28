'use strict';
window.LivingDialogue=(()=>{
 const $=id=>document.getElementById(id),deck=PalaceDialogueDeck.create(PALACE_DIALOGUE);
 let visible=false,lang='ba',role='guide',topicIndex=0,current=null,who=null;
 function render(){const list=deck.topics(lang,role);$('dialoguePanel').hidden=!visible;$('dialogueLang').value=lang;$('dialogueRole').value=role;const sel=$('dialogueTopic'),old=sel.value;sel.replaceChildren();for(let t of list){let o=document.createElement('option');o.value=t.intent;o.textContent=t.choice;sel.append(o)}if(list.some(x=>x.intent===old))sel.value=old;else if(list[topicIndex])sel.value=list[topicIndex].intent;$('dialogueText').textContent=current?.line||'Choose a conversation topic.';$('dialogueEnglish').textContent=current?.english||'';$('dialogueStatus').textContent=current?(deck.available(current)?'Recorded take '+current.take+' of 3 • computer voice, draft wording':'Take '+current.take+' of 3 • draft caption, matching recording not yet supplied'):'120 recorded lines in five languages, with captions. The wording is still a draft.';$('dialogueRepeat').disabled=!current;$('dialogueCoverage').textContent=deck.coverage().recorded+' / '+deck.coverage().takes+' matching takes available';}
 function open(l=({ufa:'ba',kazan:'tt',tahanan:'tl'}[StreetWalk.city]||'tr'),r='guide'){lang=l;role=r;who=null;visible=true;current=null;topicIndex=0;render();return true}
 function close(){deck.stop();visible=false;current=null;render();return true}
 async function say(intent=$('dialogueTopic').value){current=deck.choose(lang,intent);render();if(!current)return false;if(deck.available(current))await playCurrent();return true}
 async function repeat(){if(!current)return false;render();if(deck.available(current))await playCurrent();return true}
 async function playCurrent(){window.SpeechShelf?.stop();window.TourBus?.interruptNarration?.();window.PeaceCommons?.stopSpeech();let result=await deck.play(current,who);if(!result.played)$('dialogueStatus').textContent='Audio did not start; caption remains. Select Repeat.';return result}
 function resident(city,r,intent,voice=null){let l=({ufa:'ba',kazan:'tt',tahanan:'tl'}[city]||'tr');open(l,r);who=voice;current=deck.choose(l,intent);render();if(current&&deck.available(current))playCurrent();return current}
 function cycleTopic(){const list=deck.topics(lang,role);topicIndex=(topicIndex+1)%Math.max(1,list.length);$('dialogueTopic').value=list[topicIndex]?.intent||'';return say()}
 function changeLanguage(l){deck.stop();lang=l;who=null;current=null;topicIndex=0;render()}
 function changeRole(r){deck.stop();role=r;who=null;current=null;topicIndex=0;render()}
 $('quickDialogue').onclick=()=>open(window.DistrictAtlas?.active?DistrictAtlas.language:undefined);
 $('dialogueClose').onclick=close;$('dialogueSay').onclick=()=>say();$('dialogueRepeat').onclick=repeat;$('dialogueLang').onchange=e=>changeLanguage(e.target.value);$('dialogueRole').onchange=e=>changeRole(e.target.value);$('dialogueFiles').onchange=e=>{let r=deck.registerFiles([...e.target.files]);render();$('dialogueStatus').textContent=r.matched.length+' matched take files; '+r.unknown.length+' unmatched. Audio stays local for this session.'};
 window.addEventListener('pagehide',deck.stop);return {open,close,say,repeat,cycleTopic,resident,stopAudio:deck.stop,get speaking(){return deck.speaking},get info(){return {visible,lang,role,current,coverage:deck.coverage(),topics:deck.topics(lang,role)}}}
})();

