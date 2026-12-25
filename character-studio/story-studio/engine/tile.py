"""tile.py DIR OUT cols : contact sheets with labels"""
import sys,glob,json,cv2,numpy as np
d,o,c=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 8; L=json.load(open(d+'/list.json')); per=c*3
for p in range(0,len(L),per):
    R=[]
    for k,i,t,key in L[p:p+per]:
        m=cv2.imread(f'{d}/f{k:04d}.jpg'); m=cv2.resize(m,(236,420),interpolation=cv2.INTER_AREA); cv2.putText(m,f'#{i} {key} {t}',(4,14),0,.42,(0,0,0),3); cv2.putText(m,f'#{i} {key} {t}',(4,14),0,.42,(0,255,255),1); R.append(m)
    while len(R)%c: R.append(np.zeros_like(R[0]))
    cv2.imwrite(f'{o}_{p//per}.jpg',np.vstack([np.hstack(R[r:r+c]) for r in range(0,len(R),c)]),[1,88])
