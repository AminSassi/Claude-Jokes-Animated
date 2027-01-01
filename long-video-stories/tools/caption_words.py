# captions say the script's own words: each heard word is swapped for the written one, in its own time slot
import sys,json,re,difflib
D=sys.argv[1];src=open("times_all.py",encoding="utf8").read().split("\n");i=next(i for i,l in enumerate(src) if l.startswith("TX="))
import os
ns={"sys":sys,"os":os,"json":json,"re":re,"D":D}
g=src[i-1:i+4]
exec("\n".join(g),ns);TX=ns["TX"]
T=json.loads(open(f"../film/t{D}.js",encoding="utf8").read().split("=",1)[1].strip().rstrip(";"));n=ns["n"]
keys=sorted((k for k in T if k!="end" and not k.endswith("_w")),key=lambda k:T[k][0]);by={}
for k in keys:
    b=k if k in TX else re.sub(r"\d$","",k);by.setdefault(b,[]).append(k)
for b,ks in by.items():
    A=[(k,w) for k in ks for w in T[k+"_w"]];S=[x for x in TX[b].replace("~"," ").split() if n(x)];out={k:[] for k in ks}
    for op,a0,a1,b0,b1 in difflib.SequenceMatcher(None,[n(x[1][0]) for x in A],[n(x) for x in S],autojunk=False).get_opcodes():
        if op=="equal" or (op=="replace" and a1-a0==b1-b0):
            for j in range(a1-a0):out[A[a0+j][0]].append([S[b0+j]]+A[a0+j][1][1:])
            if op=="replace":print(b,[x[1][0] for x in A[a0:a1]],"->",S[b0:b1])
        else:
            print(b,op,[x[1][0] for x in A[a0:a1]],"->",S[b0:b1])
            if a1>a0 and b1>b0:
                k=A[a0][0];t0,t1=A[a0][1][1],A[a1-1][1][2];m=b1-b0
                for j in range(m):out[k].append([S[b0+j],t0+(t1-t0)*j/m,t0+(t1-t0)*(j+1)/m])
            elif b1>b0:
                k=A[max(0,a0-1)][0]
                if out[k]:out[k][-1][0]+=" "+" ".join(S[b0:b1])
                else:print("!! lost",b,S[b0:b1])
    for k in ks:T[k+"_w"]=out[k]
open(f"capt{D}.js","w",encoding="utf8").write(f"export const T{D}="+json.dumps(T)+";\n")
