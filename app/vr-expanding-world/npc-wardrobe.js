'use strict';
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.NPCWardrobe=api})(typeof window!=='undefined'?window:globalThis,function(){
 const palettes={
 ufa:['#315a68','#883f46','#415c45','#493c68','#ac8449','#78583c','#326e66','#5b6575'],
 kazan:['#235e60','#773347','#304f73','#6f5336','#826c9c','#ab8b58','#435e48','#a75b4e'],
 tahanan:['#367f89','#b7755f','#627f52','#7e5685','#d1b57d','#4e6c91','#914e66','#50736e']};
 const gold='#d9ba75',cream='#f1e3ca',dark='#303b44',silver='#d8d9d4',boots='#453629';
 const registry=new Map();
 function profile(city,role='',i=0,gender='unspecified',context='resident'){
  const colors=palettes[city]||palettes.ufa, c=colors[((i%colors.length)+colors.length)%colors.length], a=colors[(i+3)%colors.length];
  const heritage=context==='heritage'||context==='guide'||(context==='resident'&&[4,5,13].includes(i))||(context==='walking'&&[6,13].includes(i));
  const female=gender==='woman'||gender==='unspecified'&&i%2===0;
  let p={city,role,context,gender:female?'woman':'man',id:'casual',label:'Everyday layered outfit',color:c,accent:a,leg:dark,shoe:boots,style:'casual',heritage:false};
  function use(id,label,style,opts={}){Object.assign(p,{id,label,style},opts)}
  if(context==='spectator'){use('fan-'+(i%5),city==='tahanan'?'Court supporter outfit':'Hockey supporter outfit','fan',{accent:i%2?cream:gold});return p}
  if(heritage){
   if(city==='ufa'&&female)use('ufa-selter','Heritage-event kuldek and selter','selter',{heritage:true,color:i%2?'#852c41':'#315f55',accent:'#b33c3f',leg:'#443e39'});
   else if(city==='ufa')use('ufa-beshmet','Heritage-event beshmet-style coat','beshmet',{heritage:true,color:c,accent:gold});
   else if(city==='kazan'&&female)use('kazan-kalfak','Heritage-event embroidered dress and kalfak','kalfak',{heritage:true,color:'#26716e',accent:'#752d44'});
   else if(city==='kazan')use('kazan-tubetey','Heritage-event kamzul-style vest and tubetey','tubetey',{heritage:true,color:'#284c48',accent:gold,shoe:'#623b36'});
   else if(female)use('tl-baro-saya',"Heritage-event baro at saya",'barosaya',{heritage:true,color:'#ece0c3',accent:c,leg:'#45384b'});
   else use('tl-barong','Heritage-event embroidered barong','barong',{heritage:true,color:'#e8d8ad',accent:'#ad8857'});
   return p;
  }
  if(/cafe|caf.|baker|vendor|barista/i.test(role))use('work-apron-'+i%3,'Work shirt and apron','apron',{accent:i%2?'#b37b59':cream});
  else if(/nurse/i.test(role))use('nurse','Scrub top and trousers','scrubs',{color:'#548d94',accent:'#d6ece2',leg:'#427d86'});
  else if(/doctor/i.test(role))use('doctor','White coat and shirt','doctor',{color:'#eee9dd',accent:'#76979d',leg:'#4d5867'});
  else if(/teacher|librarian/i.test(role))use(female?'teacher-skirt':'teacher-jacket',female?'Blouse, cardigan and skirt':'Teacher jacket and tie',female?'teachskirt':'jacket',{accent:cream});
  else if(/transit|bus driver/i.test(role))use('transit','Transit uniform and peaked cap','uniform',{color:'#365971',accent:'#e7ce8b'});
  else if(/garden|botanist|craft/i.test(role))use('field-'+i%3,'Practical work vest and boots','field',{accent:'#c4b18d',leg:'#66654d'});
  else if(/student/i.test(role))use('student','Casual shirt, trousers and backpack','student',{accent:a});
  else if(/musician/i.test(role))use('performer','Performance vest and shirt','vest',{accent:gold});
  else if(context==='walking'&&i%4===1||/commuter/i.test(role))use(city==='tahanan'?'rain-jacket':'commuter-coat',city==='tahanan'?'Light rain jacket':'Commuter coat and scarf',city==='tahanan'?'rain':'coat',{accent:cream});
  else if(context==='walking'&&i%4===2||/shopper/i.test(role))use('market-casual','Everyday shopping outfit','market',{accent:a});
  else use('casual-'+i%4,city==='tahanan'?'Light everyday shirt':'Everyday jacket and scarf',city==='tahanan'?'light':'coat');
  return p
 }
 function record(key,p){registry.set(key,{...p,key});return p}
 function reset(){registry.clear()}
 function cap(e,col,head=1.72,brim=false){e('cyl',col,0,head+.035,0,.265,.075,.265);e('sphere',col,0,head+.086,-.012,.245,.125,.245);if(brim)e('box',col,0,head-.002,.138,.235,.035,.115)}
 function decorate(e,p,head=1.72,opt={}){
  const c=p.color,a=p.accent,B=(...z)=>e('box',...z),C=(...z)=>e('cyl',...z),S=(...z)=>e('sphere',...z),K=(...z)=>e('skirt',...z);
  const front=.17,back=-.17;
  function placket(col=cream){B(col,0,1.10,front,.045,.48,.024);for(let j=0;j<4;j++)S(gold,0,1.28-j*.11,front+.026,.032,.032,.022)}
  function vest(col=a){for(const side of [-1,1]){B(col,side*.10,1.13,front,.145,.40,.056);B(col,side*.16,1.10,back,.09,.43,.043);B(gold,side*.035,1.13,front+.033,.024,.39,.018)}}
  function collar(col=cream){for(const s of [-1,1])B(col,s*.065,1.36,.156,.09,.095,.035,s*.5)}
  function belt(col=a){C(col,0,.86,0,.405,.07,.333);B(gold,0,.86,.18,.09,.055,.03)}
  function skirt(col=c,low=.22){K(col,0,(.88+low)/2,0,.69,.88-low,.50);K(a,0,low+.05,0,.70,.075,.51);K(gold,0,low+.11,0,.67,.025,.49);for(let j=0;j<5;j++){const x=(j-2)*.073;B(a,x,.55,.233,.012,.43,.027,j*.07)}}
  function motif(x,y,z,col=gold){S(col,x,y,z,.041,.041,.022);B(col,x-.045,y,z,.045,.014,.016,-.5);B(col,x+.045,y,z,.045,.014,.016,.5)}
  function scarf(col=a){C(col,0,1.40,0,.27,.10,.25);B(col,.10,1.24,.165,.11,.29,.055);B(cream,.10,1.11,.200,.105,.026,.024)}
  function cuffs(col=a){if(!opt.moving)for(const s of [-1,1])C(col,s*.275,.91,.012,.147,.065,.14)}
  function bootsTrim(){if(!opt.moving)for(const s of [-1,1]){C(p.shoe,s*.105,.29,.014,.155,.32,.16);B(a,s*.105,.29,.104,.06,.16,.021);B(gold,s*.105,.38,.104,.12,.03,.022)}}
  switch(p.style){
   case 'selter': skirt(c,.20);vest('#822f39');B('#af3438',0,1.12,.218,.23,.39,.055);for(let j=0;j<4;j++)for(let k=0;k<3;k++)S((j+k)%3?silver:'#e1b859',(k-1)*.073,1.25-j*.085,.256,.050,.05,.021);C('#b64744',0,head+.04,-.02,.285,.13,.28);S('#b64744',0,head-.12,-.10,.28,.38,.15);belt(gold);cuffs(gold);bootsTrim();break;
   case 'kalfak':skirt(c,.15);vest('#4b5755');for(let j=0;j<3;j++)motif(0,1.28-j*.13,.24);C(a,.005,head+.035,-.008,.245,.10,.235);S(a,0,head+.10,-.018,.235,.15,.225);C(gold,0,head-.004,0,.249,.025,.242);motif(0,head+.045,.119);cuffs(gold);bootsTrim();break;
   case 'beshmet':K(c,0,.61,0,.55,.47,.38);placket(gold);collar(gold);belt('#603e33');cap(e,a,head);cuffs(gold);bootsTrim();break;
   case 'tubetey':vest('#2a403d');placket(gold);belt(a);cap(e,'#375b46',head);C(gold,0,head-.002,0,.272,.025,.263);motif(0,head+.045,.132);cuffs(gold);bootsTrim();break;
   case 'barosaya':skirt(a,.20);for(const s of [-1,1]){S(cream,s*.245,1.24,0,.27,.29,.285);B(gold,s*.135,1.34,.175,.085,.035,.024)}B('#caa77b',0,1.18,.201,.27,.18,.053);motif(0,1.20,.237,'#b59663');belt(gold);break;
   case 'barong':K(c,0,.84,0,.45,.24,.32);placket('#af9367');collar(cream);for(const s of [-1,1])for(let j=0;j<3;j++)motif(s*.10,1.27-j*.13,.192,'#bea37b');cuffs(cream);break;
   case 'apron':B(a,0,1.10,.185,.32,.49,.055);B('#76523e',0,.94,.222,.23,.125,.032);for(const s of [-1,1])B(a,s*.105,1.34,.144,.047,.20,.032);cuffs(cream);break;
   case 'doctor':K(c,0,.68,0,.55,.51,.38);collar(a);B('#b8c6c5',-.12,1.17,.194,.09,.068,.026);placket(a);break;
   case 'scrubs':collar('#bedad7');B('#c9dddd',-.12,1.16,.177,.115,.078,.025);B('#a0c7c6',0,.87,.17,.29,.055,.02);break;
   case 'teachskirt':skirt(a,.36);vest(c);collar(cream);belt(dark);break;
   case 'jacket':vest(c);collar(cream);B(a,0,1.13,.21,.062,.32,.038);break;
   case 'uniform':placket(cream);collar(a);cap(e,c,head,true);B(a,0,head+.04,.14,.079,.045,.022);for(const s of [-1,1])B(a,s*.15,1.37,0,.115,.043,.19);break;
   case 'field':vest(a);for(const s of [-1,1])B('#6f6651',s*.105,1.01,.227,.113,.132,.026);if(p.city==='tahanan')cap(e,'#d2bb90',head,true);break;
   case 'student':B(a,0,1.13,back-.075,.34,.40,.18);for(const s of [-1,1])B(a,s*.12,1.15,.175,.04,.39,.034);break;
   case 'rain':K(c,0,.84,0,.47,.23,.36);S(c,0,1.43,-.13,.31,.21,.18);placket(cream);break;
   case 'coat':K(c,0,.72,0,.49,.37,.36);placket(a);scarf(a);cap(e,a,head);break;
   case 'market':vest(c);B(a,.35,.70,.05,.20,.25,.17);B(cream,.35,.84,.05,.13,.035,.13);break;
   case 'vest':vest(a);placket(cream);break;
   default:collar(a);B(a,-.10,1.15,.181,.11,.075,.027)
  }
 }
 function full(e,p,i=0){const c=p.color,s=['#c99570','#e2b68c','#a97659','#bd896e'][i%4];for(const side of [-1,1]){e('cyl',p.leg,side*.105,.43,0,.13,.77,.14);e('box',p.shoe,side*.105,.07,.06,.18,.14,.31);e('cyl',c,side*.245,1.11,0,.14,.42,.14,-side*.12);e('sphere',s,side*.26,.84,.03,.12,.16,.12)}e('cyl',c,0,1.06,0,.40,.61,.29);e('sphere',c,0,1.29,0,.43,.20,.30);e('cyl',s,0,1.42,0,.13,.16,.14);e('sphere',s,0,1.61,.02,.24,.30,.24);e('sphere','#40332d',0,1.72,-.025,.25,.13,.24);for(const side of [-1,1])e('sphere','#352f2d',side*.051,1.64,.135,.022,.023,.016);decorate(e,p,1.73)}
 function fan(e,p){const c=p.color;const a=p.accent;e('box',a,0,.50,.215,.30,.075,.033);e('box',a,0,.21,.215,.30,.045,.033);e('box',a,0,.42,-.215,.31,.075,.032);if(p.id.endsWith('0')||p.id.endsWith('2'))cap(e,c,.89,true);else if(p.id.endsWith('1'))e('cyl',a,0,.92,0,.28,.10,.28);else e('box',a,.10,.62,.20,.095,.22,.04)}
 return {profile,record,reset,decorate,full,fan,get info(){const list=[...registry.values()];return{count:list.length,heritage:list.filter(p=>p.heritage).length,styles:[...new Set(list.map(p=>p.id))],people:list}}};
});
