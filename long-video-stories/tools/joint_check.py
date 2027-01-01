# is any sound played twice? compares the start of every phrase with the end of the phrase before it.  python joint_check.py SEGDIR times.js
import json,os,sys,numpy as np,soundfile as sf
d,t=sys.argv[1:3];T=json.loads(open(t).read().split("=",1)[1].rstrip(";\n "));K=sorted([k for k in T if os.path.exists(f"{d}/{k}.wav") and not k.endswith("_w")],key=lambda k:T[k][0]);bad=0
for i,b in enumerate(K):
    y,sr=sf.read(f"{d}/{b}.wav");q=int(.01*sr);e=np.sqrt(np.convolve(y**2,np.ones(q)/q,"same"));o=int(np.argmax(e>e.max()*.1));h=y[o:o+int(.07*sr)]
    for a in K[max(0,i-3):i]:
        x,_=sf.read(f"{d}/{a}.wav")
        if len(x)<=len(h):continue
        r=np.correlate(x,h,"valid")/(np.sqrt(np.convolve(x**2,np.ones(len(h)),"valid")*(h**2).sum())+1e-9)
        i=int(r.argmax());n=min(len(x)-i,len(y)-o);u,v=x[i:i+n],y[o:o+n];full=(u*v).sum()/(np.sqrt((u**2).sum()*(v**2).sum())+1e-9)
        # the same recording goes on matching until the earlier phrase ends; two similar sounds do not
        if r.max()>.95 and full>.8:bad+=1;print("HEARD TWICE",a,"->",b,"%.2f s"%(n/sr),round(float(full),2))
print("joints",len(K),"repeated",bad)
