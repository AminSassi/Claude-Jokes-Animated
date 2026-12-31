// LIVING FACE. Every part is a number, and every part has its own clock. Never switch between ready-made faces.
// Pose keys, all optional after the first (frame: pose):
//  lb,rb  height of each brow (1 up, -1 down)     la,ra  slant (1 = inner end down, angry; -1 = inner end up, worried)
//  lid    0 wide open .. 1 closed                 px,py  where the pupils look, -1..1
//  smile  -1..1    open 0..1    wide .4..1.4      blink:1 hides the change to this pose behind a blink
import {LIVE,INK,rng,brush,cut,path} from "./kit.js";import {keys} from "./stage.js";
const LAG={px:-3,py:-3,lid:0,smile:3,open:3,wide:3,lb:5,la:5,rb:7,ra:7}; // frames: eyes first, then mouth, then one brow, then the other
const cl=(v,a,b)=>Math.max(a,Math.min(b,v)),n1=(s,t)=>Math.sin(t*1.7+s)*.6+Math.sin(t*2.9+s*2.3)*.4;
// f = frame, talk = [[first,last],...] frames where this person speaks (one pair per word)
export function faceAt(K,f,{seed=1,talk=[],alive=1}={}){const p={},t=LIVE.t;for(const k in LAG)p[k]=keys(K,f-LAG[k])[k]??(k==="wide"?1:0);
 // small life that never stops: each part keeps its own beat. It makes a small quick move, holds, then moves again, never all together.
 const beat=(id,every,size)=>{const c=(t+seed*.37+id*.29)/every,n=Math.floor(c),v=m=>rng(m*71+seed*13+id*997)()-.5,u=cl((c-n)*every*8,0,1),e=u*u*(3-2*u);return(v(n-1)+(v(n)-v(n-1))*e)*2*size*alive;};
 p.px+=beat(1,.5,.38);p.py+=beat(2,.7,.2);p.lb+=beat(3,.7,.32)+n1(seed,t)*.06*alive;p.rb+=beat(4,.85,.32)+n1(seed+4,t)*.06*alive;p.lid+=beat(5,.6,.13);p.smile+=beat(6,.95,.26);p.wide+=beat(7,1.1,.12);
 // speech: a new mouth shape about every 3 drawings, closed between words; the brows push on the start of a word
 for(const[a,b]of talk){if(f<a-1||f>b+1)continue;const i=Math.floor((f-a)/3.5),w=(f-a)/3.5-i,s=rng(a*7+i*31),z=rng(a*7+(i+1)*31),o0=.25+.7*s(),w0=.6+.6*s(),o1=.25+.7*z(),w1=.6+.6*z(),e=cl(Math.min(f-a+1,b-f+1)/2,0,1);p.open=Math.max(p.open,(o0+(o1-o0)*w)*e);p.wide=p.wide*(1-e)+(w0+(w1-w0)*w)*e;const h=Math.max(0,1-(f-a)/7);p.lb+=.28*h;p.rb+=.2*h;}
 // blinks: at every key marked blink, and by themselves every 2 to 4 seconds; brows dip with the lids
 let c=0;const bl=x=>Math.max(0,1-Math.abs(f-x)/3.2);for(const k in K)if(K[k].blink)c=Math.max(c,bl(+k));for(let x=20+seed*17%50,i=0;x<f+5&&i<4000;x+=60+rng(seed*5+i++)()*60)c=Math.max(c,bl(x));c=cl(c*1.7,0,1);p.lid=cl(p.lid+(1-p.lid)*c,0,1);p.lb-=.22*c;p.rb-=.22*c;return p;}
// a plain face to test with; centre 0,0, about 200 wide. Draw your own character's features from the same numbers.
export function features(g,p,{ink=INK,white="#fdf6e6",skin="#7fa89a",gap=52,er=30}={}){const fill=(a,c)=>{g.fillStyle=c;g.fill(cut(a,{step:8,wob:.3,soft:.9}));};
 for(const s of[-1,1]){const x=s*gap,h=er*1.15,ring=[];for(let i=0;i<16;i++){const a=i/16*6.283;ring.push([x+Math.cos(a)*er,Math.sin(a)*h]);}fill(ring,white);g.save();g.clip(path(ring));g.fillStyle=ink;g.beginPath();g.ellipse(x+p.px*er*.6,p.py*h*.55,er*.34,er*.4,0,0,7);g.fill();const y=-h*1.1+p.lid*h*2.2;g.fillStyle=skin;g.fillRect(x-er-4,-h-6,er*2+8,y+h+6);g.restore();g.save();g.beginPath();g.rect(x-er-6,-h-8,er*2+12,y+h+8);g.clip();g.strokeStyle=skin;g.lineWidth=4;g.stroke(path(ring));g.restore();
  g.fillStyle=ink;if(p.lid>.86){g.strokeStyle=skin;g.lineWidth=5;g.stroke(path(ring));g.fill(brush([[x-er*.95,2],[x,h*.36],[x+er*.95,2]],7,{prof:"both"}));}else{const ly=Math.min(h*.96,-h+p.lid*h*2),lw=er*Math.sqrt(Math.max(.12,1-(ly/h)**2));g.fill(brush([[x-lw,ly+2],[x,ly+p.lid*9-3],[x+lw,ly+2]],6,{prof:"both"}));}
  const b=s<0?p.lb:p.rb,a=s<0?p.la:p.ra,by=-h-16-b*17,dn=a*13;g.fill(brush([[x+s*er*1.15,by-dn*.6+5],[x+s*er*.1,by-6],[x-s*er*1.05,by+dn+3]],13,{prof:"both"}));}
 const w=38*p.wide,m=78,c=p.smile*17,o=p.open*34;if(o>3){fill([[-w,m-c],[-w*.4,m-c*.2-2],[w*.4,m-c*.2-2],[w,m-c],[w*.6,m+c*.3+o*.8],[0,m+c*.5+o],[-w*.6,m+c*.3+o*.8]],ink);g.fillStyle=white;g.fillRect(-w*.55,m-c*.2,w*1.1,Math.min(6,o*.3));}else{g.fillStyle=ink;g.fill(brush([[-w,m-c],[0,m+c*.55],[w,m-c]],8,{prof:"both"}));}}
