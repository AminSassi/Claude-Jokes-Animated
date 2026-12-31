import sys,cv2,numpy as np
# python pair.py HIS_DIR OUR_DIR OUT cols 1,2,3 : his above ours, small
h,o,out,c=sys.argv[1:5];F=[int(x) for x in sys.argv[5].split(",")];c=int(c);w=1920//c;H=w*9//16
def rd(d,i):
    for e in("jpg","png"):
        a=cv2.imread(f"{d}/{i:04d}.{e}")
        if a is not None:return cv2.resize(a,(w,H),interpolation=cv2.INTER_AREA)
    return np.zeros((H,w,3),np.uint8)
rows=[]
for k in range(0,len(F),c):
    q=F[k:k+c];pad=[np.zeros((H,w,3),np.uint8)]*(c-len(q))
    for d in(h,o):rows.append(np.hstack([rd(d,i) for i in q]+pad))
    for j,i in enumerate(q):cv2.putText(rows[-2],str(i),(j*w+6,22),0,.7,(0,0,0),4);cv2.putText(rows[-2],str(i),(j*w+6,22),0,.7,(255,255,255),2)
if len(sys.argv)>6:pass
cv2.imwrite(out,np.vstack(rows))
