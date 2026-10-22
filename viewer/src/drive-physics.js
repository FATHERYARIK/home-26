// Small, deterministic arcade model in metres and seconds. Geometry stays fixed.
export class CarPhysics {
  constructor(){this.reset(0,0,0)}
  reset(x,z,yaw=0){Object.assign(this,{x,z,yaw,vx:0,vz:0,height:0,vy:0,grounded:true,impact:0,landing:0,hitCount:0,jumpCount:0,cooldown:0,travel:0,flying:false,boostActive:false,flightTarget:undefined})}
  get speed(){return -Math.sin(this.yaw)*this.vx-Math.cos(this.yaw)*this.vz}
  jump(){if(!this.grounded)return false;this.vy=3;this.grounded=false;this.jumpCount++;return true}
  toggleFlight(){this.flying=!this.flying;this.grounded=false;this.vy=0;return this.flying}
  move(dx,dz,canMove){
    const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.02));let sx=dx/steps,sz=dz/steps,hit=false;
    const oldX=this.x,oldZ=this.z,force=Math.hypot(this.vx,this.vz);
    for(let i=0;i<steps;i++){
      if(canMove(this.x+sx,this.z+sz,this.height)){this.x+=sx;this.z+=sz;continue}
      let canX=canMove(this.x+sx,this.z,this.height),canZ=canMove(this.x,this.z+sz,this.height);
      // A diagonal corner can block the combined move although either axis alone fits.
      if(canX&&canZ){if(Math.abs(sx)>Math.abs(sz))canZ=false;else canX=false}
      if(canX)this.x+=sx;else if(sx){this.vx=-this.vx*.32;sx=0;hit=true}
      if(canZ)this.z+=sz;else if(sz){this.vz=-this.vz*.32;sz=0;hit=true}
      if(!sx&&!sz)break;
    }
    this.travel+=Math.hypot(this.x-oldX,this.z-oldZ)*Math.sign(this.speed||1);
    if(hit&&force>.10&&this.cooldown<=0){this.hitCount++;this.impact=Math.min(1,force);this.cooldown=.18}
    return hit;
  }
  step(dt,input,canMove){
    const elapsed=Math.max(0,Math.min(dt,.1));const count=Math.max(1,Math.ceil(elapsed/(1/120))),h=elapsed/count;
    for(let i=0;i<count;i++){
      this.impact=Math.max(0,this.impact-h*2.5);this.landing=Math.max(0,this.landing-h*3);this.cooldown=Math.max(0,this.cooldown-h);
      let f=this.speed,side=Math.cos(this.yaw)*this.vx-Math.sin(this.yaw)*this.vz;
      this.yaw+=(input.steer||0)*h*(.85+Math.min(1,Math.abs(f))*.9)*(f<-.1?-1:1);
      this.boostActive=!!input.boost&&!input.brake&&(input.throttle||0)>0;
      const maxSpeed=this.boostActive?2.8:Math.max(1.65,f-3*h);f+=(input.brake?0:(input.throttle||0))*(this.boostActive?5.8:3.2)*h;f=Math.max(-.85,Math.min(maxSpeed,f));
      f*=Math.exp(-(input.brake?17:input.throttle ? .45 : 2.6)*h);side*=Math.exp(-8*h);
      this.vx=-Math.sin(this.yaw)*f+Math.cos(this.yaw)*side;this.vz=-Math.cos(this.yaw)*f-Math.sin(this.yaw)*side;
      this.move(this.vx*h,this.vz*h,canMove);
      if(this.flying){
        const target=Math.max(.65,Math.min(1.80,(this.flightTarget??1.15)+(input.lift||0)*h));this.flightTarget=target;
        const next=this.height+(target-this.height)*(1-Math.exp(-4*h));
        if(next>=this.height||canMove(this.x,this.z,next))this.height=next;this.vy=0;this.grounded=false;
      }else if(!this.grounded){
        this.flightTarget=undefined;this.vy-=8.5*h;const next=Math.max(0,this.height+this.vy*h);
        if(next>=this.height||canMove(this.x,this.z,next)){this.height=next;if(next===0){this.landing=Math.min(1,Math.abs(this.vy)/3);this.vy=0;this.grounded=true}}else this.vy=0;
      }
    }
  }
}
