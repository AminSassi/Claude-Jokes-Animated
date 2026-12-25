import S from "/stories/02.js";
const say=(...a)=>console.warn("STEP",...a, (performance.now()/1000).toFixed(1));
for (const k in S.sets) { const f=S.sets[k]; S.sets[k]=async(...a)=>{ say("set",k); const g=await f(...a); say("done",k); return g; }; }
const i=S.init; S.init=async f=>{ say("init"); const m=f.actors.you; for(const n in f.actors){const a=f.actors[n],o=a.attach.bind(a); a.attach=(...q)=>{say("attach",n,q[0]);return o(...q);};} const t=f.tmp.bind(f); f.tmp=(...q)=>{say("tmp",q[0]);return t(...q);}; const r=await i(f); say("init done"); return r; };
export default S;
