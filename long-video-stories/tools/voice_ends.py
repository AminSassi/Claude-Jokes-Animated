# every phrase must die away by itself: level just before the fade, the length of the tail, and a hard stop test
import sys,json,numpy as np,soundfile as sf
for d in sys.argv[1:]:
    T=json.loads(open(f"../film/t{d}.js").read().split("=",1)[1].rstrip(";\n "));bad=0;n=0
    for k,_ in json.load(open(f"place{d}.json")):
        y,sr=sf.read(f"seg{d}/{k}.wav");h=int(.01*sr);e=np.sqrt(np.convolve(y**2,np.ones(h)/h,"same"));e/=e.max();sp=T[k][1]-T[k][0]-.02;tail=len(y)/sr-sp
        pre=e[int((len(y)/sr-.16)*sr):int((len(y)/sr-.1)*sr)].mean();drop=[i for i in range(0,len(e)-3*h,h) if e[i]>.25 and e[i+2*h]<.01]
        n+=1
        if tail<.15 or pre>.1 or drop:bad+=1;print(d,k,f"tail {tail:.2f} level before the fade {pre:.3f}","hard stop at "+str([round(i/sr,2) for i in drop]) if drop else "")
    print(d,"phrases",n,"to look at",bad)
