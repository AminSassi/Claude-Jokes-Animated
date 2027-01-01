# every cut phrase: what two speech readers hear in it, and loud bits that belong to no word (a repeated or cut-off word)
import json,re,sys,numpy as np,soundfile as sf
from faster_whisper import WhisperModel
seg,tf=sys.argv[1],sys.argv[2];T=json.loads(open(tf).read().split("=",1)[1].rstrip(";\n"));ONLY=sys.argv[3:]
N=[k for k in T if k!="end" and not k.endswith("_w") and (not ONLY or k in ONLY)]
ms=[WhisperModel(x,device="cuda",compute_type="int8_float16") for x in ("small.en","medium.en")]
for k in N:
    y,sr=sf.read(f"{seg}/{k}.wav");h=int(.01*sr);e=np.sqrt(np.add.reduceat(y**2,np.arange(0,len(y),h))/h);L=e>e.max()*.06
    R=[]
    for m in ms:
        w=[x for q in m.transcribe(f"{seg}/{k}.wav",word_timestamps=True,beam_size=3,condition_on_previous_text=False)[0] for x in q.words];R.append(w)
    want=" ".join(x[0] for x in T[k+"_w"]);nn=lambda s:re.sub(r"[^a-z0-9 ]","",s.lower()).split()
    runs=[];i=0
    while i<len(L):
        if L[i]:
            j=i
            while j<len(L) and L[j:j+6].any():j+=1
            runs.append((i/100,j/100));i=j
        i+=1
    cov=np.zeros(len(L)+80,bool)
    for x in R[1]:cov[max(0,int(x.start*100)-8):int(x.end*100)+12]=1
    un=[(a,b) for a,b in runs if b-a>.07 and cov[int(a*100):int(b*100)].mean()<.5]
    hs=[" ".join(x.word.strip() for x in w) for w in R];bad=[h for h in hs if nn(h)!=nn(want)]
    print("!!" if bad or un else "ok",k,"| want:",want,"| heard:",bad,"| runs",runs,"| no word:",un,flush=True)
