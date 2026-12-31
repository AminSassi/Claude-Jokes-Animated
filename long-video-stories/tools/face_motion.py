# How much a FACE changes by itself, head movement removed. python face_motion.py DIR [DIR2] first-last:x,y,w,h ...   (box around the head, 1920x1080)
import cv2,numpy as np,sys
D=[a for a in sys.argv[1:] if ":" not in a or a[1:2]==":" and "," not in a];J=[a for a in sys.argv[1:] if a not in D]
def run(d,job):
    r,b=job.split(":");a,z=map(int,r.split("-"));x,y,w,h=map(int,b.split(","))
    F=[f for f in range(a,z+1) if f%5!=1];G=[cv2.GaussianBlur(cv2.cvtColor(cv2.imread(f"{d}/{f:04d}.jpg")[y:y+h,x:x+w],6),(0,0),1.5).astype(np.float32) for f in F];o=[]
    for p,q in zip(G,G[1:]):
        M=np.eye(2,3,dtype=np.float32)
        try:_,M=cv2.findTransformECC(p,q,M,cv2.MOTION_AFFINE,(3,40,1e-4),None,5)
        except cv2.error:continue
        W=cv2.warpAffine(q,M,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP);d0=np.abs(W-p)[int(h*.15):int(-h*.1),int(w*.15):int(-w*.15)];o.append((d0>22).mean()*100)
    o=np.array(o);still=run_=0
    for v in o:
        run_=run_+1 if v<.25 else 0;still=max(still,run_)
    return f"changes in {100*(o>.25).mean():3.0f}% of drawings, average {o.mean():.2f}% of the face, longest still {still} drawings ({still/24:.2f}s)"
for j in J:
    for d in D:print(j.split(":")[0],("ref " if d==D[0] else "ours"),run(d,j))
