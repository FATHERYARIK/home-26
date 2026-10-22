// Pixel/fps budgets are independent of physics. Never simulate fewer physics substeps.
export class RenderBudget{
 constructor(){this.setQuality('balanced')}
 setQuality(quality){this.quality=quality;this.scale=1;this.last=-Infinity;this.resetSamples()}
 resetSamples(){this.samples=0;this.cost=0;this.slow=0;this.sampleStart=0;this.previous=0}
 get fps(){return this.quality==='high'?60:30}
 due(time){const interval=1000/this.fps;if(time-this.last<interval-.5)return false;this.last=time;return true}
 pixelRatio(width,height,dpr=1){const max=this.quality==='high'?1.5:this.quality==='eco'?.8:1,budget=this.quality==='high'?2400000:this.quality==='eco'?450000:1000000;return Math.min(dpr,max,Math.sqrt(budget/Math.max(1,width*height)))*this.scale}
 sample(time,cost){if(!this.sampleStart)this.sampleStart=time;this.samples++;this.cost+=cost;if(this.previous&&time-this.previous>1000/this.fps*1.5)this.slow++;this.previous=time;
  if(time-this.sampleStart<2500)return false;
  const expensive=this.cost/this.samples>1000/this.fps*.80||this.slow/this.samples>.35;
  const changed=expensive&&this.scale>.65;if(changed)this.scale=Math.max(.65,this.scale-.10);this.resetSamples();return changed;
 }
}
