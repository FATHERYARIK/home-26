const safe=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function furniturePlan(data){
  if(data.furnitureVisible===false)return '';
  return (data.furniture?.items||[]).filter(item=>item.kind!=='ceiling').map(item=>{
    const overhead=!item.block;
    const parts=overhead?[]:item.parts.filter(p=>p.w*p.d>.003&&p.z+p.h>.15).sort((a,b)=>(a.z+a.h)-(b.z+b.h));
    return `<g data-item="${item.id}" class="furniture-item" tabindex="0" role="button" aria-label="${safe(item.name)}"><title>${safe(item.name)} · ${Math.round(item.w*1000)} × ${Math.round(item.d*1000)} мм</title>${overhead?`<rect x="${item.x}" y="${-item.y-item.d}" width="${item.w}" height="${item.d}" class="furniture-overhead"/>`:parts.map(p=>`<rect x="${item.x+p.x}" y="${-item.y-p.y-p.d}" width="${p.w}" height="${p.d}" rx="${p.shape==='rounded'?.045:p.shape?.includes('ound')?Math.min(p.w,p.d)/2:0}" fill="${p.color}" stroke="#766f604f" stroke-width=".01"/>`).join('')}</g>`;
  }).join('');
}
