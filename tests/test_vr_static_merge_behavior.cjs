'use strict';
// Geometry/control-flow doubles only: tests which meshes are left intact, not physical XR rendering.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
const source=fs.readFileSync(process.env.STATIC_MERGE_TEST_SOURCE||path.join(__dirname,'../app/vr-expanding-world/static-merge.js'),'utf8');
class Matrix4{clone(){return new Matrix4()} invert(){return this} multiplyMatrices(){return this} determinant(){return 1}}
class Matrix3{getNormalMatrix(){return this}}
class Vector3{fromBufferAttribute(){return this} applyMatrix4(){return this} applyNormalMatrix(){return this} toArray(a,i){a[i]=0;a[i+1]=0;a[i+2]=0;return a}}
class BufferAttribute{constructor(a,n){this.array=a;this.itemSize=n;this.count=a.length/n} getX(i){return this.array[i*this.itemSize]}getY(i){return this.array[i*this.itemSize+1]}}
class BufferGeometry{constructor(){this.attributes={position:new BufferAttribute(new Float32Array(9),3),normal:new BufferAttribute(new Float32Array(9),3),uv:new BufferAttribute(new Float32Array(6),2)};this.morphAttributes={};this.drawRange={count:Infinity};this.index=null}
setAttribute(k,v){this.attributes[k]=v} setIndex(v){this.index=v} computeBoundingSphere(){}}
class Color{toArray(a,i){a[i]=1;a[i+1]=1;a[i+2]=1;return a}set(){return this}}
let uuid=0;
class Material{constructor(overrides={}){Object.assign(this,{type:'MeshStandardMaterial',isMeshStandardMaterial:true,uuid:String(++uuid),userData:{},color:new Color(),opacity:1,transparent:false,blending:1,depthWrite:true,depthTest:true,colorWrite:true,visible:true},overrides)}
clone(){return new Material({...this,color:new Color()})}}
class Group{constructor(){this.children=[];this.visible=true;this.layers={mask:1};this.matrixWorld=new Matrix4();this.frustumCulled=true}
updateMatrixWorld(){} add(o){this.children.push(o);o.parent=this} removeFromParent(){const p=this.parent;p.children=p.children.filter(o=>o!==this);this.parent=null}}
class Mesh extends Group{constructor(geometry,material){super();this.geometry=geometry;this.material=material;this.isMesh=true;this.castShadow=false;this.receiveShadow=false;this.renderOrder=0}}
function fixture(mats=[{},{}],flags=[{},{}]){
 const window={};
 vm.runInNewContext(source,{window,THREE:{NormalBlending:1,BufferGeometry,BufferAttribute,Matrix4,Matrix3,Vector3,Mesh}});
 const root=new Group();const meshes=mats.map((m,i)=>Object.assign(new Mesh(new BufferGeometry(),new Material(m)),flags[i]||{}));
 meshes.forEach(m=>root.add(m));return {root,meshes,merge:window.StaticMerge}
}
test('ordinary opaque default meshes still merge',()=>{
 const {root,merge}=fixture();merge.bake(root);
 assert.equal(root.children.length,1);assert.equal(merge.info.before,2);assert.equal(merge.info.after,1)
});
test('bus-like translucent windows retain separate mesh sort positions',()=>{
 const spec={transparent:true,opacity:.10,depthWrite:false};
 const {root,meshes,merge}=fixture([spec,spec]);merge.bake(root);
 assert.deepEqual(root.children,meshes);assert.equal(merge.info.before,0)
});
test('objects that cast shadows, receive shadows, or use special layers remain intact',()=>{
 for(const flags of [{castShadow:true},{receiveShadow:true},{layers:{mask:2}},{frustumCulled:false}]){
  const {root,meshes,merge}=fixture([{},{}],[flags,flags]);merge.bake(root);assert.deepEqual(root.children,meshes)
 }
});
test('cutout, custom-depth, vertex-colour, clipping and nonstandard map surfaces stay intact',()=>{
 for(const spec of [
  {alphaTest:.5},{alphaHash:true},{alphaToCoverage:true},{opacity:.8},{depthWrite:false},{depthTest:false},
  {colorWrite:false},{stencilWrite:true},{wireframe:true},{vertexColors:true},{polygonOffset:true},
  {clippingPlanes:[{}]},{blending:2},{visible:false},{dithering:true},{premultipliedAlpha:true},
  {userData:{custom:true}},{normalMap:{}},{lightMap:{}},{envMap:{}},{displacementMap:{}},{map:{channel:2}}
 ]){
  const {root,meshes,merge}=fixture([spec,spec]);merge.bake(root);assert.deepEqual(root.children,meshes)
 }
});
test('eligible meshes still combine beside special ones; keep exclusions respected',()=>{
 const {root,meshes,merge}=fixture([{}, {}, {transparent:true,opacity:.1}, {}],[{}, {},{},{}]);merge.bake(root,{keep:[meshes[3]]});
 assert.equal(root.children.length,3);assert.ok(root.children.includes(meshes[2]));assert.ok(root.children.includes(meshes[3]));assert.equal(merge.info.before,2);
});
