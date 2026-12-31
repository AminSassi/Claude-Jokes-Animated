import * as R from "./set3d.js";
// numbers, arrays and nested poses between keys: smooth curve; words switch at their key
const cr=(a,b,c,d,t)=>.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t);
const mixv=(a,b,c,d,t)=>typeof b==="number"&&typeof c==="number"?cr(typeof a==="number"?a:b,b,c,typeof d==="number"?d:c,t):Array.isArray(b)&&Array.isArray(c)?b.map((v,i)=>mixv(a?.[i],v,c[i],d?.[i],t)):b&&typeof b==="object"&&c&&typeof c==="object"?Object.fromEntries(Object.keys({...b}).map(k=>[k,mixv(a?.[k],b[k],c[k]??b[k],d?.[k],t)])):b;
export function keys(K,f){const F=Object.keys(K).map(Number).sort((a,b)=>a-b),full=keys.c.get(K)||(()=>{let p={};const o=F.map(k=>p={...p,...K[k]});keys.c.set(K,o);return o;})();if(f<=F[0])return{...full[0]};let i=F.length-1;while(F[i]>f)i--;if(i===F.length-1)return{...full[i]};let t=(f-F[i])/(F[i+1]-F[i]);t=t*.6+t*t*(3-2*t)*.4;return mixv(full[i-1]||full[i],full[i],full[i+1],full[i+2]||full[i+1],t);}
keys.c=new Map();
// screen positions read at each key become world points, so the actor stays in the room while the camera moves
const wc=new Map();
export function actor(K,f,plane){let W=wc.get(K);const now=R.cam();if(!W){W={};keys(K,0);const F=Object.keys(K).map(Number).sort((a,b)=>a-b);for(const k in K){if(K[k].x===undefined&&K[k].y===undefined&&K[k].s===undefined)continue;const p=keys.c.get(K)[F.indexOf(+k)];R.setCam(R.CAM[k]);const w=R.pin(p.x,p.y,plane),d=R.depth(w);W[k]={w,ws:(p.s||1)*d/R.CAM[k][6]};}let last;for(const k of Object.keys(K).map(Number).sort((a,b)=>a-b)){if(W[k])last=W[k];else W[k]=last;}R.setCam(now);wc.set(K,W);}
 const p=keys(K,f),q=keys(W,f),s=R.P(q.w),d=R.depth(q.w);return{...p,x:s[0],y:s[1],s:q.ws*now[6]/d};}
// something drawn in the screen coordinates of key frame k, carried by the camera
const kc=new Map();
export function carry(g,k,[ax,ay],plane,draw){const id=k+":"+ax+":"+ay,now=R.cam();let w=kc.get(id);if(!w){R.setCam(R.CAM[k]);const p=R.pin(ax,ay,plane);w={p,d:R.depth(p),f:R.CAM[k][6]};R.setCam(now);kc.set(id,w);}const s=R.P(w.p),z=(now[6]/R.depth(w.p))/(w.f/w.d);g.save();g.translate(...s);g.scale(z,z);g.translate(-ax,-ay);draw(g);g.restore();}
export const at3=(g,p,ws,draw)=>{const s=R.P(p),z=ws*R.cam()[6]/R.depth(p);g.save();g.translate(...s);g.scale(z,z);draw(g);g.restore();};
