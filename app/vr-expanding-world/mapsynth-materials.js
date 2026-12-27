'use strict';
window.MapSynthMaterials=(()=>{
 const T=THREE,cache=new Map();let generation=0,created=0;const names=['worn_asphalt','cobblestone_square','white_stucco','old_stone_wall','grass_ground','forest_floor','pine_bark','cloth_neutral','herringbone','twill','red_plaster_weathered','snow_windpack','rink_ice','leather_neutral','velvet_neutral','carpet_star','carpet_medallion','mural_gilded','mural_vine'];
 function enabled(){return document.getElementById('material52Mode')?.value!=='original'}
 function reset(){generation++;for(const entry of cache.values())for(const t of Object.values(entry.textures))t.dispose();cache.clear();created=0}
 function maps(name,repeat=[1,1]){if(!names.includes(name))throw Error('Unknown MapSynth material '+name);let key=name+'|'+repeat.join(','),entry=cache.get(key);if(entry)return entry.textures;const token=generation;
  entry={name,key,textures:{},loaded:0,failed:0};cache.set(key,entry);
  const files={albedo:'albedo.jpg',normal:'normal.png',roughness:'roughness.png'};
  for(const [kind,file] of Object.entries(files)){
   const t=new T.TextureLoader().load('mapsynth/'+name+'/'+file,()=>{if(token===generation){entry.loaded++;updateStatus()}},undefined,()=>{if(token===generation){entry.failed++;updateStatus()}});
   t.wrapS=t.wrapT=/^(carpet_|mural_)/.test(name)?T.ClampToEdgeWrapping:T.RepeatWrapping;t.repeat.set(...repeat);t.anisotropy=2;if(kind==='albedo')t.colorSpace=T.SRGBColorSpace;entry.textures[kind]=t;
  }return entry.textures
 }
 function make(name,opt={}){
  const m=maps(name,opt.repeat||[1,1]),Ctor=name==='velvet_neutral'&&T.MeshPhysicalMaterial?T.MeshPhysicalMaterial:T.MeshStandardMaterial,mat=new Ctor({color:opt.color||'#ffffff',map:m.albedo,normalMap:m.normal,roughnessMap:m.roughness,normalScale:new T.Vector2(opt.strength??.45,opt.strength??.45),roughness:1,metalness:0,side:opt.double?T.DoubleSide:T.FrontSide,toneMapped:false,polygonOffset:!!opt.offset,polygonOffsetFactor:opt.offset?-1:0,polygonOffsetUnits:opt.offset?-1:0});
  if(name==='velvet_neutral'&&'sheen' in mat){mat.sheen=.42;mat.sheenColor.set('#e0c4c2');mat.sheenRoughness=.72;}mat.userData.mapsynth=name;created++;return mat
 }
 function garment(p,c,y){if(!enabled()||!p)return null;if(c===p.shoe&&y<.7)return 'leather_neutral';if(p.city==='kazan'&&p.heritage&&y>1.61&&[p.accent,'#375b46'].includes(c))return 'velvet_neutral';return [p.color,p.accent,p.leg].includes(c)?'cloth_neutral':null}
 function applyExhibit(root){if(!enabled()||!root)return;root.traverse(o=>{if(!o.isMesh||!o.geometry?.attributes?.uv)return;for(const m of (Array.isArray(o.material)?o.material:[o.material])){if(!m||m.userData?.mapsynth)return;let val=String(m.name||'').toLowerCase(),name=val.includes('velvet')?'velvet_neutral':val.includes('leather')?'leather_neutral':/cloth|textile|weave|straw/.test(val)?'cloth_neutral':null;if(!name)return;const t=maps(name,[3,3]);if(!m.map)m.map=t.albedo;m.normalMap=t.normal;m.roughnessMap=t.roughness;m.roughness=1;m.normalScale?.set(name==='velvet_neutral'?.20:.28,name==='velvet_neutral'?.20:.28);m.userData.mapsynth=name;m.needsUpdate=true}})}
 const stories=[
 ['snow_windpack','Snow','snow','Winter park surfaces: packed grains and relief.'],
 ['rink_ice','Ice','ice','Ice arenas: smooth cold surface, subtle relief.'],
 ['leather_neutral','Leather','leather','Traditional boots and modern footwear.'],
 ['velvet_neutral','Velvet','velvet','Kalfak, tubetey and museum waistcoat textiles.'],
 ['carpet_star','Star carpet','carpet','Original Turkish-inspired carpet design in cultural rooms.'],
 ['carpet_medallion','Medallion carpet','carpet','Original Persian-inspired decorative carpet.'],
 ['mural_gilded','Gilded panel','painting','Original ornamental study, not a historic local artifact.'],
 ['mural_vine','Vine panel','painting','Original decorative floral painting.'],
 ['cobblestone_square','Cobblestone','stone','Sidewalks and paths, stone relief.'],
 ['grass_ground','Grass','grass','Ground cover in warmer seasons.'],
 ['pine_bark','Tree bark','bark','Procedural growth textures on tree trunks.'],
 ['cloth_neutral','Woven cloth','cloth','Tinted fabrics on NPC clothing.']];
 function study(){const select=document.getElementById('material53Study');if(!select)return;const story=stories.find(x=>x[0]===select.value)||stories[0],lang={ufa:'ba',kazan:'tt',tahanan:'tl'}[window.StreetWalk?.city]||'ba',word=window.PALACE_SPEECH?.bank?.find(x=>String(x.gloss).toLowerCase()===story[2])?.words?.[lang];document.getElementById('material53Sample').src='mapsynth/'+story[0]+'/albedo.jpg';document.getElementById('material53Description').textContent=story[1]+': '+story[3];const clip=word&&window.SpeechShelf?.exact(lang,word);document.getElementById('material53Word').textContent=word?word+' = '+story[2]+(clip?' · recorded':' · text only'):'No indexed local word yet for '+story[2]+'.';const btn=document.getElementById('material53Hear');btn.disabled=!clip;btn.onclick=()=>{if(clip)SpeechShelf.playWords([word],lang)}}
 function updateStatus(){let el=document.getElementById('material52Status');if(!el)return;let i=info();if(!enabled()){el.textContent='Original V51 materials active.';return}el.textContent=i.materials.length+' active MapSynth material types · '+i.loaded+'/'+i.requested+' maps loaded'+(i.failed?' · '+i.failed+' errors':'')+' · baked, no live displacement.'}
 function info(){const ar=[...cache.values()];return{enabled:enabled(),materials:[...new Set(ar.map(x=>x.name))],requested:ar.length*3,loaded:ar.reduce((n,x)=>n+x.loaded,0),failed:ar.reduce((n,x)=>n+x.failed,0),created,entries:ar.map(x=>({key:x.key,loaded:x.loaded,failed:x.failed}))}}
 function init(){const sel=document.getElementById('material52Mode');if(!sel)return;const list=document.getElementById('material53Study');for(const row of stories){const o=document.createElement('option');o.value=row[0];o.textContent=row[1];list.append(o)}list.onchange=study;study();try{sel.value=localStorage.getItem('v52-material-mode')==='original'?'original':'baked'}catch{}document.getElementById('material52Apply').onclick=()=>{try{localStorage.setItem('v52-material-mode',sel.value)}catch{}if(window.StreetWalk?.city){const city=StreetWalk.city,target=StreetWalk.target;StreetWalk.loadCity(city);StreetWalk.setTarget(target,true)}updateStatus()}}
 init();return {get enabled(){return enabled()},maps,make,garment,applyExhibit,study,reset,updateStatus,get info(){return info()}}
})();
