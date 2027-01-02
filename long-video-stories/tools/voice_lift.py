# Lifts quiet words (owner, 2027-01-02). Run after the mixes, before the encode:  python voice_lift.py words   then   python voice_lift.py
# Needs per part: voN.wav (voices), bedN.wav (everything else), mixN.wav, placeN.json, segN/. Writes the new sound to lv/. Set A and MAP.
import os
# lifts quiet words: every word close to the film's speaking level, one smooth gain line, nothing is cut or moved
import json,re,sys,numpy as np,soundfile as sf
from scipy.signal import lfilter
from scipy.ndimage import uniform_filter1d
A="D:/Work/Long Video Stories/04 ten years old again/audio/";SR=48000
MAP={1:"",2:"5",3:"6",4:"7",5:"8",6:"9",7:"10",8:"11",9:"12",10:"13",11:"15",12:"16",13:"17",14:"18"}
def kw(x):
    z=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x);return lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],z)
def db(p):return -.691+10*np.log10(p+1e-10)
def mom(x,ms=300):return db(uniform_filter1d(kw(x)**2,int(SR*ms/1000)))   # short running loudness
def phrases(p):
    o=[]
    for x in json.load(open(A+f"place{p}.json")):
        l=x[2] if len(x)>2 and p in("","2","3") else 0;d=sf.info(A+f"seg{p}/{x[0]}.wav").duration;o.append((x[0],x[1]-l,x[1]-l+d))
    return sorted(o,key=lambda q:q[1])

import subprocess
from concurrent.futures import ProcessPoolExecutor as P
from scipy.ndimage import maximum_filter1d
W={int(k):v for k,v in json.load(open("words_vo.json")).items()} if os.path.exists("words_vo.json") else {};O="lv/";T=-15.6
def lufs(a,t):
    sf.write(t,a,SR,subtype="FLOAT");q=subprocess.run(["ffmpeg","-hide_banner","-i",t,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",q)[-1])
def one(mi):
    p=MAP[mi];v=sf.read(A+f"vo{p}.wav")[0];b=sf.read(A+f"bed{p}.wav")[0];x=sf.read(A+f"mix{p}.wav")[0];N=len(x);n=min(map(len,(v,b,x)));v,b,x=v[:n],b[:n],x[:n]
    g0=float(np.median(10*np.log10(uniform_filter1d(x.mean(1)**2,SR)+1e-10)-10*np.log10(uniform_filter1d((v+b).mean(1)**2,SR)+1e-10)))
    V=mom(v.mean(1))+g0;Bk=mom(b.mean(1))+g0;K=[(0,0.)];D=[(0,0.)];big=[]
    for k,t0,t1 in phrases(p):
        ws=[w for w in W[mi] if t0-.15<=(w[1]+w[2])/2<=t1+.1] or [["("+k+")",t0,t1]]
        L=[]
        for w,a,z in ws:
            i,j=int(max(0,a)*SR),min(n,int(max(z,a+.08)*SR))
            if j-i<50:continue
            q=i+int(V[i:j].argmax());L.append([w,q/SR,V[q],Bk[q]])
        if not L:continue
        base=max(0.,min(6.,T-float(np.median([l[2] for l in L]))))            # the whole line first
        G=[base+max(0.,min(12.-base,.9*(T-2.-(l[2]+base)))) for l in L]       # then the words still under it
        C=[max(0.,min(8.,11.-(l[2]+h-l[3]))) for l,h in zip(L,G)]
        K+=[(max(K[-1][0]+.01,t0-.02),G[0])]+[(l[1],h) for l,h in zip(L,G)]+[(max(L[-1][1],t1+.3),G[-1])]
        D+=[(max(D[-1][0]+.01,t0-.1),C[0])]+[(l[1],c) for l,c in zip(L,C)]+[(t1+.1,C[-1]),(t1+.35,0.)]
        big+=[(round(h,1),l[0],round(l[1],1)) for l,h in zip(L,G) if h>5]
    def curve(K,ms):
        K=sorted(K);t=np.arange(n)/SR;return uniform_filter1d(uniform_filter1d(np.interp(t,[a for a,_ in K],[c for _,c in K]),int(ms*48)),int(ms*48))
    gv=10**(curve(K,110)/20);gb=10**(-curve(D,160)/20);vo=v*gv[:,None];out=vo+b*gb[:,None];f=int(.35*SR);out[-f:]*=np.linspace(1,0,f)[:,None]
    for _ in(0,1):
        out*=10**((-15.-lufs(out,O+f"t{p}.wav"))/20);a=maximum_filter1d(abs(out).max(1),961);out*=uniform_filter1d(np.minimum(1,.84/a),961)[:,None]
    l=lufs(out,O+f"t{p}.wav");sf.write(O+f"vo{p}.wav",vo,SR,subtype="PCM_24");sf.write(O+f"bed{p}.wav",b*gb[:,None],SR,subtype="PCM_24")
    if N>n:out=np.concatenate([out,np.zeros((N-n,2))])
    sf.write(O+f"mix{p}.wav",out,SR,subtype="PCM_24");return mi,round(l,1),round(20*np.log10(abs(out).max()),1),N-n,sorted(big,reverse=True)[:8]
def words():
    from faster_whisper import WhisperModel
    from scipy.signal import resample_poly
    m=WhisperModel("small.en",device="cuda",compute_type="float16");W={}
    for mi,p in MAP.items():
        v,_=sf.read(A+f"vo{p}.wav",dtype="float32");x=resample_poly(v.mean(1),1,3).astype("float32")
        W[mi]=[[w.word.strip(),round(float(w.start),2),round(float(w.end),2)] for s in m.transcribe(x,word_timestamps=True,beam_size=5)[0] for w in s.words]
    json.dump(W,open("words_vo.json","w"))
if __name__=="__main__":
    os.makedirs(O,exist_ok=True)
    if sys.argv[1:]==["words"]:words()
    else:
        with P(7) as ex:
            for r in ex.map(one,MAP):print(*r)
