# python sheet.py OUT.jpg 10,45,90 COLS 640x360 FRAMEDIR   One picture with many frames. A black tile = that frame does not exist.
import cv2,numpy as np,sys,os
out,fr,c,wh,d=sys.argv[1:6];c=int(c);w,h=map(int,wh.split("x"));I=[]
for f in map(int,fr.split(",")):
    p=f"{d}/{f:04d}.jpg"
    if not os.path.exists(p):print("MISSING",p)
    I.append(cv2.resize(cv2.imread(p),(w,h),interpolation=cv2.INTER_AREA) if os.path.exists(p) else np.zeros((h,w,3),np.uint8))
while len(I)%c:I.append(np.zeros((h,w,3),np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)]))
