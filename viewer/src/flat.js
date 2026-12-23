import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import {makePlan,navigation} from './navigation16.js'

// World coordinates in metres. North in Archicad is -Z in the viewer.
const eye={
  33:[8360,2420,1480,10980,2430,1290],34:[6410,1320,1450,5160,910,1280],
  35:[535,3360,1470,4410,2080,1000],32:[10460,5290,1500,6400,5110,1290],
  36:[4060,4780,1460,3990,6250,1070],37:[5810,6110,1480,5580,7320,740],
  38:[7940,6730,1430,6380,6660,1220],39:[2860,-1450,1410,3430,-90,1140]
}
function shape(path){
  return new T.Shape(path.map(p=>new T.Vector2(...p)))
}
function geometry(list){
  const g=new T.BufferGeometry(),v=new Float32Array(list.length),uv=new Float32Array(list.length/3*2)
  for(let i=0;i<v.length;i+=3){
    v[i]=list[i]/10000;v[i+1]=list[i+2]/10000;v[i+2]=-list[i+1]/10000
  }
  g.setAttribute('position',new T.BufferAttribute(v,3))
  g.computeVertexNormals()
  const n=g.attributes.normal.array
  for(let i=0,j=0;i<v.length;i+=3,j+=2){
    const horizontal=Math.abs(n[i+1])>.7
    uv[j]=(horizontal||Math.abs(n[i+2])>Math.abs(n[i])?v[i]:-v[i+2])*.78
    uv[j+1]=(horizontal?-v[i+2]:v[i+1])*.6
  }
  g.setAttribute('uv',new T.BufferAttribute(uv,2))
  return g
}
function facade(){
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=512
  const ctx=canvas.getContext('2d')
  ctx.fillStyle='#cebeb1'
  ctx.fillRect(0,0,512,512)
  const tones=['#995849','#92503e','#a46350','#9c5945','#a06554']
  for(let row=0;row<16;row++){
    for(let i=-1;i<5;i++){
      ctx.fillStyle=tones[(row*11+i*i+3*i+9)%tones.length]
      ctx.fillRect(128*i+(row%2)*64,32*row,124,29)
    }
  }
  const brick=new T.CanvasTexture(canvas)
  brick.colorSpace=T.SRGBColorSpace
  brick.wrapS=brick.wrapT=T.RepeatWrapping
  brick.repeat.set(1/(.78*1.04),1/(.6*1.2))
  brick.anisotropy=4
  return brick
}
function canvasMap(){
  const el=document.createElement('canvas')
  el.width=el.height=1024
  const map=new T.CanvasTexture(el)
  const ctx=el.getContext('2d')
  ctx.setTransform(64,0,0,-64,64,768)
  return [map,ctx]
}
function trace(c,path){
  c.beginPath()
  path.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y))
  c.closePath()
}
export async function makeFlat(parent,data,{stop,enter,changeRoom,home}){
  const regularPlan=makePlan(data),pairPlan=makePlan(data,2),mealPlan=makePlan(data,3)
  let plan=regularPlan
  const seats=data.seats.map(()=>new T.Group())
  const indicator=parent.querySelector('#locator')
  const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'})
  const el=renderer.domElement
  parent.prepend(el)
  renderer.toneMapping=T.NeutralToneMapping
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFShadowMap
  renderer.shadowMap.autoUpdate=false
  const buffers=await Promise.all(Array.from({length:data.parts},async(_,i)=>{
    const res=await fetch('/geometry'+i+'.bin')
    if(!res.ok)throw Error('Не загрузилась геометрия')
    return res.arrayBuffer()
  }))
  const stream=new Blob(buffers).stream().pipeThrough(new DecompressionStream('gzip'))
  const [colors,shadow,groups]=await new Response(stream).json()
  const scene=new T.Scene(),roof=new T.Group()
  scene.add(roof,...seats)
  const camera=new T.PerspectiveCamera(32,1,.03,130)
  const controls=new OrbitControls(camera,el)
  controls.screenSpacePanning=false
  controls.minPolarAngle=.03;controls.maxPolarAngle=Math.PI*.483
  controls.minDistance=3;controls.maxDistance=70
  const sun=new T.DirectionalLight(0xfff5ea,2.15)
  sun.position.set(1,13,3);sun.target.position.set(6,0,-3.2)
  sun.castShadow=true
  Object.assign(sun.shadow.camera,{left:-9,right:9,bottom:-9,top:9,near:.1,far:34})
  sun.shadow.mapSize.set(2048,2048)
  sun.shadow.normalBias=.007;sun.shadow.bias=-.00018;sun.shadow.radius=3
  const ambient=new T.HemisphereLight(0xfffaf4,0xc8bcc0,1.97)
  scene.add(sun,sun.target,ambient)
  let room,mode,spin=false,frame=0,yaw=0,pitch=0,zoom=1
  // Each hinge is on the opposite side of its handle in the exported model.
  const doors=[
    [11,5.388,5.805,6.032,-1],[12,7.702,5.805,6.938,1],
    [13,4.352,4.53,3.413,1],[14,4.152,-.315,3.098,-1],[16,6.892,4.30,6.148,1]
  ].map(([id,x,y,end,sign])=>{
    const pivot=new T.Group()
    pivot.position.set(x,0,-y)
    scene.add(pivot)
    return {id,pivot,x,y,end,sign}
  })
  function updateDoors(){
    for(const {pivot,x,y,end,sign} of doors){
      const dx=camera.position.x-(x+end)/2,dy=-camera.position.z-y
      const distance=Math.hypot(dx,dy)
      const opensToward=dy*(end-x)*sign>0
      const range=opensToward?Math.abs(end-x)+.18:.45
      const opening=room?1-T.MathUtils.smoothstep(distance,range,range+.6):0
      pivot.rotation.y=opening*sign*Math.PI/2
    }
  }
  function draw(){
    if(!frame&&parent.clientWidth)frame=requestAnimationFrame(()=>{
      frame=0
      if(!parent.clientWidth)return
      if(spin){if(room){yaw+=.003;orient()}else controls.update(1/60);draw()}
      if(room){
        indicator.setAttribute('transform','translate('+camera.position.x+' '+camera.position.z+') rotate('+(-yaw*180/Math.PI)+')')
      }
      renderer.render(scene,camera)
    })
  }
  controls.addEventListener('change',draw)
  const textures={},loader=new T.TextureLoader()
  const [illum,c]=canvasMap(),[ao,a]=canvasMap()
  a.fillStyle='#fff';a.fillRect(-1,-4,16,16)
  const [,mask]=canvasMap()
  mask.fillStyle='#0009'
  for(const p of data.walls){trace(mask,p);mask.fill()}
  mask.fillStyle='#0003'
  for(const [x,y,u,v] of shadow)mask.fillRect(x,y,u-x,v-y)
  a.resetTransform()
  for(const blur of [12,4]){
    a.filter='blur('+blur+'px)'
    a.drawImage(mask.canvas,0,0)
  }
  for(const [key,list] of Object.entries(groups)){
    const [g,id]=key.split('_').map(Number)
    const [hex,name]=colors[id]
    const glass=[24,29].includes(id)
    const color=({35:'#e0d7c9',4:'#d5cabb',53:'#c8bca9',140:'#b5a18d',91:'#99acac'})[id]||(name?'#ffffff':hex)
    const mat=new T.MeshLambertMaterial({color,side:T.DoubleSide,transparent:glass,opacity:glass?.26:1,depthWrite:!glass})
    if(id===10035)mat.map=facade()
    if(name){
      if(!textures[name]){
        const tex=loader.load('/'+name+'.webp',draw)
        tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.anisotropy=4
        textures[name]=tex
      }
      mat.map=textures[name]
    }
    mat.onBeforeCompile=shader=>{
      shader.uniforms.illum={value:illum};shader.uniforms.ao={value:ao}
      shader.vertexShader='varying vec3 vPlace;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvPlace=(modelMatrix*vec4(position,1.)).xyz;')
      shader.fragmentShader='varying vec3 vPlace; uniform sampler2D illum; uniform sampler2D ao;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',[
        'vec2 pt=(vec2(vPlace.x,-vPlace.z)+vec2(1.,4.))/16.;',
        'vec3 lightColor=texture2D(illum,pt).rgb;',
        'outgoingLight+=diffuseColor.rgb*lightColor*1.04;',
        'outgoingLight*=mix(texture2D(ao,pt).r,1.,smoothstep(0.,.42,vPlace.y));',
        '#include <opaque_fragment>'].join('\n'))
    }
    const mesh=new T.Mesh(geometry(list),mat)
    mesh.castShadow=!glass&&g!==2;mesh.receiveShadow=true
    if(g>=3&&g<6)seats[g-3].add(mesh)
    else if(g>=10){
      const {pivot}=doors.find(d=>d.id===g)
      mesh.position.copy(pivot.position).negate()
      mesh.castShadow=false
      pivot.add(mesh)
    }else (g===2?roof:scene).add(mesh)
  }
  function slab(path,top,depth,color,target){
    const mesh=new T.Mesh(new T.ExtrudeGeometry(shape(path),{depth,bevelEnabled:false}),new T.MeshLambertMaterial({color}))
    mesh.rotation.x=-Math.PI/2;mesh.position.y=top-depth;mesh.receiveShadow=true
    target.add(mesh)
  }
  slab(data.outline,-.004,.18,'#d6c9b7',scene)
  const [sm,sc]=canvasMap()
  sc.filter='blur(16px)';sc.fillStyle='#40362465';trace(sc,data.outline);sc.fill()
  const ground=new T.Mesh(new T.PlaneGeometry(16,16),new T.MeshBasicMaterial({map:sm,transparent:true,depthWrite:false}))
  ground.rotation.x=-Math.PI/2;ground.position.set(7,-.29,-4)
  scene.add(ground)
  function lighting(i){
    mode=i
    const day=i===0||i===1
    c.globalCompositeOperation='source-over'
    c.fillStyle='#000'
    c.fillRect(-1,-4,16,16)
    c.globalCompositeOperation='lighter'
    for(const [,pos,lm,values] of data.lights){
      if(!values[i])continue
      const [x,y,h]=pos.map(v=>v/1000)
      const r=Math.min(2.5,.55+h*.63)
      const grad=c.createRadialGradient(x,y,0,x,y,r)
      grad.addColorStop(0,'rgba(255,196,123,'+Math.min(.94,Math.sqrt(lm/1000)*values[i]*(day?.00075:.009))+')')
      grad.addColorStop(1,'rgba(255,196,123,0)')
      c.fillStyle=grad;c.fillRect(x-r,y-r,r*2,r*2)
    }
    illum.needsUpdate=true
    ambient.color.set(day?0xf8fafc:0xb4c4ef)
    ambient.intensity=day?(room?2.13:1.72):.66
    sun.intensity=day?(room?.48:1.75):.12
    scene.background=room?new T.Color(day?0xe6e8e4:0x2d3545):null
    parent.style.background=day?'':'radial-gradient(ellipse,#54585e,#272e36)'
    draw()
  }
  function orient(){
    camera.rotation.order='YXZ'
    camera.rotation.set(pitch,yaw,0)
    draw()
  }
  function setSeats(count){
    plan=count===3?mealPlan:count===2?pairPlan:regularPlan
    seats.forEach((group,i)=>{
      const [x,y]=data.seats[i].offset
      group.position.set(i<count?x:0,0,i<count?-y:0)
    })
    renderer.shadowMap.needsUpdate=true
  }
  function reset(entry=false){
    clearInput()
    setSeats(room===33&&entry==='table'?3:room===33&&entry==='pair'?2:0)
    zoom=1
    camera.near=room?.03:.095
    if(room){
      const origin=['table','pair','tucked'].includes(entry)?[10220,1930,1900,9190,1675,630]:
        entry==='climate'?[2200,2040,1450,0,2770,1620]:
        entry==='panel'?[10100,7840,1510,11070,8140,1490]:
        entry==='keys'?[10530,7830,1420,11030,8110,995]:
        entry==='care'?[7350,6760,1420,6620,6020,1190]:
        entry==='daily'?[7220,6810,1240,6570,7150,925]:
        entry==='basket'?[7330,6140,1200,7290,7400,780]:
        entry==='boiler'?[9850,980,1480,10602,350,1640]:
        entry===true?[10100,7450,1540,10100,2500,900]:eye[room]
      const [x,y,h,u,v,z]=origin.map(v=>v/1000)
      camera.position.set(x,h,-y)
      yaw=Math.atan2(x-u,v-y);pitch=Math.atan2(z-h,Math.hypot(x-u,y-v))
      camera.fov=camera.aspect<.85?95:78;orient()
    }else{
      camera.fov=30
      controls.target.set(5.8,1.18,-3.0)
      const dir=new T.Vector3(2.4,18,6.7).normalize()
      camera.position.copy(controls.target).addScaledVector(dir,Math.max(26,30.5/camera.aspect))
      controls.update()
    }
    updateDoors();camera.updateProjectionMatrix();draw()
  }
  // Store the actual camera, including the target of an orbit. The URL is untrusted.
  function pose(){
    const p=camera.position
    const values=room?[p.x,-p.z,p.y,yaw%(2*Math.PI),pitch,zoom]:
      [...p.toArray(),...controls.target.toArray()]
    return values.map(v=>+v.toFixed(6)).join(',')
  }
  function restore(value){
    if(!value)return
    const v=value.split(',').map(Number)
    if(v.length!==6||!v.every(Number.isFinite))return
    if(room){
      const [x,y,h,a,b,f]=v
      if(!plan.valid(x,y)||(plan.zone(x,y)||room)!==room||h<1||h>1.9||
         Math.abs(a)>6.29||Math.abs(b)>1.54||f<.8||f>3)return
      camera.position.set(x,h,-y)
      yaw=a;pitch=b;zoom=f
      orient();updateDoors();magnify(1)
    }else{
      const at=new T.Vector3(...v.slice(0,3)),to=new T.Vector3(...v.slice(3))
      if(to.length()>35||at.y<=to.y||at.distanceTo(to)<2.99||at.distanceTo(to)>70.01)return
      controls.target.copy(to);camera.position.copy(at);controls.update();draw()
    }
  }
  function resize(){
    if(!parent.clientWidth)return
    renderer.setPixelRatio(Math.min(devicePixelRatio,2))
    renderer.setSize(parent.clientWidth,parent.clientHeight)
    camera.aspect=parent.clientWidth/parent.clientHeight
    if(room){
      camera.fov=(camera.aspect<.85?95:78)/zoom
      camera.updateProjectionMatrix();draw()
    }else{camera.updateProjectionMatrix();draw()}
  }
  const ro=new ResizeObserver(resize);ro.observe(parent)
  function show(id,i,entry=false,saved){
    clearInput()
    room=id;roof.visible=!!room;ground.visible=!room
    controls.enabled=!room
    renderer.shadowMap.needsUpdate=true
    resize();reset(entry);restore(saved);lighting(i)
  }
  function magnify(f){
    if(room){zoom=T.MathUtils.clamp(zoom*f,.8,3);camera.fov=(camera.aspect<.85?95:78)/zoom;camera.updateProjectionMatrix()}
    else{camera.position.sub(controls.target).divideScalar(f).add(controls.target);controls.update()}
    draw()
  }
  function drive(right,forward,turn){
    if(!right&&!forward&&!turn)return
    if(room){
      yaw+=turn
      const dx=Math.cos(yaw)*right-Math.sin(yaw)*forward
      const dy=Math.sin(yaw)*right+Math.cos(yaw)*forward
      const [x,y]=plan.move(camera.position.x,-camera.position.z,dx,dy)
      camera.position.set(x,camera.position.y,-y)
      const id=plan.zone(x,y)
      if(id&&id!==room){
        if(plan!==regularPlan)setSeats(0)
        room=id;changeRoom(id)
      }
      updateDoors()
      orient()
    }else{
      const dir=camera.position.clone().sub(controls.target)
      const a=controls.getAzimuthalAngle(),f=dir.length()*.15
      controls.target.x=T.MathUtils.clamp(controls.target.x+f*(Math.cos(a)*right-Math.sin(a)*forward),0,11.4)
      controls.target.z=T.MathUtils.clamp(controls.target.z-f*(Math.sin(a)*right+Math.cos(a)*forward),-8.6,1.8)
      camera.position.copy(controls.target).add(dir.applyAxisAngle(camera.up,turn))
      controls.update();draw()
    }
  }
  let travel=0
  function halt(){
    cancelAnimationFrame(travel)
    travel=0
  }
  function goTo(x,y){
    clearInput();stop()
    let t=performance.now()
    const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
    function step(now){
      if(document.hidden||parent.hidden||!room)return halt()
      const dx=x-camera.position.x,dy=y+camera.position.z
      const distance=Math.hypot(dx,dy)
      if(distance<.005)return halt()
      const f=reduced?1:Math.min(1,Math.min(.085,(now-t)/1000)*1.7/distance)
      t=now
      const before=camera.position.clone()
      drive(f*(dx*Math.cos(yaw)+dy*Math.sin(yaw)),f*(dy*Math.cos(yaw)-dx*Math.sin(yaw)),0)
      if(f===1||camera.position.distanceTo(before)<.0001)return halt()
      travel=requestAnimationFrame(step)
    }
    travel=requestAnimationFrame(step)
  }
  const clearKeys=navigation(parent,{drive,zoom:magnify,home,stop(){halt();stop()}})
  const fingers=new Map()
  function clearInput(){halt();clearKeys();fingers.clear()}
  window.addEventListener('blur',clearInput)
  document.addEventListener('visibilitychange',clearInput)
  const ray=new T.Raycaster()
  function visit(e){
    const box=el.getBoundingClientRect()
    ray.setFromCamera(new T.Vector2((e.clientX-box.left)/box.width*2-1,1-(e.clientY-box.top)/box.height*2),camera)
    for(const hit of ray.intersectObjects(scene.children,true)){
      if(!hit.object.visible||hit.object.parent===roof)continue
      if(room){
        if(Math.abs(hit.point.y)<.06)goTo(hit.point.x,-hit.point.z)
        return
      }
      const id=plan.zone(hit.point.x,-hit.point.z)
      if(id){enter(id);break}
    }
  }
  // Use a single recognizer for a mouse double-click and a two-tap touch gesture.
  let tap,previous
  el.addEventListener('pointerdown',e=>{
    halt()
    tap=e.isPrimary&&e.button===0?e:null
    if(!tap)previous=null
  })
  el.addEventListener('pointermove',e=>{
    if(tap&&Math.hypot(e.clientX-tap.clientX,e.clientY-tap.clientY)>9)tap=null
  })
  el.addEventListener('pointerup',e=>{
    if(tap?.pointerId!==e.pointerId||e.timeStamp-tap.timeStamp>440)return
    if(previous&&e.timeStamp-previous.timeStamp<420&&Math.hypot(e.clientX-previous.clientX,e.clientY-previous.clientY)<24){
      previous=null
      visit(e)
    }else previous=e
    tap=null
  })
  el.addEventListener('contextmenu',e=>e.preventDefault())
  const distance=()=>Math.hypot(...['clientX','clientY'].map(k=>[...fingers.values()][0][k]-[...fingers.values()][1][k]))
  el.addEventListener('pointerdown',e=>{if(room){el.setPointerCapture(e.pointerId);fingers.set(e.pointerId,e)}})
  el.addEventListener('pointermove',e=>{
    const last=fingers.get(e.pointerId)
    if(!last||!room)return
    const old=fingers.size===2?distance():0
    fingers.set(e.pointerId,e)
    if(old){magnify(distance()/old);return}
    if(e.buttons&2||e.buttons&4){
      drive((e.clientX-last.clientX)*.007,(last.clientY-e.clientY)*.007,0);return
    }
    yaw+=(e.clientX-last.clientX)*.004/zoom
    pitch=T.MathUtils.clamp(pitch+(e.clientY-last.clientY)*.004/zoom,-1.54,1.54)
    orient()
  })
  for(const ev of ['pointerup','pointercancel','lostpointercapture'])el.addEventListener(ev,e=>fingers.delete(e.pointerId))
  el.addEventListener('wheel',e=>{if(room)magnify(Math.exp(-.001*e.deltaY))})
  return {show,lighting,reset,magnify,clearInput,pose,rotate(on){if(on)halt();spin=on;controls.autoRotate=on;controls.autoRotateSpeed=.65;draw()}}
}
