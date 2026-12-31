// Three small original shots that show the method: an outside view, a room with a keyed prop, and a living face. Copy the pattern, not the picture.
import {LIVE,INK,cut} from "./kit.js";import * as O from "./sea2d.js";import * as R from "./set3d.js";import {keys,actor} from "./stage.js";import * as P from "./props.js";import {faceAt,features} from "./face.js";
export const SH=[];
SH.push({a:0,b:59,grade:"contrast(1.06) brightness(.98) saturate(.8)",draw(g,f){
 const d=f*.5; // camera drift: the layers slide at different speeds
 O.sky(g,640);O.skyLines(g,640);O.sun(g,1430-d*.1,250);O.cloud(g,520-d*.3,640,760,190,3);O.cloud(g,1560-d*.3,640,520,120,8);
 O.smoke(g,900-d,470,{len:420,dir:-1});O.sea(g,640);
}});
for(const f of [60,90,119])R.CAM[f]=[-1.5+(f-60)*.004,1.35,3.6-(f-60)*.006,.06-(f-60)*.0004,-.03,0,1150];
const CUP={60:{x:930,y:716,s:1.1},90:{x:930,y:560,s:1.1},119:{x:930,y:716,s:1.1}};
SH.push({a:60,b:119,draw(g,f){R.setG(g);R.reset();const k=f-60;R.setCam([-1.5+k*.004,1.35,3.6-k*.006,.06-k*.0004,-.03,0,1150]);R.S.sp=.03;
 const wall=[[-4,0,0],[1.6,0,0],[1.6,2.7,0],[-4,2.7,0]],floor=[[-4,0,4],[1.6,0,4],[1.6,0,0],[-4,0,0]],side=[[1.6,0,0],[1.6,0,4],[1.6,2.7,4],[1.6,2.7,0]];
 R.quad(wall,"#a39bab");R.hatch(wall);R.panels((u,v)=>[u,v,.01],-4,1.6,[[.2,1.1],[1.25,2.5]]);R.quad(side,"#8f8798");R.hatch(side,{seed:4});R.quad(floor,"#4f7f7c");R.hatch(floor,{seed:7,a:.4});
 R.wood([[-2,.8,.9],[-.6,.8,.9],[-.6,.8,.3],[-2,.8,.3]],"#8a5a3f","#5b3527");R.wood([[-2,.68,.9],[-.6,.68,.9],[-.6,.8,.9],[-2,.8,.9]],"#5b3527","#3f241c",{seed:9});R.ink([-2,.8,.9],[-.6,.8,.9],7);
 const p=actor(CUP,f,{z:.6});P.on(g,p.x,p.y,p.s,Math.sin(LIVE.t*2)*1.2,g=>P.cup(g,{tea:1,st:80}));
}});
// A face: surprised, unsure, then annoyed, then it talks and ends pleased. The blink at each change hides the switch.
const FACE={120:{lb:1,rb:1,la:-.3,ra:-.3,lid:0,px:0,py:0,smile:-.1,open:.5,wide:.45},138:{lid:.42,px:.5,open:0,wide:.8,smile:-.35,lb:.5,rb:.1},150:{lb:-.8,rb:-.5,la:1,ra:.8,lid:.3,px:.3,py:.2,smile:-.7,blink:1},175:{lid:.36,smile:-.6},190:{lb:.6,rb:.2,la:0,ra:.2,lid:.15,px:-.3,py:0,smile:.3,wide:1,blink:1},225:{lb:.7,rb:.7,la:-.2,ra:-.2,lid:.45,smile:.9,wide:1.2,blink:1}};
SH.push({a:120,b:259,draw(g,f){g.fillStyle="#a39bab";g.fillRect(0,0,1920,1080);const p=faceAt(FACE,f,{seed:3,talk:[[194,200],[202,212],[214,219]]});
 g.save();g.translate(960+(p.px*14),540-p.lb*8);g.rotate((p.px*3+p.la*2+Math.sin(LIVE.t*1.3)*1.2)*Math.PI/180);g.scale(2.6,2.6);const o=[[-96,-120],[0,-150],[96,-120],[112,0],[84,118],[0,152+p.open*16],[-84,118],[-112,0]];const q=cut(o,{soft:.9});g.strokeStyle=INK;g.lineWidth=9;g.stroke(q);g.fillStyle="#7fa89a";g.fill(q);features(g,p);g.restore();}});
