// The curator: plain rules, no AI, no network. It notices hard words; the person decides.
(function(root){
const FORGOT=2, SETTLED=2;
// tries: [{w, ok, at}] oldest first. choices: {word:{helper,text,at}} = the picture the learner kept.
function look(w,tries,choice){
  const t=tries.filter(x=>x.w===w&&(!choice||x.at>choice.at));
  const all=tries.filter(x=>x.w===w);
  let run=0;for(let i=t.length-1;i>=0&&t[i].ok;i--)run++;
  const misses=t.filter(x=>!x.ok).length;
  let state;
  if(!all.length)state='new';
  else if(run>=SETTLED)state='settled';
  else if(misses>=FORGOT)state='help';
  else state=choice?'trying':'learning';
  return{w,state,misses,run,seen:all.length,why:state==='help'?`forgotten ${misses} times`+(choice?' since your new picture':''):''};
}
const queue=(words,tries,choices={})=>words.map(w=>look(w,tries,choices[w])).filter(x=>x.state==='help').sort((a,b)=>b.misses-a.misses||a.run-b.run);
// What the agents receive: the word, its room and your ideas. Never dates, names or the full history.
function workOrder(story,tries,choices,ideas,helpers){
  const words=Object.keys(story.words);
  return{kind:'perch-work-order/1',place:story.place,rules:['Write one new draft per helper.','Keep the Bashkort word, its meaning and the recording unchanged.','Mark every sound link as a rough hint.','Drafts only: the learner keeps, changes or drops each one.'],
    words:queue(words,tries,choices).map(q=>({id:q.w,word:story.words[q.w].ba,meaning:story.words[q.w].en,room:story.rooms.find(r=>r.words.includes(q.w)).name,why:q.why,already_tried:Object.values((helpers[q.w]||{})),kept:choices[q.w]?choices[q.w].text:null})),
    ideas:ideas.map(i=>({room:i.room,word:i.word||null,idea:i.text}))};
}
const api={look,queue,workOrder,FORGOT,SETTLED};if(typeof module!=='undefined')module.exports=api;else root.CURATOR=api;
})(typeof window!=='undefined'?window:this);
