"""vo.py [ids...] : narration for every script line -> audio/<id>/NN.wav (trimmed, checked by listening back with whisper)"""
import sys,os,re,io,json,time,difflib,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from say import gen
R='D:/Work/Story Studio/'
import hashlib
key=lambda t:R+'audio/lines/'+hashlib.md5(t.encode()).hexdigest()[:12]
def scripts():
    s=open(R+'stories/scripts.txt',encoding='utf8').read(); o={}
    for b in re.split(r'^=',s,flags=re.M)[1:]:
        L=b.strip().split('\n'); i,t=[x.strip() for x in L[0].split('|')]; ln=[]
        for x in L[1:]:
            m=re.match(r'(.*?)\s*(?:~([\d.]+))?$',x.strip()); ln.append((m[1],float(m[2] or .19)))
        o[i[:2]]=dict(id=i,title=t,lines=ln)
    return o
nm=lambda t:re.sub(r"[^a-z0-9 ]",'',t.lower()).split()
def trim(a,sr):
    h=int(sr*.005); e=np.array([np.abs(a[i:i+h]).max() for i in range(0,len(a)-h,h)]); q=np.where(e>.02*max(e.max(),.05))[0]
    a=a[max(0,q[0]-4)*h:min(len(e),q[-1]+9)*h]
    # inside pauses longer than .30 s become .24 s
    e=np.array([np.abs(a[i:i+h]).max() for i in range(0,len(a)-h,h)]); lo=e<.018*max(e.max(),.05); keep=np.ones(len(a),bool); i=0
    while i<len(lo):
        if lo[i]:
            j=i
            while j<len(lo) and lo[j]: j+=1
            if (j-i)*.005>.30: m=(i+j)//2; c=int(((j-i)*.005-.24)/.005/2); keep[(m-c)*h:(m+c)*h]=False
            i=j
        else: i+=1
    return a[keep]
if __name__=='__main__':
    from faster_whisper import WhisperModel
    W=WhisperModel('small.en',device='cuda',compute_type='float16')
    S=scripts(); ids=sys.argv[1:] or list(S)
    for i in ids:
        os.makedirs(R+f'audio/{i}',exist_ok=True); t0=time.time(); bad=[]
        for n,(tx,_) in enumerate(S[i]['lines']):
            f=key(tx)
            if os.path.exists(f+'.json') and json.load(open(f+'.json'))['text']==tx: continue
            best=None
            for sd in (7,19,31,43):
                for z in range(6):
                    try: a,sr=sf.read(io.BytesIO(gen(tx,sd,float(os.environ.get('SPEED','1'))))); break
                    except Exception as e: print('retry',str(e)[:160],flush=True); time.sleep(15)
                else: raise SystemExit('voice engine failed')
                a=a if a.ndim==1 else a.mean(1); a=trim(a,sr); d=len(a)/sr
                x=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
                w=[(q.word.strip(),round(float(q.start),2),round(float(q.end),2)) for g in W.transcribe(np.concatenate([x,np.zeros(4000,np.float32)]),word_timestamps=True,initial_prompt=tx)[0] for q in g.words]
                r=difflib.SequenceMatcher(None,nm(tx),nm(' '.join(q[0] for q in w))).ratio(); wps=len(tx.split())/d; c=(1-r)*3+max(0,wps-5.4)+max(0,1.7-wps)*(len(tx.split())>4)
                if best is None or c<best[0]: best=(c,a,sr,w,r,sd,wps)
                if c<.35: break
            c,a,sr,w,r,sd,wps=best; a=a*(.11/max(np.sqrt((a[np.abs(a)>.02]**2).mean()),1e-3)); a=np.tanh(a*1.1)/1.1
            m=int(.004*sr); a[:m]*=np.linspace(0,1,m); a[-m:]*=np.linspace(1,0,m)
            sf.write(f+'.wav',a,sr); json.dump(dict(text=tx,dur=len(a)/sr,words=w,ratio=r,seed=sd,wps=wps),open(f+'.json','w'))
            if c>.35: bad.append((n,round(r,2),round(wps,1),tx[:40]))
        print(i,'done',round(time.time()-t0),'s; check:',bad,flush=True)
