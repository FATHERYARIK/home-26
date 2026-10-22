import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {Reflector} from 'three/addons/objects/Reflector.js';

function floorTexture(wood){
  const canvas=document.createElement('canvas');canvas.width=canvas.height=512;
  const c=canvas.getContext('2d');c.fillStyle=wood?'#c8ad89':'#e1dcd0';c.fillRect(0,0,512,512);
  if(wood){
    for(let i=0;i<8;i++){
      c.fillStyle=['#c5a580','#cbb18e','#d1b996','#c7aa86'][i%4];c.fillRect(i*64,0,63,512);
      c.strokeStyle='#b89b76';c.lineWidth=1;c.beginPath();c.moveTo(i*64,0);c.lineTo(i*64,512);c.stroke();
      for(let k=0;k<10;k++){c.strokeStyle='rgba(111,80,45,.07)';c.beginPath();c.moveTo(i*64+k*5,0);c.bezierCurveTo(i*64+k*5+7,160,i*64+k*5-5,340,i*64+k*5,512);c.stroke()}
      c.fillStyle='#ae936d';c.fillRect(i*64,(i%3)*170,64,1);
    }
  }else{c.strokeStyle='#c6bfb0';c.lineWidth=2;c.strokeRect(1,1,510,510)}
  const texture=new THREE.CanvasTexture(canvas);texture.colorSpace=THREE.SRGBColorSpace;
  texture.wrapS=texture.wrapT=THREE.RepeatWrapping;texture.repeat.set(wood?1.5:2,wood?1.5:2);return texture;
}
function screenTexture(){
  const canvas=document.createElement('canvas');canvas.width=768;canvas.height=432;
  const c=canvas.getContext('2d'),g=c.createLinearGradient(0,0,0,432);g.addColorStop(0,'#516f83');g.addColorStop(.6,'#bac9c6');g.addColorStop(1,'#607f7a');c.fillStyle=g;c.fillRect(0,0,768,432);
  c.fillStyle='#e8d5b2';c.beginPath();c.arc(580,113,41,0,Math.PI*2);c.fill();
  for(let i=0;i<3;i++){c.fillStyle=['#71867f','#536f68','#34564f'][i];c.beginPath();c.moveTo(0,270+i*47);for(let x=0;x<=768;x+=32)c.lineTo(x,265+i*43+Math.sin(x/140+i*2)*48);c.lineTo(768,432);c.lineTo(0,432);c.fill()}
  const t=new THREE.CanvasTexture(canvas);t.colorSpace=THREE.SRGBColorSpace;return t;
}

export function buildFurniture(data){
  const group=new THREE.Group();group.name='Тестовая мебель';
  if(!data.furniture?.items?.length)return group;
  const textures={wood:floorTexture(true),tile:floorTexture(false)};
  for(const room of data.rooms){
    const shape=new THREE.Shape();room.polygon.forEach((p,i)=>i?shape.lineTo(p[0],-p[1]):shape.moveTo(p[0],-p[1]));
    const geometry=new THREE.ShapeGeometry(shape);geometry.rotateX(-Math.PI/2);
    const wood=['26-34','26-35'].includes(room.id);
    const floor=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({map:wood?textures.wood:textures.tile,roughness:.9,side:THREE.DoubleSide}));floor.position.y=.003;group.add(floor);
  }
  const screen=screenTexture();
  for(const item of data.furniture.items){
    const root=new THREE.Group();root.name=item.name;root.userData.itemId=item.id;
    root.position.set(item.x,0,-item.y);if(['ceiling','ceiling-light'].includes(item.kind)){root.userData.walkCeiling=true;root.visible=false}group.add(root);
    for(const p of item.parts){
      let geometry;
      if(p.shape==='round'||p.shape==='frontRound'||p.shape==='pipeX'){
        geometry=new THREE.CylinderGeometry(.5,.5,1,28);
        if(p.shape==='frontRound')geometry.rotateX(Math.PI/2);if(p.shape==='pipeX')geometry.rotateZ(Math.PI/2);
        geometry.scale(p.w,p.h,p.d);
      }else if(p.shape==='sphere')geometry=new THREE.SphereGeometry(.5,16,12).scale(p.w,p.h,p.d);
      else if(p.shape==='rounded')geometry=new RoundedBoxGeometry(p.w,p.h,p.d,3,Math.min(.045,p.w*.18,p.h*.18,p.d*.18));
      else geometry=new THREE.BoxGeometry(p.w,p.h,p.d);
      const material=new THREE.MeshStandardMaterial({color:p.color,roughness:.76,metalness:p.color==='#9aa7a6'?.35:0});
      if(item.kind==='ceiling')material.roughness=1;
      if(p.shape==='light'){material.emissive.set('#fff1d6');material.emissiveIntensity=2;material.roughness=1}
      if(item.kind==='tv'&&p.color==='#335468'){material.map=screen;material.color.set('#ffffff');material.emissive.set('#ffffff');material.emissiveMap=screen;material.emissiveIntensity=.28;material.roughness=.32}
      const mesh=new THREE.Mesh(geometry,material);mesh.position.set(p.x+p.w/2,p.z+p.h/2,-p.y-p.d/2);mesh.userData.itemId=item.id;mesh.castShadow=true;root.add(mesh);
    }
    if(item.kind==='ceiling-light'){
      const light=new THREE.PointLight('#fff1d6',.45,4,2);light.position.set(item.w/2,2.48,-item.d/2);root.add(light);
    }
    if(item.id==='mirror-hall'){
      const mirror=new Reflector(new THREE.PlaneGeometry(1.32,1.92),{textureWidth:512,textureHeight:512,color:0xcbd8d3,clipBias:.003});
      mirror.rotation.y=-Math.PI/2;mirror.position.set(-.011,1.2,-.7);mirror.isReflector=true;mirror.userData.itemId=item.id;root.add(mirror);
    }
  }
  return group;
}

const safe=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function furniturePlan(data){
  if(data.furnitureVisible===false)return '';
  return (data.furniture?.items||[]).filter(item=>item.kind!=='ceiling').map(item=>{
    const overhead=!item.block;
    const parts=overhead?[]:item.parts.filter(p=>p.w*p.d>.003&&p.z+p.h>.15).sort((a,b)=>(a.z+a.h)-(b.z+b.h));
    return `<g data-item="${item.id}" class="furniture-item" tabindex="0" role="button" aria-label="${safe(item.name)}"><title>${safe(item.name)} · ${Math.round(item.w*1000)} × ${Math.round(item.d*1000)} мм</title>${overhead?`<rect x="${item.x}" y="${-item.y-item.d}" width="${item.w}" height="${item.d}" class="furniture-overhead"/>`:parts.map(p=>`<rect x="${item.x+p.x}" y="${-item.y-p.y-p.d}" width="${p.w}" height="${p.d}" rx="${p.shape==='rounded'?.045:p.shape?.includes('ound')?Math.min(p.w,p.d)/2:0}" fill="${p.color}" stroke="#766f604f" stroke-width=".01"/>`).join('')}</g>`;
  }).join('');
}
