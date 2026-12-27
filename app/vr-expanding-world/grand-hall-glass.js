'use strict';
window.GrandHallGlass=(()=>{
 const T=THREE;
 function archPoints(w,h,pointed=true){const r=w/2,rise=Math.min(h*.58,pointed?r*1.32:r),y=h-rise;let p=[[-r,0],[-r,y]];for(let i=1;i<=18;i++){const a=Math.PI-i*Math.PI/3/18;p.push([r+2*r*Math.cos(a),y+rise*Math.sin(a)/(Math.sqrt(3)/2)])}if(!pointed){p=[[-r,0],[-r,y]];for(let i=1;i<=36;i++){const a=Math.PI-i*Math.PI/36;p.push([r*Math.cos(a),y+rise*Math.sin(a)])}}else{for(let i=17;i>=0;i--){const a=Math.PI-i*Math.PI/3/18;p.push([-r-2*r*Math.cos(a),y+rise*Math.sin(a)/(Math.sqrt(3)/2)])}}p.push([r,0]);return p}
 const palette={kazan:['#103e83','#1e73b9','#45b8c9','#f5bf4b','#f5e9bb','#267cae','#154a9c'],ufa:['#17695f','#358f86','#ebaf54','#a83e43','#f4e2ad','#28798a','#245c66'],tahanan:['#1c79a8','#3aa6c9','#f9bf40','#e96565','#f2f2bf','#62a957','#bc4e9b']};
 function paint(city,hero=true){
  const cv=document.createElement('canvas');cv.width=768;cv.height=1024;const g=cv.getContext('2d'),w=cv.width,h=cv.height,colors=palette[city],lead='#27393d';
  const gradient=g.createLinearGradient(0,0,w,h);gradient.addColorStop(0,colors[1]);gradient.addColorStop(.52,colors[0]);gradient.addColorStop(1,colors[2]);g.fillStyle=gradient;g.fillRect(0,0,w,h);
  function polygon(points,fill,stroke=lead,lw=5){g.beginPath();g.moveTo(...points[0]);for(let p of points.slice(1))g.lineTo(...p);g.closePath();g.fillStyle=fill;g.fill();g.lineWidth=lw;g.strokeStyle=stroke;g.stroke()}
  function line(a,b,c=lead,lw=5){g.beginPath();g.moveTo(...a);g.lineTo(...b);g.strokeStyle=c;g.lineWidth=lw;g.stroke()}
  function circle(x,y,r,c){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill();g.lineWidth=5;g.strokeStyle=lead;g.stroke()}
  function petal(cx,cy,a,r1,r2,c,width=.38){const u=[Math.cos(a),Math.sin(a)],v=[-u[1],u[0]],p=(r,s)=>[cx+u[0]*r+v[0]*s,cy+u[1]*r+v[1]*s];g.beginPath();g.moveTo(...p(r1,0));g.bezierCurveTo(...p((r1+r2)/2,width*r2),...p(r2,width*r2*.25),...p(r2,0));g.bezierCurveTo(...p(r2,-width*r2*.25),...p((r1+r2)/2,-width*r2),...p(r1,0));g.closePath();g.fillStyle=c;g.fill();g.lineWidth=5;g.strokeStyle=lead;g.stroke()}
  // Leaded diamond lites or capiz-inspired square panes, individually colored.
  for(let j=-1;j<16;j++)for(let i=-2;i<12;i++){
   const x=i*86+(j%2)*43,y=j*80,col=colors[(Math.abs(i*7+j*3))%colors.length];
   if(city==='tahanan'&&!hero){g.fillStyle=['#f3d49b','#f7e1ae','#d9b986','#f6e6c1'][(Math.abs(i+j*3))%4];g.fillRect(x+3,y+3,80,74);g.strokeStyle='#76543d';g.lineWidth=5;g.strokeRect(x+3,y+3,80,74)}
   else polygon([[x,y-40],[x+43,y],[x,y+40],[x-43,y]],col,lead,4);
  }
  // A repeated border band, geometric floral diamonds; metrical divisions remain crisp.
  for(let j=0;j<10;j++){const y=j*100+55;for(const x of [46,w-46]){polygon([[x,y-37],[x+32,y],[x,y+37],[x-32,y]],colors[3]);polygon([[x,y-17],[x+15,y],[x,y+17],[x-15,y]],colors[4],lead,3)}}
  if(hero){
   const cx=w/2,cy=440;
   circle(cx,cy,287,colors[0]);circle(cx,cy,266,colors[2]);circle(cx,cy,248,colors[0]);
   if(city==='kazan'){
    for(let i=0;i<12;i++){const a=i*Math.PI/6;petal(cx,cy,a,35,241,colors[i%2?3:4],.34);petal(cx,cy,a+Math.PI/12,35,201,colors[2],.2)}
    circle(cx,cy,95,colors[1]);for(let i=0;i<8;i++)petal(cx,cy,i*Math.PI/4,15,89,colors[3],.34);circle(cx,cy,28,colors[4])
   }else if(city==='ufa'){
    for(let i=0;i<8;i++){const a=i*Math.PI/4;polygon([[cx+Math.cos(a)*244,cy+Math.sin(a)*244],[cx+Math.cos(a+.17)*191,cy+Math.sin(a+.17)*191],[cx+Math.cos(a)*147,cy+Math.sin(a)*147],[cx+Math.cos(a-.17)*191,cy+Math.sin(a-.17)*191]],colors[i%2?3:4])}
    circle(cx,cy,151,'#215c54');g.save();g.translate(cx,cy);g.rotate(-.55);g.fillStyle='#e2b763';g.strokeStyle=lead;g.lineWidth=6;g.beginPath();g.roundRect(-19,-139,38,278,13);g.fill();g.stroke();for(let i=0;i<5;i++)circle(0,-68+i*34,5,lead);g.restore();
    for(const [x,y] of [[cx-82,cy-73],[cx+97,cy+53]]){for(let i=0;i<5;i++)petal(x,y,i*Math.PI*2/5,3,38,colors[4],.32);circle(x,y,8,colors[3])}
   }else{
    circle(cx,cy-65,72,colors[3]);for(let i=0;i<12;i++)petal(cx,cy-65,i*Math.PI/6,58,170,colors[3],.22);
    for(const [x,y,c] of [[cx-99,cy+105,colors[3]],[cx+99,cy+101,colors[6]],[cx,cy+175,colors[4]]]){for(let i=0;i<5;i++)petal(x,y,i*Math.PI*2/5,3,68,c,.36);circle(x,y,16,colors[3])}
    for(const [x,y,a] of [[cx-84,cy+166,-2.2],[cx+82,cy+160,-.8]])petal(x,y,a,0,100,colors[5],.28)
   }
   // Tall lower ornamental lites. No text or religious-symbol claims.
   for(let i=0;i<5;i++){const x=100+i*142;polygon([[x,758],[x+58,825],[x,892],[x-58,825]],colors[3]);polygon([[x,783],[x+34,825],[x,867],[x-34,825]],colors[2]);}
  }
  g.strokeStyle='#e9c279';g.lineWidth=14;g.strokeRect(13,13,w-26,h-26);g.strokeStyle=lead;g.lineWidth=6;g.strokeRect(20,20,w-40,h-40);
  const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t
 }
 function window(parent,built,tex,w,h,x,y,z,yaw,pointed=true,tag='glass'){
  const pts=archPoints(w,h,pointed),shape=new T.Shape();shape.moveTo(...pts[0]);for(let p of pts.slice(1))shape.lineTo(...p);shape.closePath();const geom=new T.ShapeGeometry(shape),uv=geom.attributes.uv,pos=geom.attributes.position;
  for(let i=0;i<uv.count;i++)uv.setXY(i,(pos.getX(i)+w/2)/w,pos.getY(i)/h);uv.needsUpdate=true;
  const mat=new T.MeshBasicMaterial({map:tex,side:T.DoubleSide,toneMapped:false});mat.userData.stainedGlass=tag;const mesh=new T.Mesh(geom,mat);mesh.name='Original '+tag+' stained-glass panel';mesh.position.set(x,y,z);mesh.rotation.y=yaw;parent.add(mesh);built.push(geom,mat);return mesh
 }
 function glow(parent,built,city,x,z,w,d){const c=document.createElement('canvas');c.width=512;c.height=512;const g=c.getContext('2d');const col=palette[city];
  for(let j=0;j<8;j++)for(let i=0;i<6;i++){const px=48+i*79+(j%2)*20,py=35+j*61;const color=col[(i+j*3)%col.length],gr=g.createRadialGradient(px,py,2,px,py,42);gr.addColorStop(0,color+'b0');gr.addColorStop(.58,color+'60');gr.addColorStop(1,color+'00');g.fillStyle=gr;g.beginPath();g.ellipse(px,py,42,34,0,0,Math.PI*2);g.fill()}
  const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;const mat=new T.MeshBasicMaterial({map:tex,transparent:true,opacity:.65,depthWrite:false,toneMapped:false,blending:T.AdditiveBlending,polygonOffset:true,polygonOffsetFactor:-2});const geom=new T.PlaneGeometry(w,d);const o=new T.Mesh(geom,mat);o.name='Baked colored stained glass floor light';o.rotation.x=-Math.PI/2;o.position.set(x,.014,z);parent.add(o);built.push(tex,mat,geom);return o
 }
 return {archPoints,paint,window,glow}
})();
