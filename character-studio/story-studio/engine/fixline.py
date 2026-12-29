import sys,io,json,difflib,numpy as np,soundfile as sf
from vo import *; from faster_whisper import WhisperModel
W=WhisperModel('small.en',device='cuda',compute_type='float16'); S=scripts()
def hear(a,sr,tx=None):
    x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32); return [(q.word.strip(),round(float(q.start),2),round(float(q.end),2)) for g in W.transcribe(np.concatenate([x,np.zeros(4000,np.float32)]),word_timestamps=True,initial_prompt=tx)[0] for q in g.words]
for z in sys.argv[1:]:
    i,n=z.split(':'); tx=S[i]['lines'][int(n)][0]; f=key(tx); a,sr=sf.read(f+'.wav'); print('NOW',tx,'|',' '.join(w[0] for w in hear(a,sr))); best=None
    for sd in (11,23,37,53,71):
        a,sr=sf.read(io.BytesIO(gen(tx,sd))); a=a if a.ndim==1 else a.mean(1); a=trim(a,sr); w=hear(a,sr,tx); w0=hear(a,sr); r=difflib.SequenceMatcher(None,nm(tx),nm(' '.join(q[0] for q in w))).ratio(); d=len(a)/sr; print(sd,round(r,2),round(d,2),' '.join(q[0] for q in w0),flush=True)
        if best is None or r>best[0]+.02: best=(r,a,w,sd,d)
        if r>.97: break
    r,a,w,sd,d=best; o=json.load(open(f+'.json'))
    if r>o['ratio']+.05:
        a=a*(.11/max(np.sqrt((a[np.abs(a)>.02]**2).mean()),1e-3)); a=np.tanh(a*1.1)/1.1; m=int(.004*sr); a[:m]*=np.linspace(0,1,m); a[-m:]*=np.linspace(1,0,m); sf.write(f+'.wav',a,sr); json.dump(dict(text=tx,dur=d,words=w,ratio=r,seed=sd,wps=len(tx.split())/d),open(f+'.json','w')); print('REPLACED',sd)
