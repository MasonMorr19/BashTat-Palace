/* The Road to Peace: what is taught, in what order, and how progress is kept. No drawing here, so it can be tested alone. */
(function(root){
'use strict';
const DAY=864e5,STEPS=[1,2,4,8,16];
const w=id=>({id}),say=(t,right)=>({text:t,right});
function gates(NET){
 const F=NET.ff;
 return[
 {id:'river',name:'Шүлгәнташ',place:"Shulgan-Tash · Crow's Archive",lang:'ba',idea:'Meet three Bashkort words. Listen first, then find them.',rounds:[
  {type:'meet',word:'ba:һыу',note:'Water. Say it with a breath at the start: һ.'},
  {type:'meet',word:'ba:йондоҙ',note:'Star. The ҙ at the end is soft, like "th" in "this".'},
  {type:'meet',word:'ba:икмәк',note:'Bread. Every road needs some.'},
  {type:'pick',hear:'ba:йондоҙ',ask:'Listen. Which word did you hear?',opts:['ba:һыу','ba:йондоҙ','ba:икмәк'],ok:'ba:йондоҙ',hide:true},
  {type:'pick',ask:'Which one means water?',opts:['ba:икмәк','ba:йондоҙ','ba:һыу'],ok:'ba:һыу',hide:true},
  {type:'pick',hear:'ba:икмәк',ask:'Listen. Which word did you hear?',opts:['ba:икмәк','ba:һыу','ba:йондоҙ'],ok:'ba:икмәк',hide:true}]},
 {id:'kazan',name:'Казан',place:'Kazan · the Tatar cousins',lang:'tt',idea:'Tatar is a close cousin of Bashkort. You can already guess its words.',rounds:[
  {type:'pick',from:'ba:һыу',ask:'You know һыу, water. Find its Tatar cousin.',opts:['tt:йолдыз','tt:су','tt:өмет'],ok:'tt:су',hide:true},
  {type:'pick',from:'ba:йондоҙ',ask:'You know йондоҙ, star. Find its Tatar cousin.',opts:['tt:икмәк','tt:су','tt:йолдыз'],ok:'tt:йолдыз',hide:true},
  {type:'pick',from:'ba:икмәк',ask:'And bread? One of these did not change at all.',opts:['tt:икмәк','tt:йолдыз','tt:тынычлык'],ok:'tt:икмәк',hide:true}]},
 {id:'istanbul',name:'İstanbul',place:'Istanbul · the Turkish cousins',lang:'tr',idea:'Same family, new alphabet. Sound the word out and the cousin appears.',rounds:[
  {type:'pick',from:'tt:су',ask:'су is water. Find the Turkish cousin.',opts:['tr:ekmek','tr:su','tr:kuş'],ok:'tr:su',hide:true},
  {type:'pick',from:'tt:йолдыз',ask:'йолдыз is star. Find the Turkish cousin.',opts:['tr:yıldız','tr:kitap','tr:su'],ok:'tr:yıldız',hide:true},
  {type:'pick',hear:'tr:ekmek',ask:'Listen. What does this Turkish word mean?',opts:[say('water'),say('bread',true),say('star')]}]},
 {id:'sound',name:'Ике Фонтан',place:'Two Fountains · the Sound Gate',lang:'ba',idea:'One rule opens many words: Bashkort һ at the start is often с in Tatar and s in Turkish.',rounds:[
  {type:'show',words:['ba:һыу','tt:су','tr:su'],note:'Water three ways: һыу, су, su. Watch the first sound: һ, с, s.'},
  {type:'show',words:['ba:һүҙ','tt:сүз','tr:söz'],note:'The word for "word": һүҙ, сүз, söz. The same change again.'},
  {type:'pick',from:'ba:һорау',ask:'New word: һорау, question. Use the rule. What is it in Tatar?',opts:['tt:тау','tt:сорау','tt:кош'],ok:'tt:сорау',hide:true}]},
 {id:'mirror',name:'Ağrı Dağı',place:'The Mirror · false friends',lang:'tr',idea:'Some cousins look alike and mean something else. Guess, then remember the surprise.',rounds:[
  {type:'pick',from:F[0].a,hear:F[0].a,ask:`Bashkort ейән is a grandson. Turkish yeğen is its cousin. What does yeğen mean?`,opts:[say('grandson'),say(F[0].tr,true),say('uncle')]},
  {type:'pick',from:F[1].a,hear:F[1].a,ask:'Bashkort эйе means yes. Its Turkish cousin is iyi. What does iyi mean?',opts:[say('yes'),say('no'),say(F[1].tr,true)]},
  {type:'pick',from:F[2].a,hear:F[2].a,ask:'Bashkort арба is a cart. What is Turkish araba today?',opts:[say(F[2].tr,true),say('horse'),say('cart only')]},
  {type:'pick',from:F[3].a,hear:F[3].a,ask:'Bashkort яҙ is spring. Turkish yaz is its cousin. Which season is yaz?',opts:[say('winter'),say(F[3].tr,true),say('spring')]}]},
 {id:'train',name:'Ночной поезд',place:'The Night Train · words that crossed over',lang:'ru',idea:'Some everyday Russian words rode in from Turkic neighbors long ago. Listen for the cousin inside.',rounds:[
  {type:'show',words:['ru:туман','tt:томан','tr:duman'],note:'Fog in Russian and in Tatar. In Turkish it became smoke. Look out of the window: can you tell which is which?'},
  {type:'pick',from:'ru:деньги',ask:'деньги is money. Find its Bashkort cousin, a silver coin.',opts:['ba:балыҡ','ba:тәңкә','ba:китап'],ok:'ba:тәңкә',hide:true},
  {type:'pick',from:'ru:кирпич',ask:'кирпич is a brick. Which Turkish word is its cousin?',opts:['tr:kitap','tr:kerpiç','tr:kuş'],ok:'tr:kerpiç',hide:true,why:'kerpiç is a brick made of mud.'},
  {type:'show',words:['tr:kara','tr:taş'],note:'Two Turkish words: kara, black. taş, stone. Keep them for the next question.'},
  {type:'pick',word:'ru:карандаш',hear:'ru:карандаш',ask:'Russian карандаш is thought to come from "black stone". What is it?',opts:[say('a pencil',true),say('a tunnel'),say('a winter night')]}]},
 {id:'meeting',name:'Ямантау',place:'Yamantau · walk the net',lang:'ba',idea:'Words in the net hold hands. Follow real links, and when there is no link, look for a place.',rounds:[
  {type:'pick',from:'ba:икмәк',ask:'Bread is linked to one of these in the net. Which one belongs with bread?',opts:['ba:тормош','ba:ҡош','ba:китап'],ok:'ba:тормош',why:'тормош is life. In the net, bread and life sit side by side.'},
  {type:'pick',from:'ba:йондоҙ',ask:'Star is linked to one of these. What does a star give a traveller?',opts:['ba:балыҡ','ba:өмөт','ba:һорау'],ok:'ba:өмөт',why:'өмөт is hope.'},
  {type:'meet',word:'ba:тыныслыҡ',note:'Peace. It has no direct link to star. So how can they meet?'},
  {type:'pick',from:'ba:йондоҙ',ask:'Star and peace are kept together in one place. Which place?',opts:[NET.wrong[0],NET.cave,NET.wrong[1]],ok:NET.cave,why:'Shulgan-Tash cave. Words that never touch can meet in a place. That is what a memory palace is for.'}]},
 {id:'peace',name:'Тыныслыҡ',place:'The Peace Gate',lang:'ba',idea:'First, what you carried here. Then one root, and the word we came for.',rounds:[
  {type:'recall',n:5},
  {type:'all',ask:'One old root, S-L-M: peace, safety, wholeness. Four of these grew from it. Find them by ear and eye.',opts:['ba:сәләм','tt:сәлам','tr:selam','tl:salamat','ba:һыу','tr:ekmek'],ok:NET.slm,why:'A greeting in three languages, and thank you in Tagalog. All from one root about peace.'},
  {type:'circle',words:['ba:тыныслыҡ','tt:тынычлык','tr:barış','ru:мир','tl:kapayapaan'],ask:'Light the circle. Touch each lantern and say peace with it.'}]}
 ]}
const LEARN={river:['ba:һыу','ba:йондоҙ','ba:икмәк'],kazan:['tt:су','tt:йолдыз','tt:икмәк'],istanbul:['tr:su','tr:yıldız','tr:ekmek'],sound:['ba:һүҙ','ba:һорау','tt:сорау'],mirror:['ba:ейән','ba:эйе','ba:яҙ'],train:['ru:туман','ru:деньги','ru:карандаш'],meeting:['ba:тормош','ba:өмөт','ba:тыныслыҡ'],peace:['ba:сәләм','tt:тынычлык','tr:barış']};
const fresh=()=>({v:1,gate:0,done:[],cards:{},flight:0,jeep:0});
function load(text){try{const s=JSON.parse(text);if(s&&s.v===1&&Array.isArray(s.done)&&s.cards&&typeof s.cards==='object'){s.gate=Math.max(0,Math.min(7,s.gate|0));/* a traveller from before the Night Train */if(s.gate>5&&!s.done.includes('train'))s.gate=5;return Object.assign(fresh(),s)}}catch(e){}return fresh()}
const day=t=>{const d=new Date(t);return Math.round(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/DAY)};
/* A word starts at step 0. Right moves it up, wrong sends it back to tomorrow. 1, 2, 4, 8, 16 days. */
function mark(s,id,right,now){const t=day(now),c=s.cards[id];if(!c)s.cards[id]={box:0,due:t+1};else if(!right)s.cards[id]={box:0,due:t+1};else if(c.due<=t){const b=Math.min(c.box+1,STEPS.length-1);s.cards[id]={box:b,due:t+STEPS[b]}}return s.cards[id]}
const due=(s,now)=>Object.keys(s.cards).filter(k=>s.cards[k].due<=day(now));
function shuffle(a,rnd=Math.random){a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
/* Recall: show the word, choose its meaning. Wrong answers are meanings of other words the learner met, never the same meaning. */
function recall(NET,ids,pool,rnd=Math.random){return ids.map(id=>{const g=NET.nodes[id].g,seen=new Set([g]),wrong=[];for(const p of shuffle(pool,rnd)){const q=NET.nodes[p].g;if(!seen.has(q)&&!same(q,g)){seen.add(q);wrong.push(q)}if(wrong.length===2)break}return{type:'pick',word:id,hear:id,ask:`What does ${NET.nodes[id].t} mean?`,opts:shuffle([say(g,true),...wrong.map(x=>say(x))],rnd)}})}
const parts=g=>g.toLowerCase().split(/[;,/()]/).map(x=>x.trim()).filter(Boolean);
function same(a,b){const B=new Set(parts(b));return parts(a).some(x=>B.has(x))}
/* Steps to peace from every word, for the compass in free flight. */
function compass(NET,goal){const back={};for(const a in NET.edges)for(const[b]of NET.edges[a])(back[b]=back[b]||[]).push(a);const d={[goal]:0},q=[goal];while(q.length){const u=q.shift();for(const v of back[u]||[])if(!(v in d)){d[v]=d[u]+1;q.push(v)}}return d}
/* The jeepney ride: the traveller's lines are the learner's turn. */
function ride(NET,rnd=Math.random){const J=NET.jeep,mine=J.filter(x=>x.who==='passenger');return J.map((l,i)=>{if(l.who!=='passenger')return{line:l};const wrong=[];for(const o of shuffle(mine,rnd))if(o.t!==l.t&&!(polite(o)&&polite(l))&&!wrong.some(x=>x.t===o.t))if(wrong.push(o)===2)break;return{line:l,opts:shuffle([l,...wrong],rnd)}})}
const polite=l=>/salamat/i.test(l.t);
const api={gates,LEARN,fresh,load,mark,due,day,shuffle,recall,same,compass,ride,STEPS};
if(typeof module!=='undefined')module.exports=api;root.JOURNEY=api;
})(typeof window!=='undefined'?window:globalThis);
