'use strict';
(function(root){
 const cellSize=64;
 const cell=(x,z)=>Math.floor(x/cellSize)+':'+Math.floor(z/cellSize);
 function radius(dist,tier){return tier==='rich'?Math.min(135,Math.max(42,dist*.43)):Math.min(195,Math.max(66,dist*.68))}
 function near(p,c,r,was){return Math.hypot(p.x-c.x,p.z-c.z)-c.radius<=r+(was?8:0)}
 if(typeof module!=='undefined'&&module.exports)module.exports={cellSize,cell,radius,near};
 if(typeof document==='undefined')return;
 const T=THREE,$=id=>document.getElementById(id);let chunks=[],contactMeshes=[],resources=[],world=null,rig=null,scene=null,last=-Infinity,lastFilter='',lastWet=null,stats={};
 function register(mesh,tier,count){let b=mesh.boundingSphere||mesh.geometry?.boundingSphere;if(!b&&mesh.computeBoundingSphere){mesh.computeBoundingSphere();b=mesh.boundingSphere}if(!b)return;chunks.push({mesh,tier,count,x:b.center.x,z:b.center.z,radius:Math.max(0,b.radius),shown:true})}
 function contacts(points,scope,tex){
  if(!points.length)return;const geo=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),mat=new T.MeshBasicMaterial({map:tex,color:'#26363c',transparent:true,opacity:scope==='outdoor'?.42:.57,depthWrite:false,side:T.DoubleSide,toneMapped:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});
  const mesh=new T.InstancedMesh(geo,mat,points.length),obj=new T.Object3D();for(let [i,a] of points.entries()){obj.position.set(a.x,a.y??(scope==='outdoor'||scope==='rich'||scope==='residents'?.099:.015),a.z);obj.rotation.set(0,a.yaw||0,0);obj.scale.set(Math.max(.22,a.w),1,Math.max(.22,a.d));obj.updateMatrix();mesh.setMatrixAt(i,obj.matrix)}
  mesh.instanceMatrix.needsUpdate=true;mesh.computeBoundingSphere();mesh.name='Soft baked-contact shadows '+scope;mesh.renderOrder=2;world.object3D.add(mesh);contactMeshes.push({mesh,scope,count:points.length});resources.push(geo,mat);
 }
 function build(args){({world,rig,scene}=args);last=-Infinity;lastWet=null;lastFilter='';stats={};const canvas=document.createElement('canvas');canvas.width=canvas.height=64;const c=canvas.getContext('2d'),g=c.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'rgba(255,255,255,0.82)');g.addColorStop(.44,'rgba(255,255,255,0.57)');g.addColorStop(.75,'rgba(255,255,255,0.19)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,64,64);const tex=new T.CanvasTexture(canvas);tex.generateMipmaps=true;tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter;resources.push(tex);
  const outside=(window.WorldProps?.info.stations||[]).filter(s=>!s.venue).map(s=>({x:s.x,z:s.z,w:Math.max(1.6,s.models.length*.66)+.5,d:1.5}));
  for(let v of Venues.info.venues)outside.push({x:v.x,z:v.z,w:v.w+1.35,d:v.d+1.35,yaw:v.yaw});
  contacts(outside,'outdoor',tex);contacts((StreetDetail.contactPoints||[]),'rich',tex);contacts(Residents.info.people.map(p=>({x:p.x,z:p.z,w:.90,d:.60})),'residents',tex);
  for(let v of Venues.info.venues){let a=(v.contacts||[]).map(q=>({x:v.ix+q.x,z:v.iz+q.z,w:q.w+.48,d:q.d+.48}));for(let s of WorldProps.info.stations.filter(s=>s.venue===v.key))a.push({x:s.x,z:s.z,w:Math.max(1.6,s.models.length*.66)+.6,d:1.45});contacts(a,v.key,tex)}
  update(true)
 }
 function update(force=false){if(!world||!rig?.object3D)return;const now=performance.now();if(!force&&now-last<250)return;last=now;let p=rig.object3D.position,d=Number($('perfDistance').value)||180,detail=$('detailMode').value,enabled=$('naturalLOD').checked,ao=$('naturalAO').checked,inside=Venues.inside,atlas=!!(window.DistrictAtlas?.active||window.GeoJourney?.active);let visible=0,instances=0,total=0;
 for(let c of chunks){const show=!enabled||(!atlas&&near(p,c,radius(d,c.tier),c.shown));if(c.shown!==show){c.shown=show;c.mesh.visible=show}total+=c.count;if(show&&detail!=='classic'&&(c.tier!=='rich'||detail==='rich')){visible++;instances+=c.count}}
 const outdoor=!inside&&!CityBlock.inside&&!InteriorWorld.info.inside&&!atlas;let count=0;
 for(let c of contactMeshes){let show=ao&&((c.scope==='outdoor'&&outdoor)||(c.scope==='rich'&&outdoor&&detail==='rich')||(c.scope==='residents'&&outdoor&&$('peopleMode').checked)||c.scope===inside);c.mesh.visible=show;if(show)count+=c.count}
 const wet=!!$('naturalWet').checked&&(/rain/i.test(SensoryTrail.info.weather||'')||SeasonWorld.info.rain||/rain/i.test(SeasonWorld.info.effect||''));if(wet!==lastWet){MapSynthMaterials.setWet(wet);lastWet=wet}
 let filterKey=String($('naturalFilter').value)+':'+scene.is('vr-mode');if(filterKey!==lastFilter){MapSynthMaterials.setFiltering(Math.min(Number($('naturalFilter').value)||4,scene.is('vr-mode')?4:8));lastFilter=filterKey}
 stats={cells:chunks.length,visibleCells:visible,instances,totalInstances:total,culledInstances:Math.max(0,total-instances),contacts:count,wet,detailRadius:Math.round(radius(d,'base')),richRadius:Math.round(radius(d,'rich'))};$('naturalStats').textContent=visible+'/'+chunks.length+' decoration batches, '+instances+'/'+total+' detailed instances submitted · '+count+' contact shadows · '+(wet?'wet surfaces':'dry surfaces');
 }
 function clear(){for(let a of contactMeshes)a.mesh.removeFromParent();for(let a of resources)a.dispose();resources=[];contactMeshes=[];chunks=[];world=rig=scene=null;stats={}}
 window.NaturalWorld={register,cell,build,update,clear,get info(){return {...stats}}};
})(typeof window!=='undefined'?window:globalThis);