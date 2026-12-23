// World XY positions in metres on the measured plan.
function inside(x,y,ring){
  let hit=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const [a,b]=ring[i], [u,v]=ring[j]
    if((b>y)!==(v>y)&&x<(u-a)*(y-b)/(v-b)+a)hit=!hit
  }
  return hit
}
export function makePlan(data,count=0){
  if(count)data={...data,furniture:[...data.furniture,...data.seats.slice(0,count).map(s=>s.path)]}
  const zones=Object.entries(data.rooms)
  function zone(x,y){
    for(const [id,[path]] of zones)if(inside(x,y,path))return +id
    return 0
  }
  // Solid features omitted from the simplified 2D furniture layer.
  const extras=[
    [9.09,5.81,9.837,7.81],[5.121,3.2,5.742,4.18],[3.955,5.94,4.665,6.62],
    [7.24,4.09,8.045,4.365],[7.765,7.548,8.145,7.817],[5.12,6.095,5.355,6.525],
    [.328,.785,.901,1.35],[10.5,.02,11.13,.65],[9.84,8.55,11.15,8.75],[11.01,7.994,11.15,8.334],[10.99,8.06,11.15,8.44]
  ].map(([x,y,u,v])=>[[x,y],[u,y],[u,v],[x,v]])
  const edges=[]
  for(const path of [...data.walls,...data.furniture,...extras,data.outline]){
    path.forEach(([x,y],i)=>{
      const [u,v]=path[(i+1)%path.length]
      const dx=u-x,dy=v-y,l=dx*dx+dy*dy
      if(l)edges.push({x,y,dx,dy,l,x0:Math.min(x,u)-.15,x1:Math.max(x,u)+.15,y0:Math.min(y,v)-.15,y1:Math.max(y,v)+.15})
    })
  }
  // A sweep always starts in free space. Substeps prevent tunnelling across thin walls.
  function clear(x,y){
    for(const e of edges){
      if(x<e.x0||x>e.x1||y<e.y0||y>e.y1)continue
      const a=x-e.x,b=y-e.y,t=Math.max(0,Math.min(1,(a*e.dx+b*e.dy)/e.l))
      if((a-e.dx*t)**2+(b-e.dy*t)**2<.145**2)return false
    }
    return true
  }
  function valid(x,y){
    return clear(x,y)&&inside(x,y,data.outline)&&![...data.walls,...data.furniture,...extras].some(r=>inside(x,y,r))
  }
  function move(x,y,dx,dy){
    const n=Math.ceil(Math.hypot(dx,dy)/.045)
    for(let i=0;i<n;i++){
      if(clear(x+dx/n,y))x+=dx/n
      if(clear(x,y+dy/n))y+=dy/n
    }
    return [x,y]
  }
  return {zone,valid,move}
}

const actions={
 KeyW:'forward',ArrowUp:'forward',KeyS:'backward',ArrowDown:'backward',
 KeyA:'left',ArrowLeft:'left',KeyD:'right',ArrowRight:'right',
 KeyQ:'ccw',KeyE:'cw',ShiftLeft:'fast',ShiftRight:'fast'
}
export function navigation(parent,{drive,zoom,home,stop}){
  const down=new Map()
  let frame=0,previous=0
  function clear(){
    down.clear()
    cancelAnimationFrame(frame);frame=0
    for(const b of parent.querySelectorAll('[data-step]'))b.classList.remove('pressed')
  }
  function tick(now){
    if(parent.hidden||document.hidden)return clear()
    const dt=Math.max(0,Math.min(.085,(now-previous)/1000))
    previous=now
    const keys=new Set(down.values())
    const axis=(a,b)=>Number(keys.has(a))-Number(keys.has(b))
    const x=axis('right','left'),y=axis('forward','backward'),turn=axis('ccw','cw')
    const speed=(keys.has('fast')?2.5:1.36)*dt/Math.max(1,Math.hypot(x,y))
    drive(x*speed,y*speed,turn*dt*1.65)
    for(const b of parent.querySelectorAll('[data-step]'))b.classList.toggle('pressed',keys.has(b.dataset.step))
    frame=(down.size&&(keys.size>1||!keys.has('fast')))?requestAnimationFrame(tick):0
  }
  function press(k,action){
    if(down.has(k))return
    down.set(k,action)
    if(action==='fast')return
    stop()
    if(!frame){
      previous=performance.now()-50
      tick(performance.now())
    }
  }
  window.addEventListener('keydown',e=>{
    if(parent.hidden||e.metaKey||e.ctrlKey||e.altKey||e.target.closest('select,input,textarea,[contenteditable]'))return
    const cmd=actions[e.code]||actions[e.key]
    if(cmd){
      if(cmd!=='fast')e.preventDefault()
      if(!e.repeat)press(e.code||e.key,cmd)
    }else if(['+','=','-','_'].includes(e.key)){
      e.preventDefault();zoom(['+','='].includes(e.key)?1.14:1/1.14)
    }else if(e.key==='Home'){e.preventDefault();stop();home()}
  })
  window.addEventListener('keyup',e=>down.delete(e.code||e.key))
  for(const button of parent.querySelectorAll('[data-step]')){
    button.addEventListener('pointerdown',e=>{
      e.preventDefault()
      button.setPointerCapture(e.pointerId)
      press(e.pointerId,button.dataset.step)
    })
    for(const name of ['pointercancel','pointerup','lostpointercapture'])button.addEventListener(name,e=>down.delete(e.pointerId))
    button.addEventListener('click',e=>{
      if(e.detail===0){press('click',button.dataset.step);down.delete('click')}
    })
  }
  window.addEventListener('blur',clear)
  document.addEventListener('visibilitychange',clear)
  return clear
}
