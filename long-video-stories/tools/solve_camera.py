# Camera of a shot from a few points read by hand off the picture. Edit PTS; units metres, y up; camera = x,y,z,yaw,pitch,roll.
# Lessons: 3 floor corners alone gave a camera that fitted the points but leaned 13 degrees. Always add a VERTICAL edge (LINE).
# Start each frame from the frame before it, and weigh staying close, or the camera jumps between equally good answers.
import json,numpy as np
from scipy.optimize import least_squares
F=1650. # focal length in pixels at 1920 wide
def pr(c,p):
    x,y,z,a,b,r=c;fw=np.array([np.sin(a)*np.cos(b),np.sin(b),-np.cos(a)*np.cos(b)]);rt=np.array([np.cos(a),0,np.sin(a)]);u=np.cross(rt,fw);A=rt*np.cos(r)+u*np.sin(r);U=u*np.cos(r)-rt*np.sin(r);d=np.array(p,float)-[x,y,z];w=max(d@fw,.05);return np.array([960+F*(d@A)/w,540-F*(d@U)/w])
# EXAMPLE DATA: made from a known camera so you can see it work. Replace with points read off your picture.
TRUE=[.4,1.3,2.6,1.5,-.25,.03];PTS={0:[(w,pr(TRUE,w)) for w in((3,0,1.5),(3,0,2.6),(3,0,3.6))]};a,b=pr(TRUE,(3,0,2)),pr(TRUE,(3,1,2));LINE={0:((3,0,2),(3,1,2),a[0]+(b[0]-a[0])*(0-a[1])/(b[1]-a[1]))} # edge bottom, edge top, x where that edge meets the top of the picture
q=None;out={}
for k,P in PTS.items():
    def err(c):
        e=[pr(c,w)-s for w,s in P]+[[c[5]*30]] # people hold cameras nearly level
        if k in LINE:
            lo,hi=pr(c,LINE[k][0]),pr(c,LINE[k][1]);e.append([1.5*(lo[0]+(hi[0]-lo[0])*(0-lo[1])/(hi[1]-lo[1]-1e-6)-LINE[k][2])])
        if q is not None:e.append((c-q)*[25,25,25,60,60,60])
        return np.concatenate(e)
    S=[q] if q is not None else [[0,y,3,1.5,p,0] for y in(.4,1,1.6) for p in(-.4,0,.3)]
    q=min((least_squares(err,s) for s in S),key=lambda r:r.cost).x;out[k]=q.round(4).tolist();print(k,out[k],"worst px",abs(err(q)).max().round(1))
json.dump(out,open("cameras.json","w"))
