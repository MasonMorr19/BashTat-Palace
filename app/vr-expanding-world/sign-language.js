'use strict';
// Working educational translations, original original-style civic signs.
// Geographic names and short vocabulary, not actual surveyed municipal signage.
window.SignLanguage=(()=>{
 const T=THREE;
 const venueWords={
  ufa:{Arena:['БОҘ ҺАРАЙЫ','ЛЕДОВЫЙ ДВОРЕЦ','ICE ARENA'],Gallery:['МУЗЕЙ','МУЗЕЙ','HERITAGE GALLERY'],School:['МӘКТӘП','ШКОЛА','LANGUAGE SCHOOL']},
  kazan:{Arena:['БОЗ САРАЕ','ЛЕДОВЫЙ ДВОРЕЦ','ICE ARENA'],Gallery:['МУЗЕЙ','МУЗЕЙ','HERITAGE GALLERY'],School:['МӘКТӘП','ШКОЛА','LANGUAGE SCHOOL']},
  tahanan:{Arena:['BULWAGANG PALAKASAN','SPORTS HALL'],Gallery:['MUSEO','HERITAGE GALLERY'],School:['PAARALAN','LANGUAGE SCHOOL']}
 };
 const shopWords={
  'Tea stall':['Сәй','Чәй','Чай','Tsaa','Tea stall'],
  'Book kiosk':['Китап','Китап','Книги','Aklat','Book kiosk'],
  'Market stall':['Баҙар','Базар','Рынок','Palengke','Market stall'],
  'Waiting shelter':['Туҡталыш','Тукталыш','Остановка','Hintayan','Waiting shelter'],
  'Flower garden':['Баҡса','Бакча','Сад','Hardin','Flower garden'],
  'Water & rest':['Һыу','Су','Вода и отдых','Tubig at pahinga','Water & rest'],
  'Neighborhood porch':['Өй','Өй','Дом','Bahay','Neighborhood porch']
 };
 const stops={
  ufa:[['Өфө','Уфа','Arrival'],['Ҡапҡа','Ворота','Gate'],['Юл','Дорожка','Path'],['Үҙәк','Центр','Heart'],['Яҡын','Близко','Close'],['Тыңлау','Слушать','Listen'],['Күҙәтеү','Смотровая площадка','Lookout']],
  kazan:[['Казан','Казань','Arrival'],['Капка','Ворота','Gate'],['Юл','Дорожка','Path'],['Үзәк','Центр','Heart'],['Якын','Близко','Close'],['Тыңлау','Слушать','Listen'],['Күзәтү','Смотровая площадка','Lookout']],
  tahanan:[['Tahanan'],['Ilog'],['Palengke'],['Liwasan'],['Kusina'],['Hardin'],['Tanawin']]
 };
 const interiors={
  'EXIT':['СЫҒЫУ','ЧЫГУ','ВЫХОД','LABAS','EXIT'],
  'TICKETS':['БИЛЕТТАР','БИЛЕТЛАР','БИЛЕТЫ','TIKET','TICKETS'],
  'CONCOURSE':['ЗАЛ','ЗАЛ','ФОЙЕ','PASILYO','CONCOURSE'],
  'HERITAGE GALLERY':['МУЗЕЙ','МУЗЕЙ','МУЗЕЙ','MUSEO','HERITAGE GALLERY'],
  'TODAY’S LESSON':['ДӘРЕС','ДӘРЕС','УРОК','ARALIN','TODAY’S LESSON'],
  'CLASSROOM':['КЛАСС','СЫЙНЫФ','КЛАСС','SILID-ARALAN','CLASSROOM'],
  'PRACTICE SCORE':['КҮНЕГЕҮ','КҮНЕГҮ','ТРЕНИРОВКА','ENSAYO','PRACTICE SCORE'],
  'COURT SCORE':['ИҪӘП','ИСӘП','СЧЁТ','ISKOR','COURT SCORE']
 };
 const roles={'Café owner':'Владелец кафе','Baker':'Пекарь','Female teacher':'Учительница','Male teacher':'Учитель','Market vendor':'Продавец','Craftsperson':'Мастер','Transit attendant':'Дежурная','Bus driver':'Водитель автобуса','Gardener':'Садовник','Botanist':'Ботаник','Nurse':'Медсестра','Doctor':'Врач','Librarian':'Библиотекарь','Musician':'Музыкант'};
 const regionRole={'Female teacher':['Уҡытыусы','Укытучы'],'Male teacher':['Уҡытыусы','Укытучы'],'Librarian':['Китапханасы','Китапханәче']};
 function regional(city,words){if(!words)return [];return city==='tahanan'?[words[3],words[4]]:city==='kazan'?[words[1],words[2],words[4]]:[words[0],words[2],words[4]];}
 function venue(city,key){return (venueWords[city]||venueWords.ufa)[key]||[key];}
 function shop(city,key){const rows=regional(city,shopWords[key]);return rows.length?rows:[key];}
 function stop(city,i,label){const a=stops[city]?.[i];return a?(city==='tahanan'?[a[0],label]:a):[label];}
 function interior(city,key){const a=regional(city,interiors[key]);return a.length?a:[key];}
 function role(city,key){if(city==='tahanan')return key==='Female teacher'||key==='Male teacher'?'Guro':key;const r=regionRole[key];return (r?r[city==='kazan'?1:0]+' · ':'')+(roles[key]||key);}
 function paint(g,w,h,rows,opts={}){
  rows=rows.filter(Boolean);const accent=opts.accent||'#dbe6e3',bg=opts.theme==='school'?'#294b42':'#173c5a';g.fillStyle=bg;g.fillRect(0,0,w,h);
  g.strokeStyle='#f1f0e8';g.lineWidth=Math.max(3,w*.008);g.strokeRect(w*.013,h*.035,w*.974,h*.93);
  let left=w*.065,right=w*.94;const icon=opts.icon;
  if(icon){const x=w*.035,y=h*.12,iw=w*.145,ih=h*.76;g.fillStyle=accent;g.fillRect(x,y,iw,ih);g.fillStyle=bg;g.strokeStyle=bg;g.lineWidth=w*.009;
   const cx=x+iw/2,cy=y+ih/2;
   if(/arena|sports/i.test(icon)){g.beginPath();g.ellipse(cx,cy,iw*.29,ih*.21,0,0,Math.PI*2);g.stroke();g.fillRect(cx-iw*.025,cy-ih*.21,iw*.05,ih*.42);}
   else if(/gallery|museum/i.test(icon)){g.beginPath();g.moveTo(cx-iw*.35,cy-ih*.12);g.lineTo(cx,cy-ih*.29);g.lineTo(cx+iw*.35,cy-ih*.12);g.closePath();g.fill();for(const a of [-.24,0,.24])g.fillRect(cx+iw*a-iw*.04,cy-ih*.10,iw*.08,ih*.31);g.fillRect(cx-iw*.35,cy+ih*.20,iw*.70,ih*.07);}
   else if(/school|book/i.test(icon)){g.strokeRect(cx-iw*.30,cy-ih*.22,iw*.60,ih*.44);g.beginPath();g.moveTo(cx,cy-ih*.22);g.lineTo(cx,cy+ih*.22);g.stroke();}
   else if(/shelter|bus/i.test(icon)){g.fillRect(cx-iw*.31,cy-ih*.23,iw*.62,ih*.40);g.fillStyle=accent;g.fillRect(cx-iw*.25,cy-ih*.17,iw*.5,ih*.14);g.fillStyle=bg;for(const a of [-.20,.20]){g.beginPath();g.arc(cx+iw*a,cy+ih*.18,iw*.08,0,Math.PI*2);g.fill();}}
   else if(/tea|cafe/i.test(icon)){g.fillRect(cx-iw*.25,cy-ih*.08,iw*.43,ih*.30);g.strokeRect(cx+iw*.17,cy-ih*.02,iw*.13,ih*.14);}
   else{g.beginPath();g.arc(cx,cy,iw*.26,0,Math.PI*2);g.fill();}
   left=w*.21;
  }
  const footer=opts.footer||'',usable=h*(footer?.71:.84),top=h*.075,step=usable/(rows.length||1);
  for(let i=0;i<rows.length;i++){const first=i===0,fs=Math.min(step*(first?.72:.56),h*.29);g.textAlign='left';g.textBaseline='middle';g.font=(first?'700 ':'500 ')+fs+'px Arial, sans-serif';g.fillStyle=i===rows.length-1&&rows.length>1?'#dce7e9':'#ffffff';g.fillText(rows[i],left,top+step*(i+.53),right-left);}
  if(footer){g.strokeStyle='#a7c1cf';g.lineWidth=2;g.beginPath();g.moveTo(left,h*.81);g.lineTo(right,h*.81);g.stroke();g.fillStyle=accent;g.font='500 '+h*.10+'px Arial, sans-serif';g.fillText(footer,left,h*.89,right-left);}
 }
 function facade(parent,v,built,city){const kind=['Arena','Gallery','School'][v.kind],c=document.createElement('canvas');c.width=1024;c.height=384;paint(c.getContext('2d'),c.width,c.height,venue(city,kind),{icon:kind,accent:'#dfd8b5'});const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;const geo=new T.PlaneGeometry(4.6,.68),mat=new T.MeshBasicMaterial({map:tex,toneMapped:false});built.push(tex,geo,mat);const mesh=new T.Mesh(geo,mat);mesh.position.set(0,v.kind===0?4.29:3.37,v.d/2+.19);parent.add(mesh);}
 return {venue,shop,stop,interior,role,paint,facade};
})();
