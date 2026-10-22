import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

// Bake only immutable parts into material batches. Animated limbs/wheels stay independent.
export function batchStaticMeshes(root,meshes=root.children.filter(o=>o.isMesh)){
 root.updateWorldMatrix(true,true);const inverse=root.matrixWorld.clone().invert(),buckets=new Map();
 for(const mesh of meshes){
  if(mesh.isReflector||mesh.isInstancedMesh||Array.isArray(mesh.material)||mesh.material.transparent)continue;
  let ceiling=false;for(let p=mesh;p&&p!==root;p=p.parent)ceiling||=!!p.userData.walkCeiling;
  const key=[mesh.material.uuid,ceiling,mesh.castShadow,mesh.receiveShadow].join(':');
  if(!buckets.has(key))buckets.set(key,{material:mesh.material,ceiling,cast:mesh.castShadow,receive:mesh.receiveShadow,parts:[],sources:[],ranges:[],faces:0});
  const b=buckets.get(key),geometry=mesh.geometry.index?mesh.geometry.toNonIndexed():mesh.geometry.clone();
  geometry.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inverse,mesh.matrixWorld));
  b.parts.push(geometry);b.sources.push(mesh);b.faces+=geometry.attributes.position.count/3;b.ranges.push({end:b.faces,id:mesh.userData.itemId});
 }
 for(const b of buckets.values()){
  const geometry=mergeGeometries(b.parts,false);b.parts.forEach(g=>g.dispose());if(!geometry)continue;
  geometry.computeBoundingBox();geometry.computeBoundingSphere();const mesh=new THREE.Mesh(geometry,b.material);mesh.name='Статические детали';mesh.castShadow=b.cast;mesh.receiveShadow=b.receive;
  mesh.userData.itemRanges=b.ranges;mesh.userData.walkCeiling=b.ceiling;mesh.visible=!b.ceiling;root.add(mesh);
  const old=new Set();for(const source of b.sources){source.removeFromParent();old.add(source.geometry)}old.forEach(g=>g.dispose());
 }
 return root;
}
export function itemFromHit(hit){return hit.object.userData.itemId||hit.object.userData.itemRanges?.find(r=>hit.faceIndex<r.end)?.id}
