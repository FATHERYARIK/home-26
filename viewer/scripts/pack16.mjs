import fs from 'node:fs'
import {gzipSync} from 'node:zlib'
import {ShapeUtils, Vector2} from 'three'
const data=JSON.parse(fs.readFileSync('exports/mesh.tmp'))
const [colors,shadow]=JSON.parse(fs.readFileSync('exports/materials16.tmp'))
const groups={}, palette={}
const seatGroups=JSON.parse(fs.readFileSync('release/flat.json')).seats.map(s=>s.key)
// The wall face lists carry only their outer loop. Each unpaired edge
// belongs to the junction of a reveal and the missing inner face loop.
function revealLoops(vertices,faces){
  const edges=new Map()
  for(const [, ...ids] of faces)ids.forEach((a,i)=>{
    const b=ids[(i+1)%ids.length],id=a<b?a+':'+b:b+':'+a
    if(edges.has(id))edges.delete(id)
    else edges.set(id,[a,b])
  })
  const loops=[]
  while(edges.size){
    const [key,first]=edges.entries().next().value
    edges.delete(key)
    const ids=[...first]
    while(ids.at(-1)!==ids[0]){
      const entry=[...edges].find(([,edge])=>edge.includes(ids.at(-1)))
      if(!entry)throw Error('Unclosed wall reveal')
      edges.delete(entry[0])
      ids.push(entry[1].find(i=>i!==ids.at(-1)))
    }
    loops.push(ids.slice(0,-1).map(i=>vertices[i]))
  }
  return loops
}
let openings=0
const doorTags={'Leaf-WC':1,'Leaf-Bath':2,'Leaf-Bedroom':3,'Leaf-Balcony':4,'Leaf-Study':6}
const leaves=new Set()
const boilerPanels=new Set()
let ceiling=false
const overhead=['Опоры до плиты','Чёрная шина','Адаптеры и споты','Профили световых линий','Линии потолка','Полотно с вырезами','Труба над окном']
for (const [key,i,layer,bodies] of data) {
  // Keep the original soffit above the cut-outs, hidden only in the overhead view.
  const soffit=key==='Slab'&&i===1
  const cover=['upper','ribs','lower','screen-pipe'].includes(key)
  // "согласовать" is the approval status of the five removable boiler facings.
  // They are part of the design, not hidden construction geometry.
  if(key==='upper')boilerPanels.add(i)
  if(soffit)ceiling=true
  for(const [v,ps] of bodies){
    const loops=key==='Wall'?revealLoops(v,ps):[]
    // Separate the movable panel, glazing and handles from the fixed jambs.
    const leaf=doorTags[key] || (key==='Door' && i>0 &&
      Math.max(...v.map(p=>p[0]))-Math.min(...v.map(p=>p[0]))>3000 &&
      Math.min(...v.map(p=>p[2]))<5000 ? i : 0)
    if(leaf)leaves.add(leaf)
    const group=cover?6:seatGroups.includes(key)?3+seatGroups.indexOf(key):leaf?10+leaf:soffit||overhead.includes(layer)||key.startsWith('pendant-')?2:
      ['Wall','Window','Door'].includes(key)?1:0
    for(const [m,...ids] of ps){
      if(ids.length<3)continue
      const poly=ids.map(j=>v[j])
      const n=[0,0,0]
      poly.forEach((a,i)=>{
        const b=poly[(i+1)%poly.length]
        for(let j=0;j<3;j++)n[j]+=(a[(j+1)%3]-b[(j+1)%3])*(a[(j+2)%3]+b[(j+2)%3])
      })
      const ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs)))
      if(!n[ax])continue
      const project=p=>new Vector2(p[(ax+1)%3],p[(ax+2)%3])
      const outer=poly.map(project)
      const holes=[]
      for(const loop of loops){
        if(!poly.every(p=>p[ax]===poly[0][ax])||!loop.every(p=>p[ax]===poly[0][ax]))continue
        const ring=loop.map(project)
        if(!ring.every(p=>outer.some(q=>q.x<p.x)&&outer.some(q=>q.x>p.x)&&outer.some(q=>q.y<p.y)&&outer.some(q=>q.y>p.y)))continue
        holes.push(ring)
        poly.push(...loop)
        openings++
      }
      const triangles=ids.length===3&&!holes.length?[[0,1,2]]:ShapeUtils.triangulateShape(outer,holes)
      if(holes.length){
        const expected=Math.abs(ShapeUtils.area(outer))-holes.reduce((s,h)=>s+Math.abs(ShapeUtils.area(h)),0)
        const drawn=triangles.reduce((s,t)=>s+Math.abs(ShapeUtils.area(t.map(i=>project(poly[i])))),0)
        if(Math.abs(drawn-expected)>1)throw Error('Invalid opening triangulation')
      }
      // Surface 35 is also used on internal end caps. Only finish the outside.
      const exterior=m===35&&key==='Wall'&&[0,1,20,21,22].includes(i)&&ax!==2
      const material=exterior?10035:m
      const a=groups[group+'_'+material]??=[]
      palette[material]=exterior?['#ffffff','']:colors[m]
      for(const [x,y,z] of triangles){
        if(n[ax]<0&&ids.length!==3)a.push(...poly[x],...poly[z],...poly[y])
        else a.push(...poly[x],...poly[y],...poly[z])
      }
    }
  }
}
if(!ceiling||boilerPanels.size!==5)throw Error('Missing soffit or boiler facings')
if(leaves.size!==5)throw Error('Missing door panels')
if(openings!==2*data.filter(([key])=>key==='Window').length)throw Error('Missing window reveals')
console.log('Window openings on both sides:', openings/2)
const buf=gzipSync(JSON.stringify([palette,shadow,groups]),{level:9})
console.log('mesh',buf.length)
const file='release/flat.json',info=JSON.parse(fs.readFileSync(file))
info.parts=Math.ceil(buf.length/360000)
for(const f of fs.readdirSync('release'))if(/^geometry\d+\.bin$/.test(f))fs.unlinkSync('release/'+f)
for(let k=0;k<info.parts;k++)fs.writeFileSync('release/geometry'+k+'.bin',buf.subarray(k*360000,(k+1)*360000))
fs.writeFileSync(file,JSON.stringify(info))
