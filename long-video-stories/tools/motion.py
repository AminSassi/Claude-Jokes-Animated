# python motion.py REFERENCE_DIR OUR_DIR 0,150,188,...,LAST  (shot starts, then the end)
# every frame: how much ours moves against how much his moves; lists pops, dead stretches, and picture distance per shot
import cv2,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor as T
H,O=sys.argv[1:3]
C=[int(x) for x in sys.argv[3].split(',')];n=C[-1]
rd=lambda p:cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_4).astype(np.float32)
with T(12) as ex:h=list(ex.map(lambda f:cv2.resize(rd(H+"/%04d.jpg"%f),(480,270)),range(n)));o=list(ex.map(lambda f:cv2.resize(rd(O+"/%04d.jpg"%f),(480,270)),range(n)))
mh=[0]+[float(np.abs(h[i]-h[i-1]).mean()) for i in range(1,n)];mo=[0]+[float(np.abs(o[i]-o[i-1]).mean()) for i in range(1,n)]
for a,b in zip(C,C[1:]):
    r=[i for i in range(a+1,b)];liv=[i for i in r if i%5!=1]
    dead=lambda v:float(np.mean([(np.abs(v[i]-v[i-1]).max(2)>2.5).mean() for i in liv]))
    med=np.median([mo[i] for i in liv]);pop=[(i,round(mo[i],1),round(mh[i],1)) for i in r if mo[i]>max(9,3.2*med) and mo[i]>1.8*mh[i]]
    d=np.mean([np.abs(cv2.GaussianBlur(h[i],(0,0),6)-cv2.GaussianBlur(o[i],(0,0),6)).mean() for i in r[::4]])
    print(f"{a:5}-{b-1:<5} move his {np.mean([mh[i] for i in liv]):5.1f} ours {np.mean([mo[i] for i in liv]):5.1f} | moving area his {dead(h):.0%} ours {dead(o):.0%} | picture gap {d:4.1f} | pops {pop[:6]}")
