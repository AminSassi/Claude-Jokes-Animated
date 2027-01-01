# EXAMPLE from a finished minute: choose the best take, cut it into phrases, set the pauses, write word times for the drawing. Copy it and change the list P, the paths and TX.
import json,re,os,glob,numpy as np,soundfile as sf
os.makedirs("seg8",exist_ok=True);C="v9/x8.json";X=json.load(open(C)) if os.path.exists(C) else {}
new=[p for p in sorted(glob.glob("v9/[nwbp][a-m]_*.wav")) if os.path.basename(p)[:-4] not in X]
if new:
    from faster_whisper import WhisperModel
    m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=8)
    for p in new:X[os.path.basename(p)[:-4]]=[[x.word.strip(),round(float(x.start),2),round(float(x.end),2)] for q in m.transcribe(p,word_timestamps=True,beam_size=1)[0] for x in q.words]
    json.dump(X,open(C,"w"))
TX=dict(re.findall(r'\("([nwbp]\w)","(.*?)",',open("gen15.py",encoding="utf8").read()))
n=lambda s:re.sub(r"[^a-z0-9]","",s.lower().replace("-",""))
NUM={"tenthousand":"10000","half":"half"}
PICK=json.load(open("v9/pick8.json")) if os.path.exists("v9/pick8.json") else {}
# phrase: (name, take key, first word of the phrase as heard, pause before)
P=[("na1","na",0,.35),("na2","na","the other",.5),("na3","na","and once",.35),("na4","na","so you",.65),("pa","pa",0,.6),("nb1","nb",0,.75),("pb1","pb",0,.55),("nb2","nb","says priya",.08),("pb2","pb","i can",.25),
("nc1","nc",0,.8),("nc2","nc","but on",.55),("nc3","nc","and then",.25),("nc4","nc","you can",.4),("pc","pc",0,.8),("wa","wa",0,.4),("pd","pd","thats cheating",.5),("wb","wb",0,.4),
("nd1","nd",0,.95),("pe","pe",0,.35),("ba","ba","a piece",.4),("pf","pf",0,.55),("nd2","nd","you tell",.6),
("ne1","ne",0,1.5),("ne2","ne","the first",.55),("ne3","ne","and your",.25),("nf1","nf",0,2.9),("nf2","nf","just for",.55),("bb","bb",0,.95),("ng1","ng",0,.1),("wc","wc",0,.75),("ng2","ng","says walt",.1),("nh1","nh",0,1.2),("nh2","nh","when you",1.1)]
def find(w,s,a=0):
    if s==0:return 0
    t=[n(x) for x in s.split()];g=[{"17":"seventeen","33":"thirtythree","20":"twenty"}.get(n(x[0]),n(x[0])) for x in w]
    for i in range(a,len(g)):
        if all(i+k<len(g) and (g[i+k]==t[k] or (t[0]=="27" and g[i] in("27","twentyseven","20seven"))) for k in range(len(t))):return i-(1 if s=="dies" else 0)
    raise SystemExit(f"no '{s}' in {[x[0] for x in w]}")
def take(k):
    if k in PICK:return f"{k}_{PICK[k]}"
    c=[]
    for q,w in X.items():
        if q[:2]==k and w:
            a=[n(x) for x in TX[k].split()];b=[n(x[0]) for x in w];c.append((len(set(a)^set(b)),q))
    c.sort();print(k,c);return c[0][1] if c else None
T0=0.;t=T0;T={};pl=[];last={}
TK={k:take(k) for k in dict.fromkeys(p[1] for p in P)}
for i,(name,k,s,gap) in enumerate(P):
    if TK[k] is None: # not recorded yet: a guess at 2.9 words a second, so the drawing can start
        tw=TX[k].split();a=find([[x] for x in tw],s,last.get(k,0));nx=next((q for q in P[i+1:] if q[1]==k),None);b=find([[x] for x in tw],nx[2],a+1) if nx else len(tw);last[k]=a;t+=gap;d=(b-a)/2.9+.2;T[name]=[round(t,2),round(t+d,2)];T[name+"_w"]=[[x,round(t+j/2.9,2),round(t+(j+.9)/2.9,2)] for j,x in enumerate(tw[a:b])];t+=d;print("GUESS",name,T[name]," ".join(tw[a:b]));continue
    w=X[TK[k]];y,sr=sf.read(f"v9/{TK[k]}.wav");h=int(.01*sr);e=np.sqrt(np.convolve(y**2,np.ones(h)/h,"same"));a=find(w,s,last.get(k,0)) if s else 0;nx=next((q for q in P[i+1:] if q[1]==k),None);b=find(w,nx[2],a+1) if nx else len(w);last[k]=a
    lo=lambda u,v:(int(max(0,u)*sr)+int(np.argmin(e[int(max(0,u)*sr):max(int(max(0,u)*sr)+2,int(v*sr))])))/sr
    s0=0 if a==0 else lo(w[a][1]-.35,w[a][1]+.06);s1=len(y)/sr if b==len(w) else lo(w[b][1]-.35,w[b][1]+.06)
    q=np.where(e[int(s0*sr):int(s1*sr)]>e.max()*.035)[0];on=max(s0,s0+q[0]/sr-.03);of=min(s1,s0+q[-1]/sr+.12);
    if k[0] in 'mbwp': # a short line keeps no long breath before or after it
        q=np.where(e[int(s0*sr):int(s1*sr)]>e.max()*.2)[0];on=max(s0,s0+q[0]/sr-.06);of=min(s1,s0+q[-1]/sr+.14,w[b-1][2]+.3)
    z=y[int(on*sr):int(of*sr)].copy();f=int(.01*sr);z[:f]*=np.linspace(0,1,f);z[-3*f:]*=np.linspace(1,0,3*f);sf.write(f"seg8/{name}.wav",z,sr)
    t+=gap;d=of-on;T[name]=[round(t,2),round(t+d-.1,2)];T[name+"_w"]=[[x[0],round(t+max(0,x[1]-on),2),round(t+x[2]-on,2)] for x in w[a:b]];pl.append([name,round(t,3)]);print(name,T[name],"|"," ".join(x[0] for x in w[a:b]));t+=d-.1
T["end"]=round(t+3.0,2);json.dump(pl,open("place8.json","w"));open("../film/t8.js","w").write("export const T8="+json.dumps(T)+";\n");print("end",T["end"])
