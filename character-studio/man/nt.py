import sys,os; sys.path.insert(0,'.'); sys.path.insert(0,'../build')
from common import *; from mathutils.bvhtree import BVHTree
h=np.load('hairline.npz'); HP,C=h['HP'],h['C']; B=bpy.data.objects['Body']; co=vco(B.data); f=[tuple(p.vertices) for p in B.data.polygons if co[p.vertices[0],2]>1.50]; bv=BVHTree.FromPolygons(co.tolist(),f); o=bpy.data.objects['Hair']; H=vco(o.data)[:301*26].reshape(301,26,3)
for a in range(90,181,6):
    d=Vector(HP[a]); hs=[]; p=Vector(C)
    for _ in range(4):
        q=bv.ray_cast(p,d)
        if q[0] is None: break
        hs.append(round((q[0]-Vector(C)).length*1000)); p=q[0]+d*.0005
    P=H[round(a*300/360)]; sd=[]
    for x in P[:10]: n=bv.find_nearest(Vector(x)); sd.append(round((Vector(x)-n[0]).dot(n[1])*1000,1))
    print('INFO x',a,'root z',round(float(P[0,2]),3),'hits mm',hs,'hair above skin',sd)
