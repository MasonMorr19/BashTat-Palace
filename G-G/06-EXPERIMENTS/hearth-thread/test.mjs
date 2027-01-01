import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
const html=fs.readFileSync(new URL("./index.html",import.meta.url),"utf8");
const model=html.match(/<script id="atlas-model">([\s\S]*?)<\/script>/)[1];
const Atlas=vm.runInNewContext(model+"\nAtlas;");
const now=Date.UTC(2027,0,1),c=Atlas.cards[0],rows=x=>Array.from(x,y=>y.ordinal);
test("seven unique source identities, canonical ordered anchors",()=>{
  assert.equal(Atlas.cards.length,7);
  assert.equal(new Set(Atlas.cards.map(x=>x.id)).size,7);
  assert.equal(new Set(Atlas.cards.map(x=>x.station_id)).size,7);
  assert.deepEqual(rows(Atlas.cards),[1,2,3,4,5,6,7]);
});
test("forward, reverse, alternating and independent random route",()=>{
  let s=Atlas.newState();
  assert.deepEqual(rows(Atlas.queue(s,"produce","place","forward",true,now)),[1,2,3,4,5,6,7]);
  assert.deepEqual(rows(Atlas.queue(s,"produce","place","reverse",true,now)),[7,6,5,4,3,2,1]);
  assert.deepEqual(rows(Atlas.queue(s,"produce","place","alternate",true,now)),[1,3,5,7,2,4,6]);
  assert.notDeepEqual(rows(Atlas.queue(s,"produce","independent","forward",true,now,()=>0)),[1,2,3,4,5,6,7]);
});
test("no place in independent prompts; separate production / comprehension",()=>{
  let a=Atlas.prompts(c,"produce","independent"),b=Atlas.prompts(c,"understand","place");
  assert.equal(a.place,"");
  assert.equal(a.prompt,c.meaning);assert.equal(a.answer,c.word);
  assert.equal(b.place,c.room);assert.equal(b.prompt,c.word);assert.equal(b.answer,c.meaning);
});
test("good due review advances to day, then three days; early practice cannot advance",()=>{
  const s=Atlas.newState(),k=Atlas.key(c.id,"produce","independent");
  Atlas.grade(s,c,"produce","independent","good",false,now,900);
  assert.equal(s.records[k].due,now+Atlas.DAY);
  assert.equal(s.records[k].step,1);
  const early=Atlas.grade(s,c,"produce","independent","good",false,now+1000,500);
  assert.equal(early.scheduled,false);assert.equal(s.records[k].due,now+Atlas.DAY);assert.equal(s.records[k].step,1);
  Atlas.grade(s,c,"produce","independent","good",false,now+Atlas.DAY,1000);
  assert.equal(s.records[k].due,now+4*Atlas.DAY);assert.equal(s.records[k].step,2);
});
test("miss schedules ten minutes; hint caps good to hard",()=>{
 const s=Atlas.newState(),k=Atlas.key(c.id,"produce","place");
 Atlas.grade(s,c,"produce","place","again",false,now,1000);assert.equal(s.records[k].due,now+10*Atlas.MIN);
 let e=Atlas.grade(s,c,"produce","place","good",true,now+10*Atlas.MIN,700);
 assert.equal(e.grade,"hard");assert.equal(s.records[k].due,now+10*Atlas.MIN+Atlas.DAY);
});
test("independent and cued review schedules and directions are isolated",()=>{
 const s=Atlas.newState();Atlas.grade(s,c,"produce","place","good",false,now,100);
 assert.equal(Atlas.queue(s,"produce","place","forward",true,now).length,6);
 assert.equal(Atlas.queue(s,"produce","independent","forward",true,now).length,7);
 assert.equal(Atlas.queue(s,"understand","place","forward",true,now).length,7);
});
test("reload and CSV export omit personal tether text",()=>{
 const s=Atlas.newState();s.tethers[c.id]="private mnemonic";Atlas.grade(s,c,"produce","place","good",false,now,100);
 const recovered=Atlas.load(JSON.stringify(s));assert.equal(recovered.tethers[c.id],"private mnemonic");assert.equal(recovered.events.length,1);
 const csv=Atlas.csv(recovered);assert.ok(csv.startsWith("timestamp,card_id,station_id"));assert.ok(!csv.includes("private mnemonic"));
 assert.equal(Atlas.load("{bad").version,1);
});
test("all review intervals bounded at thirty days",()=>{
 const s=Atlas.newState(),k=Atlas.key(c.id,"produce","place");let when=now;
 for(let i=0;i<12;i++){Atlas.grade(s,c,"produce","place","good",false,when,100);assert.ok(s.records[k].due-when<=30*Atlas.DAY);when=s.records[k].due}
 assert.equal(s.records[k].step,4);
});
test("standalone HTML uses no external script, stylesheet, audio, or image dependency",()=>{
 assert.ok(!/<(?:script|link|img|audio)[^>]+(?:src|href)=["']https?:/i.test(html));
 assert.ok(!/\bfetch\s*\(|\bXMLHttpRequest\b/.test(html));
 assert.ok(/id="answer-block"[^>]*hidden/.test(html));
});

test("UI controller opens independent recall with no map or answer, enforces hint cap and logs",()=>{
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(x=>x[1]);
 class Element{constructor(){this.hidden=false;this.disabled=false;this.value="";this.textContent="";this.attrs={}}setAttribute(k,v){this.attrs[k]=v}removeAttribute(k){delete this.attrs[k]}replaceChildren(){}append(){}}
 const els=Object.fromEntries(ids.map(x=>[x,new Element()]));
 els.direction.value="produce";els.order.value="forward";els.scope.value="due";
 let data=null;const ctx={document:{getElementById:x=>els[x],createElementNS:()=>new Element()},localStorage:{getItem:()=>data,setItem:(k,v)=>{data=v}},performance:{now:()=>10},Date,Math};
 const ui=html.match(/<script id="atlas-ui">([\s\S]*?)<\/script>/)[1];
 vm.runInNewContext(model+"\n"+ui,ctx);
 assert.equal(els.word.textContent,Atlas.cards[0].word);
 els.next.onclick();assert.equal(els.word.textContent,Atlas.cards[1].word);
 els["mode-independent"].onclick();
 assert.equal(els.map.hidden,true);assert.equal(els.place.hidden,true);assert.equal(els["answer-block"].hidden,true);assert.equal(els.answer.textContent,"");
 els["show-hint"].onclick();els.reveal.onclick();
 assert.equal(els["answer-block"].hidden,false);assert.equal(els.good.disabled,true);
 els.good.onclick();assert.equal(JSON.parse(data).events.length,0);
 els.hard.onclick();assert.equal(JSON.parse(data).events.length,1);assert.equal(JSON.parse(data).events[0].grade,"hard");
 assert.equal(els["answer-block"].hidden,true);
});
