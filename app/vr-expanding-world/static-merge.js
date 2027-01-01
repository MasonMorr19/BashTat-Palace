'use strict';
/* Joins the still parts of a model into a few meshes, so the headset draws a furnished room in about ten steps, not a
   hundred. It looks the same: plain colours move into the vertices, and textured parts keep their own material.
   Leave moving, hidden or replaceable parts out with `keep` (a mesh, or a group with everything inside it). */
window.StaticMerge=(()=>{
 const T=THREE,maps=['map','normalMap','roughnessMap','metalnessMap','emissiveMap','alphaMap','aoMap','bumpMap','lightMap'];let before=0,after=0;
 function kind(m){
  if(!m.isMeshStandardMaterial&&!m.isMeshBasicMaterial)return null;
  if(maps.some(k=>m[k])||m.vertexColors||Object.keys(m.userData).length)return m.uuid;
  return [m.type,m.roughness,m.metalness,m.emissive?.getHex(),m.emissiveIntensity,m.transparent,m.opacity,m.depthWrite,m.side,m.toneMapped,m.fog,m.flatShading,m.polygonOffset].join();
 }
 // A joined mesh has its own sort position, layer and shadow defaults, and carries only position/normal/UV/colour.
 // Keep special surfaces and render state on their original meshes; only ordinary opaque geometry benefits here.
 function safe(c){
  const m=c.material;
  return !c.castShadow&&!c.receiveShadow&&c.layers.mask===1&&c.frustumCulled!==false&&
   !m.transparent&&m.opacity===1&&!m.alphaTest&&!m.alphaHash&&!m.alphaToCoverage&&
   m.depthWrite!==false&&m.depthTest!==false&&m.colorWrite!==false&&!m.stencilWrite&&
   !m.polygonOffset&&!m.wireframe&&m.visible!==false&&!m.clippingPlanes?.length&&m.blending===T.NormalBlending&&
   !m.vertexColors&&!m.dithering&&!m.premultipliedAlpha&&!Object.keys(m.userData).length&&
   !maps.some(k=>k!=='map'&&m[k])&&!m.displacementMap&&!m.envMap&&(!m.map||(m.map.channel??0)===0);
 }
 function bake(root,{keep=[],built=[]}={}){
  const skip=new Set(keep.filter(Boolean)),bins=new Map();root.updateMatrixWorld(true);
  const inverse=root.matrixWorld.clone().invert();
  (function walk(o){for(const c of o.children){if(skip.has(c)||!c.visible)continue;walk(c);
   if(!c.isMesh||c.isInstancedMesh||c.isSkinnedMesh||c.children.length||Array.isArray(c.material)||c.geometry.morphAttributes.position||c.geometry.drawRange.count!==Infinity)continue;
   const k=kind(c.material);if(!k||!safe(c))continue;const key=k+'|'+c.renderOrder;if(!bins.has(key))bins.set(key,[]);bins.get(key).push(c);
  }})(root);
  for(const list of bins.values()){
   if(list.length<2)continue;
   const first=list[0].material,plain=!maps.some(k=>first[k])&&!first.vertexColors&&!Object.keys(first.userData).length;
   let n=0,ni=0;for(const o of list){const g=o.geometry;n+=g.attributes.position.count;ni+=g.index?g.index.count:g.attributes.position.count}
   const p=new Float32Array(n*3),q=new Float32Array(n*3),uv=plain?null:new Float32Array(n*2),col=plain?new Float32Array(n*3):null,index=new (n>65535?Uint32Array:Uint16Array)(ni),v=new T.Vector3(),mx=new T.Matrix4(),nm=new T.Matrix3();let at=0,ai=0;
   for(const o of list){
    const g=o.geometry,a=g.attributes,count=a.position.count;mx.multiplyMatrices(inverse,o.matrixWorld);nm.getNormalMatrix(mx);const flip=mx.determinant()<0;
    for(let i=0;i<count;i++){
     v.fromBufferAttribute(a.position,i).applyMatrix4(mx).toArray(p,(at+i)*3);
     if(a.normal)v.fromBufferAttribute(a.normal,i).applyNormalMatrix(nm).toArray(q,(at+i)*3);
     if(uv&&a.uv){uv[(at+i)*2]=a.uv.getX(i);uv[(at+i)*2+1]=a.uv.getY(i)}
     if(col)o.material.color.toArray(col,(at+i)*3);
    }
    const m=g.index?g.index.count:count;for(let i=0;i<m;i+=3)for(let j=0;j<3;j++){const s=i+(flip?2-j:j);index[ai++]=at+(g.index?g.index.getX(s):s)}
    at+=count;
   }
   const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('normal',new T.BufferAttribute(q,3));if(uv)geo.setAttribute('uv',new T.BufferAttribute(uv,2));if(col)geo.setAttribute('color',new T.BufferAttribute(col,3));geo.setIndex(new T.BufferAttribute(index,1));geo.computeBoundingSphere();built.push(geo);
   let mat=first;if(plain){mat=first.clone();mat.color.set('#ffffff');mat.vertexColors=true;built.push(mat)}
   const mesh=new T.Mesh(geo,mat);mesh.name='Joined still parts';mesh.renderOrder=list[0].renderOrder;for(const o of list)o.removeFromParent();root.add(mesh);
   before+=list.length;after++;
  }
 }
 return {bake,get info(){return {before,after}}};
})();
