// Films are lists of shots: SH.push({a:first,b:last,draw(g,f),grade}). 30 fps file, 24 drawings a second (every 5th frame repeats).
import {LIVE} from "./kit.js";import {SH} from "./example.js";
const cv=document.getElementById("c"),g=cv.getContext("2d"),q=f=>f%5===1?f-1:f,t2=new OffscreenCanvas(1920,1080),h=t2.getContext("2d");
let N=[0];for(let i=1;i<60000;i++)N[i]=N[i-1]+(i%5!==1);
const at=f=>SH.find(s=>f>=s.a&&f<=s.b);
window.draw=f0=>{const s=at(f0);if(!s)return;let f=q(f0);if(f<s.a)f=f0;LIVE.t=N[f0]/24;LIVE.amp=.6;LIVE.crawl=.7;g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.filter="none";g.fillStyle="#445";g.fillRect(0,0,1920,1080);g.save();s.draw(g,f);g.restore();
 h.filter=s.grade||"contrast(1.1) brightness(.95) saturate(.98)";h.drawImage(cv,0,0);g.setTransform(1,0,0,1,0,0);g.drawImage(t2,0,0);};
window.shot=async i=>{const s=at(i);if(s?.load)await s.load(i);draw(i);const b=await new Promise(r=>cv.toBlob(r,"image/jpeg",.95));await fetch("/save?f="+String(i).padStart(4,"0")+".jpg",{method:"POST",body:b});};window.info=()=>"ok";window.ready=1;
