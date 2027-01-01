// STYLE KIT: cut-paper shapes, brush ink, tapered wrinkles, shadow-only hatching, soft light. Canvas2D.
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
export const INK="#1d0e1c",INKLIT="#3b272b";
// LIVING PICTURE. t = drawing time in seconds (24 drawings/s), amp = how far ink edges breathe (px), crawl = hatch lines passed per second.
export const LIVE={t:0,amp:.7,crawl:.7,boil:.55};
export const drawTime=(f,rep=4)=>{let n=0;for(let i=1;i<=f;i++)if(i%5!==rep)n++;return n/24;}; // 30 fps file, 24 drawings
export const mix=(a,b,t)=>a+(b-a)*t;
// slow smooth field: neighbours move together, so shapes breathe and never buzz
export const sway=(x,y,k=1)=>{const t=LIVE.t*k;return[Math.sin(x*.011+y*.007+t*2.6)*.6+Math.sin(x*.031-y*.023-t*3.7+1.3)*.4,Math.sin(y*.012-x*.008+t*2.3+2.1)*.6+Math.sin(y*.029+x*.026+t*3.3)*.4];};
const lv=(x,y)=>{const s=sway(x,y);return[x+s[0]*LIVE.amp,y+s[1]*LIVE.amp];};
export const map=(k,ox,oy)=>p=>p.map(([x,y])=>[ox+x/k,oy+y/k]);
const cr=(a,b,c,d,t)=>.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t);
// smooth curve through points, then broken into small straight facets with a tiny wobble (his scissor-cut edge)
export function facet(p,{closed=true,step=20,wob=.7,seed=1,soft=.85,k:K=0}={}){const r=rng(seed+p.length*77),bo=rng(seed*13+p.length*31+Math.floor(LIVE.t*8+seed*.37)*101),bw=LIVE.boil*Math.min(1.6,wob+.5),o=[],n=p.length,g=i=>closed?p[(i+n)%n]:p[Math.max(0,Math.min(n-1,i))];
 for(let i=0;i<(closed?n:n-1);i++){const a=g(i-1),b=g(i),c=g(i+1),d=g(i+2),k=K||Math.max(1,Math.round(Math.hypot(c[0]-b[0],c[1]-b[1])/step));for(let j=0;j<k;j++){const t=j/k,q=[0,1].map(m=>{const l=b[m]+(c[m]-b[m])*t;return l+(cr(a[m],b[m],c[m],d[m],t)-l)*soft;});o.push(lv(q[0]+(r()-.5)*2*wob+(bo()-.5)*bw,q[1]+(r()-.5)*2*wob+(bo()-.5)*bw));}}
 if(!closed)o.push(lv(...p[n-1]));return o;}
export const path=(p,closed=true)=>{const q=new Path2D();p.forEach(([x,y],i)=>i?q.lineTo(x,y):q.moveTo(x,y));if(closed)q.closePath();return q;};
export const cut=(p,o)=>path(facet(p,o));
// brush stroke: w = widest point, prof "both" | "in" | "out" | "flat"
export function brush(p,w,{prof="both",step=9,seed=3,wob=.35,k=0}={}){const c=facet(p,{closed:false,step,wob:0,k}),r=rng(seed),n=c.length,L=[],R=[];c.forEach((a,i)=>{const b=c[Math.min(n-1,i+1)],z=c[Math.max(0,i-1)],dx=b[0]-z[0],dy=b[1]-z[1],l=Math.hypot(dx,dy)||1,t=i/(n-1),e=prof==="flat"?1:prof==="in"?Math.pow(t,.6):prof==="out"?Math.pow(1-t,.6):Math.pow(Math.sin(Math.PI*Math.min(1,Math.max(0,t))),.7);const h=w/2*e+.25+(r()-.5)*wob*w*.12;L.push([a[0]-dy/l*h,a[1]+dx/l*h]);R.push([a[0]+dy/l*h,a[1]-dx/l*h]);});return path(L.concat(R.reverse()));}
export const lens=(a,b,w)=>{const m=[(a[0]+b[0])/2,(a[1]+b[1])/2],dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy),n=[-dy/l*w/2,dx/l*w/2];const u=(k,s)=>[a[0]+dx*k+n[0]*s,a[1]+dy*k+n[1]*s];const e=(q,k)=>[q[0]+n[0]*k,q[1]+n[1]*k];return path([a,u(.22,.9),u(.7,1),e(b,.35),e(b,-.35),u(.72,-1),u(.3,-.9)]);};
export function inside(g,p,f){g.save();g.clip(p);f();g.restore();}
export const lin=(g,x0,y0,x1,y1,...s)=>{const q=g.createLinearGradient(x0,y0,x1,y1);s.forEach(([t,c])=>q.addColorStop(t,c));return q;};
export const rad=(g,x,y,r,...s)=>{const q=g.createRadialGradient(x,y,0,x,y,r);s.forEach(([t,c])=>q.addColorStop(t,c));return q;};
// ink silhouette: brown on the lit side, near-black away from the light
export function inkShape(g,p,{lit=[9,-4],seed=1,step=20,grow=2.2}={}){const q=cut(p,{seed,step});g.lineJoin="round";g.lineWidth=grow*2;const f=c=>{g.fillStyle=g.strokeStyle=c;g.fill(q);g.stroke(q);};f(INK);if(lit){const h=new Path2D();h.rect(-3000,-3000,9000,9000);h.addPath(q,new DOMMatrix().translate(...lit));g.save();g.clip(h,"evenodd");f(INKLIT);g.restore();}}
// soft layer: draw once at full size, blur, reuse
const pool={};
export function layer(f,blur=0,m=80){const key=f.toString().length+":"+blur,P=pool[key]??=[0,1].map(()=>new OffscreenCanvas(1920+2*m,1080+2*m)),c=P[0],g=c.getContext("2d");g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,c.width,c.height);g.translate(m,m);f(g);let o=c;if(blur){o=P[1];const h=o.getContext("2d");h.clearRect(0,0,o.width,o.height);h.filter=`blur(${blur}px)`;h.drawImage(c,0,0);}return {c:o,m};}
export const put=(g,l)=>g.drawImage(l.c,-l.m,-l.m);
// move a layer: t=[scale,deg,dx,dy] about its own centre
export function at(g,[s,a,dx,dy],[cx,cy],f){g.save();g.translate(cx+dx,cy+dy);g.rotate(a*Math.PI/180);g.scale(s,s);g.translate(-cx,-cy);f(g);g.restore();}
export function lines(g,{x0,x1,y0,y1,n,tilt=0,w=2,col,seed=1,a=.6,broken=0}){g.fillStyle=col;const ph=LIVE.t*LIVE.crawl,fl=Math.floor(ph),fr=ph-fl;for(let j=0;j<=n;j++){const id=j-fl,i=j+fr-1,r=rng(seed*977+id*131),ed=Math.min(1,j+fr,n-j+1-fr);if(ed<=0)continue;const br=Math.sin(LIVE.t*2.6+id*1.7)*.05*(broken>0),s=x0+(x1-x0)*Math.max(0,r()*broken+br),e=x1-(x1-x0)*Math.max(0,r()*broken-br),y=y0+(y1-y0)*(i+.3*r())/n+tilt*(s-x0);g.globalAlpha=a*(.55+.45*r())*ed;g.fill(brush([[s,y],[(s+e)/2,y+tilt*(e-s)/2+(r()-.5)*2],[e,y+tilt*(e-s)]],w*(.6+.8*r()),{step:60,seed:id+500}));}g.globalAlpha=1;}
