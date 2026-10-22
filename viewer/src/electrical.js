import * as THREE from 'three';
// Frames, inserts and contacts are instanced across the whole apartment: a few draw calls.
export function buildElectrical(data){
 const root=new THREE.Group();root.name='Розетки, зарядки и выключатели';if(!data.electrical)return root;
 const pools={frame:[],insert:[],ring:[],hole:[],port:[],rocker:[],divider:[],amber:[],screen:[],panel:[]};
 const rotation=new THREE.Quaternion(),offset=new THREE.Vector3(),position=new THREE.Vector3(),scale=new THREE.Vector3(),matrix=new THREE.Matrix4();
 function add(kind,p,x,y,z,w,h,d){const nx=p.normal[0],nz=-p.normal[1];rotation.setFromAxisAngle(new THREE.Vector3(0,1,0),Math.atan2(nx,nz));offset.set(x,y,z).applyQuaternion(rotation);position.set(p.x,p.height,-p.y).add(offset);scale.set(w,h,d);matrix.compose(position,rotation,scale);pools[kind].push({matrix:matrix.clone(),id:p.id})}
 for(const p of data.electrical.points){
  if(['panel','network'].includes(p.kind)){const w=p.kind==='panel'?.35:.28,h=p.kind==='panel'?.60:.36;add('panel',p,0,0,.025,w,h,.05);add('insert',p,0,0,.052,w-.025,h-.025,.006);if(p.pending)add('amber',p,0,.22,.058,.012,.012,.003);continue}
  add('frame',p,0,0,.006,p.width,.086,.012);
  for(let i=0;i<p.modules.length;i++){const m=p.modules[i],x=(i-(p.modules.length-1)/2)*.071;add('insert',p,x,0,.014,.063,.067,.005);
   if(p.pending){add('amber',p,x,0,.018,.012,.012,.002);continue}
   if(m==='socket'){add('ring',p,x,0,.018,1,1,1);for(const dx of[-.007,.007])add('hole',p,x+dx,0,.019,1,1,1)}
   else if(m==='usb-c'){for(const y of[-.011,.011])add('port',p,x,y,.018,.025,.006,.002)}
   else if(m==='lan')add('port',p,x,0,.018,.018,.014,.002);
   else if(m==='thermostat')add('screen',p,x,.004,.018,.042,.027,.002);
   else if(m.startsWith('switch')){add('rocker',p,x,0,.019,.054,.057,.006);if(m==='switch2')add('divider',p,x,0,.023,.001,.052,.001)}
   else add('port',p,x,0,.018,.014,.014,.002);
  }
 }
 const box=new THREE.BoxGeometry(1,1,1),definitions={frame:[box,'#efeee8'],insert:[box,'#e2e0d8'],panel:[box,'#efeee8'],ring:[new THREE.TorusGeometry(.018,.0015,4,16),'#a4a49a'],hole:[new THREE.SphereGeometry(.0025,6,4),'#303d3c'],port:[box,'#3a4542'],rocker:[box,'#f6f4ec'],divider:[box,'#9c9e95'],amber:[box,'#ba882c'],screen:[box,'#254b44']};
 for(const [name,entries]of Object.entries(pools)){if(!entries.length)continue;const [geometry,color]=definitions[name],material=new THREE.MeshStandardMaterial({color,roughness:name==='screen'?.28:.68,metalness:name==='ring'?.35:0});const mesh=new THREE.InstancedMesh(geometry,material,entries.length);entries.forEach((entry,i)=>mesh.setMatrixAt(i,entry.matrix));mesh.instanceMatrix.needsUpdate=true;mesh.userData.electricalIds=entries.map(e=>e.id);mesh.frustumCulled=false;root.add(mesh)}
 root.userData.pointCount=data.electrical.points.length;return root;
}
