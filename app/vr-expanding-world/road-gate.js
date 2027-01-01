/* A door between this world and The Road to Peace (road-to-peace/).
   Seven palace rooms hold a lantern that opens their gate on the Road, each city has one by its first memory stop,
   and ?room=<station>&stage=<0-6> brings a traveller back to the right room. Nothing else in the world is changed. */
'use strict';
window.RoadGate=(()=>{
 const T=THREE,$=id=>document.getElementById(id),SAVE='btnet-road-1';
 // gate on the Road -> palace room that already teaches its idea
 const ROOMS=[['station_shulgan_1',6],['st_kul_sharif',0],['istanbul-waterfront',0],['station_two_fountains_1',0],['station_sermenevo_1',1],['',0],['station_yamantau_1',0],['village_evening',6]];
 const NAMES=['Шүлгәнташ','Казан','İstanbul','Ике Фонтан','Ağrı Dağı','Ночной поезд','Ямантау','Тыныслыҡ'];
 const opened=()=>{try{const s=JSON.parse(localStorage.getItem(SAVE));return s&&Array.isArray(s.done)?Math.min(8,s.done.length):0}catch{return 0}};
 const walk=gate=>{window.SpeechShelf?.stop();location.href='road-to-peace/'+(gate===undefined?'':'?gate='+(gate+1))};
 function lantern(parent,id,x,y,z,turn,title,sub,action){
  const c=document.createElement('canvas');c.width=640;c.height=440;const g=c.getContext('2d'),f=g.createRadialGradient(320,220,20,320,220,420);
  f.addColorStop(0,'#fff0cb');f.addColorStop(.6,'#f5c871');f.addColorStop(1,'#c98a34');g.fillStyle=f;g.fillRect(0,0,640,440);g.strokeStyle='#00000018';g.lineWidth=3;for(let i=30;i<440;i+=42){g.beginPath();g.moveTo(0,i);g.lineTo(640,i);g.stroke()}
  g.fillStyle='#1c130a';g.textAlign='center';g.textBaseline='middle';g.font='500 42px "Segoe UI","Noto Sans",sans-serif';g.fillText('Road to Peace',320,82,580);g.font='600 92px Cambria,"Noto Serif",Georgia,serif';g.fillText(title,320,214,580);g.font='500 42px "Segoe UI","Noto Sans",sans-serif';g.fillText(sub,320,354,580);
  const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;const paper=new T.CylinderGeometry(.85,.85,.95,18,1,true,-.72,1.44);paper.translate(0,0,-.85);
  const rim=new T.CylinderGeometry(.88,.88,.06,18,1,false,-.74,1.48);rim.translate(0,0,-.85);const mat=new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,toneMapped:false}),wood=new T.MeshStandardMaterial({color:'#3a2a1e'}),body=new T.Group();
  body.add(new T.Mesh(paper,mat));for(const h of [-.49,.49]){const r=new T.Mesh(rim,wood);r.position.y=h;body.add(r)}
  const e=document.createElement('a-entity');e.id=id;e.classList.add('interactable');e.setAttribute('position',x+' '+y+' '+z);e.setAttribute('rotation','0 '+turn+' 0');e.addEventListener('click',action);
  const mount=()=>e.setObject3D('mesh',body);if(e.hasLoaded)mount();else e.addEventListener('loaded',mount,{once:true});parent.appendChild(e);
  e.addEventListener('removed-road',()=>{tex.dispose();paper.dispose();rim.dispose();mat.dispose();wood.dispose()});return e;
 }
 const drop=e=>{e.emit('removed-road',null,false);if(e.parentNode)e.remove()}; // a closed room has already taken its lantern away
 let inRoom=null,inCity=null,cityKey='';
 function tend(){
  const world=$('world'),street=window.StreetWalk;if(!world||!street?.data)return;
  const n=opened(),root=$('palaceRoom'),info=PalaceRooms.active?PalaceRooms.info:null;
  if(inRoom&&!inRoom.isConnected){drop(inRoom);inRoom=null}
  if(info&&root&&!inRoom){const gate=ROOMS.findIndex(r=>r[0]===info.station);if(gate>=0)inRoom=lantern(root,'roadLanternRoom',4.7,1.75,-.2,-62,NAMES[gate],'Gate '+(gate+1)+' of 8',()=>walk(gate))}
  if(inCity&&(!inCity.isConnected||cityKey!==street.city)){drop(inCity);inCity=null}
  if(!info&&!DistrictAtlas.active&&!inCity){const a=street.data.landmarks[0],s=a.spawn,l=a.look,d=new T.Vector2(l[0]-s[0],l[1]-s[1]);if(d.length()<.001)d.set(0,-1);d.normalize();
   // three steps ahead and beside the path, to the right of where a walker first stands, turned to face them
   const x=s[0]+d.x*3.1-d.y*1.3,z=s[1]+d.y*3.1+d.x*1.3;cityKey=street.city;inCity=lantern(world,'roadLanternCity',x,1.75,z,Math.atan2(s[0]-x,s[1]-z)*180/Math.PI,n===8?'Walk again':n?'Carry on':'Start here',n+' of 8 gates open',()=>walk())}
  const b=$('quickRoad');if(b)b.textContent='Road to Peace · '+n+'/8';
 }
 const near=$('quickRooms');if(near){const b=document.createElement('button');b.id='quickRoad';b.title='Eight gates through the BashTat Net, ending on peace';b.onclick=()=>walk();near.after(b)}
 // Coming back from the Road, or from a link: open the named room once the city has loaded.
 const q=new URLSearchParams(location.search),want=ROOMS.some(r=>r[0]===q.get('room'))||PALACE_ROOMS.some(d=>d.station===q.get('room'))?q.get('room'):null,stage=Math.min(6,Math.max(0,Number(q.get('stage'))||0));let tries=0;
 const back=()=>{if(!want)return;const i=PALACE_ROOMS.findIndex(d=>d.station===want);let ok=false;try{ok=!!window.StreetWalk?.data&&PalaceRooms.visit(i,stage)}catch{}if(ok)history.replaceState(null,'',location.pathname);else if(tries++<80)setTimeout(back,250)};
 const begin=()=>{tend();setInterval(tend,600);back()};document.readyState==='complete'?begin():addEventListener('load',begin);
 return{ROOMS,walk,tend,get opened(){return opened()},get lanterns(){return{room:!!inRoom?.isConnected,city:!!inCity?.isConnected}}};
})();
