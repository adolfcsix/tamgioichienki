// Offline bridge for exact PixelFX effect modules. No animation recipe here.
// Selected Painter/composite algorithms from PixelFX (MIT, Patch and Hugo Duprez),
// limited to untranslated local coordinates, no actor/font/simulation. See third_party/pixelfx/NOTICE.md.
import * as laser from '../third_party/pixelfx/native/src/fx/projectiles/laser-bolt.js';
import { Particles, P } from '../third_party/pixelfx/native/src/core/combat_sim.js';
import { clamp, Rng } from '../third_party/pixelfx/native/src/core/index.js';
const BAYER=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>(v+.5)/16);
import * as hit from '../third_party/pixelfx/native/src/fx/impacts/hit-spark.js';
import * as uppercut from '../third_party/pixelfx/native/src/fx/melee/uppercut.js';
import * as slam from '../third_party/pixelfx/native/src/fx/impacts/ground-slam-wave.js';
const name=process.argv[2]??'laser';
const effect={laser,hit,uppercut,slam,debris:slam}[name];
if(!effect)throw new Error('Unknown native effect '+name);
const {meta}=effect;
const [W,H]=meta.size,[OX,OY]=meta.origin;
class Painter {
  constructor(){this.C=new Uint32Array(W*H);this.L=new Uint32Array(W*H);}
  index(x,y){x+=OX;y+=OY;return x<0||y<0||x>=W||y>=H?-1:y*W+x;}
  put(x,y,c,a=1){if(!c||a<=BAYER[((y&3)<<2)|(x&3)])return;const i=this.index(x,y);if(i>=0)this.C[i]=c;}
  add(x,y,c,k){const i=this.index(x,y);if(i<0||k<=.004)return;const d=this.L[i],r=Math.min(255,(d&255)+(c&255)*k)|0,g=Math.min(255,((d>>>8)&255)+((c>>>8)&255)*k)|0,b=Math.min(255,((d>>>16)&255)+((c>>>16)&255)*k)|0;this.L[i]=(255<<24)|(b<<16)|(g<<8)|r;}
  px(x,y,c){this.put(Math.floor(x),Math.floor(y),c);}
  dot(x,y,c,a=1){this.put(Math.floor(x),Math.floor(y),c,a);}
  shade(x0,y0,x1,y1,fn){for(let y=Math.max(-OY,Math.floor(y0));y<=Math.min(H-OY-1,Math.ceil(y1));y++)for(let x=Math.max(-OX,Math.floor(x0));x<=Math.min(W-OX-1,Math.ceil(x1));x++){const o={c:0,a:1,l:0,k:0};const c=fn(x+.5,y+.5,o)||o.c;if(c)this.put(x,y,c,o.a);if(o.k>0)this.add(x,y,o.l||c,o.k);}}
  line(x0,y0,x1,y1,c,a=1){let sx=Math.floor(x0),sy=Math.floor(y0);const ex=Math.floor(x1),ey=Math.floor(y1),dx=Math.abs(ex-sx),dy=-Math.abs(ey-sy),stepx=sx<ex?1:-1,stepy=sy<ey?1:-1,n=Math.max(dx,-dy)||1;let err=dx+dy,i=0;for(;;){const u=i++/n;this.put(sx,sy,typeof c==='function'?c(u):c,typeof a==='function'?a(u):a);if(sx===ex&&sy===ey)break;const e2=2*err;if(e2>=dy){err+=dy;sx+=stepx;}if(e2<=dx){err+=dx;sy+=stepy;}}}
  disc(x,y,r,c,a=1){if(r<=0)return;this.shade(x-r,y-r,x+r,y+r,(px,py,o)=>{const d=Math.hypot(px-x,py-y)/r;if(d>1)return;o.a=typeof a==='function'?a(d):a;return typeof c==='function'?c(d):c;});}
  circle(x,y,r,c,a=1){this.disc(x,y,r,c,a);}
  glow(x,y,r,c,k=.5){this.glowLine(x,y,x,y,r,c,k);}
  glowLine(ax,ay,bx,by,r,c,k=.5){if(r<1||k<=.004)return;const dx=bx-ax,dy=by-ay,L2=dx*dx+dy*dy||1e-9;for(let sy=Math.floor(Math.min(ay,by)-r);sy<=Math.ceil(Math.max(ay,by)+r);sy++)for(let sx=Math.floor(Math.min(ax,bx)-r);sx<=Math.ceil(Math.max(ax,bx)+r);sx++){const px=sx+.5,py=sy+.5,u=clamp(((px-ax)*dx+(py-ay)*dy)/L2),ex=ax+dx*u-px,ey=ay+dy*u-py,d=Math.sqrt(ex*ex+ey*ey)/r;if(d>=1)continue;const f=1-d;this.add(sx,sy,c,f*f*k);}}
  rgba(){const out=new Uint8ClampedArray(W*H*4);for(let i=0;i<W*H;i++){const c=this.C[i],l=this.L[i]&0xffffff;let r=c&255,g=(c>>>8)&255,b=(c>>>16)&255,a=c>>>24;if(l){const lr=l&255,lg=(l>>>8)&255,lb=(l>>>16)&255;if(a<255){const pa=a/255,pr=r*pa+lr,pg=g*pa+lg,pb=b*pa+lb,na=Math.min(1,Math.max(pa,Math.max(lr,lg,lb)/255));if(na>0){r=Math.min(255,pr/na);g=Math.min(255,pg/na);b=Math.min(255,pb/na);a=na*255;}}else{r=Math.min(255,r+lr);g=Math.min(255,g+lg);b=Math.min(255,b+lb);}}const j=i*4;out[j]=r;out[j+1]=g;out[j+2]=b;out[j+3]=a;}return out;}
}
// Only palette changes. The exact upstream effect owns the time, dimensions and motion.
const palettes=[['#30160d','#653212','#9a4d19','#ca7321','#f8b747','#ffdd88','#fff2be','#ffffff'],['#092018','#17452b','#276e42','#389756','#60d27c','#a2ecaa','#d9ffe1','#ffffff'],['#19132d','#3b235d','#62408e','#8b54bd','#b57ef0','#d2b2ff','#f1deff','#ffffff']];
if(name==='debris'){
  // Project-specific spawn recipe; original PixelFX GRIT/DUST simulation and renderer.
  const rng=new Rng(20261127), particles=new Particles({rng,ground:()=>0});
  for(const side of [-1,1])for(let i=0;i<14;i++){
    particles.spawn(P.GRIT,side*rng.range(3,14),-3,side*rng.range(25,100),rng.range(-155,-55),rng.range(.35,.65),rng.pick(['#79535a','#bda18e','#9e7967']),rng.int(1,2));
    particles.spawn(P.DUST,side*rng.range(5,30),-2,side*rng.range(15,55),rng.range(-35,-8),rng.range(.35,.65),'#806c69',rng.range(2,5));
  }
  for(let f=0;f<12;f++){
    const p=new Painter();particles.draw(p);process.stdout.write(Buffer.from(p.rgba()));
    for(let step=0;step<7;step++)particles.update(1/120);
  }
}else if(name==='slam'){
  for(let f=0;f<12;f++){const p=new Painter();effect.draw(p,0.04+f*0.06,meta.options);process.stdout.write(Buffer.from(p.rgba()));}
}else if(name==='laser'){
  for(const palette of palettes)for(let f=0;f<Math.round(meta.duration*meta.fps);f++){const p=new Painter();effect.draw(p,f/meta.fps,{...meta.options,palette});process.stdout.write(Buffer.from(p.rgba()));}
}else{
  const ramps=palettes.map(p=>[...p.slice(0,5),p[6],p[7]]);
  // Uppercut is the final Human combo strike; use its original source palette and timing.
  for(const palette of name==='hit'?ramps:[meta.options.palette]){
    const impl=effect.create({...meta.options,palette});
    const n=Math.round(meta.duration*meta.fps);
    for(let f=0;f<n;f++){
      const p=new Painter();impl.draw(p);process.stdout.write(Buffer.from(p.rgba()));
      for(let step=0;step<4;step++)impl.update(1/120);
    }
  }
}
