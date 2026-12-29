"""strip2.py DIR OUT cols : the stills of one folder side by side, time under each"""
import sys,glob,cv2,numpy as np
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]); F=sorted(glob.glob(d+'/*.jpg'),key=lambda f:float(f.rsplit('_',1)[1][:-4])); R=[]
for f in F:
    m=cv2.imread(f); m=cv2.resize(m,(270,480),interpolation=cv2.INTER_AREA); cv2.putText(m,f.rsplit('_',1)[1][:-4],(6,18),0,.55,(0,255,255),1); R.append(m)
while len(R)%c: R.append(np.zeros_like(R[0]))
cv2.imwrite(o,np.vstack([np.hstack(R[r:r+c]) for r in range(0,len(R),c)]),[1,88])
