# python shot_check.py FRAMEDIR SHOTS.json   SHOTS = [[name, first, last], ...]. Per shot: brightness (under 45 is too dark for a phone), movement, longest freeze, sudden jumps.
import json,cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor as T
d=sys.argv[1];I=json.load(open(sys.argv[2]));N=I[-1][2]+1
def L(i):
    a=cv2.imread(f"{d}/{i:04d}.jpg",cv2.IMREAD_REDUCED_GRAYSCALE_4);return cv2.GaussianBlur(a,(9,9),0).astype(np.float32)
with T(12) as p:F=list(p.map(L,range(N)))
for n,a,b in I:
    D=np.array([abs(F[i+1]-F[i]).mean() for i in range(a,b)]);mv=D[D>.15]
    out=[]
    for i in range(2,len(D)-2):
        nb=np.r_[D[max(0,i-5):i],D[i+1:i+6]];nb=nb[nb>.15]
        if len(nb) and D[i]>5 and D[i]>2.4*np.median(nb):out.append((a+i+1,round(float(D[i]),1),round(float(np.median(nb)),1)))
    still=max((len(s) for s in "".join("0" if x<.15 else "1" for x in D).split("1")),default=0)
    print(f"{n:8s} {a}-{b} bright {np.mean([F[i].mean() for i in range(a,b+1)]):.0f} motion {D.mean():.1f} longest still {still} JUMPS {out}")
