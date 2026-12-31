# how much every part of a frame moves on its own once the camera is removed: python alive.py FOLDER_OF_PNGS (one shot)
import cv2,numpy as np,glob,sys
d=sys.argv[1];F=[cv2.imread(f) for f in sorted(glob.glob(d+"/*.png"))]
K=[F[0]]
for f in F[1:]:
    if np.abs(cv2.resize(f,(192,108)).astype(int)-cv2.resize(K[-1],(192,108))).mean()>.06:K.append(f)
G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in K];n=len(G)
p0=cv2.goodFeaturesToTrack(G[0],900,.004,14);P=[p0];ok=np.ones(len(p0),bool)
for a,b in zip(G,G[1:]):
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,P[-1],None,winSize=(25,25),maxLevel=3);r,_,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(25,25),maxLevel=3);ok&=(s[:,0]==1)&(np.abs(r-P[-1]).max((1,2))<.6);P.append(q)
P=np.ascontiguousarray(np.array(P)[:,ok][:,:,0]);P=[np.ascontiguousarray(q.copy()) for q in P];P=np.stack(P);cam=[];R=np.zeros(P.shape)
for t in range(n):
    A,_=cv2.estimateAffinePartial2D(P[0].copy().reshape(-1,1,2),P[t].copy().reshape(-1,1,2),ransacReprojThreshold=2.5);cam.append((A[0,2]+A[0,0]*960+A[0,1]*540-960,A[1,2]+A[1,0]*960+A[1,1]*540-540,np.degrees(np.arctan2(A[1,0],A[0,0])),np.hypot(A[0,0],A[1,0])));R[t]=P[t]-(P[0]@A[:,:2].T+A[:,2])
cam=np.array(cam);j=R[2:]-2*R[1:-1]+R[:-2];jit=np.sqrt((j**2).sum(2)).mean(0);rng=np.ptp(R,0).max(1)
print(d,"drawings",n,"points",P.shape[1],"camera dx,dy,deg,scale first..last",cam[-1].round(3).tolist(),"cam step wobble px",np.abs(np.diff(cam[:,:2],2,axis=0)).mean(0).round(3).tolist())
H,W=6,8;g=np.full((H,W),np.nan);jj=g.copy()
for y in range(H):
    for x in range(W):
        m=(P[0,:,0]//240==x)&(P[0,:,1]//180==y)
        if m.sum()>2:g[y,x]=np.median(rng[m]);jj[y,x]=np.median(jit[m])
print(" own movement px (after camera)\n",g.round(1),"\n frame to frame jitter px\n",jj.round(2))
# brightness breathing
b=np.array([[cv2.resize(k,(8,6),interpolation=cv2.INTER_AREA).mean(2)] for k in K])[:,0];print(" brightness swing",np.ptp(b,0).round(1).tolist())
# strips: same patch, camera removed, on successive drawings; last column = where it changed (x6)
B=[(300,560),(900,700),(1050,250),(60,500)]
rows=[]
for x,y in B:
    c=[]
    for t in (0,1,2,3,4,6,8):
        t=min(t,n-1);A=np.array(cv2.estimateAffinePartial2D(P[0].copy().reshape(-1,1,2),P[t].copy().reshape(-1,1,2),ransacReprojThreshold=2.5)[0]);w=cv2.warpAffine(K[t],A,(1920,1080),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP);c.append(w[y:y+200,x:x+240])
    c.append(np.clip(np.max([cv2.absdiff(c[0],q) for q in c[1:]],0).astype(int)*4,0,255).astype(np.uint8));rows.append(np.hstack(c))
cv2.imwrite("strip.png",np.vstack(rows))
