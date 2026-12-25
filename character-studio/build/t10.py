import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils.bvhtree import BVHTree
S='C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad'; z=np.load(S+'/jface.npz'); B=bpy.data.objects['Body']; co=vco(B.data)
def prof(co,F,n,z0,z1):
    b=BVHTree.FromPolygons(co.tolist(),F); 
    for x in (0,):
        r=[]
        for q in np.arange(z1,z0,-.002): h=b.ray_cast(Vector((x,-.6,q)),Vector((0,1,0))); r.append((round(q,3),round(h[0].y*1000,1) if h[0] else None))
        print('INFO x',n,r)
prof(z['base'],z['head'].tolist(),'jake',1.40,1.54)
prof(co,[tuple(p.vertices) for p in B.data.polygons],'ours',1.50,1.64)
fs=np.empty(len(B.data.polygons),int); B.data.attributes['fset'].data.foreach_get('value',fs); v7=set();v8=set()
for p in B.data.polygons:
    (v7 if fs[p.index]==7 else v8 if fs[p.index]==8 else set()).update(p.vertices)
l=co[list(v7&v8)]; o=np.argsort(l[:,0]); l=l[o]; print('INFO x lipline n',len(l)); 
for x in np.linspace(-.043,.043,15): q=l[np.abs(l[:,0]-x)<.0025]; print('INFO x lip x',round(x,3),'front y',q[:,1].min().round(4) if len(q) else None,'z',q[q[:,1].argmin(),2].round(4) if len(q) else None)
# jake lips: lower lip vertices drop with Mouth_Open
b=z['base']; k=z['k_Mouth_Open']; f=(b[:,1]<.02)&(b[:,2]>1.42)&(b[:,2]<1.50); print('INFO x jake lower front verts',((k[:,2]<-.004)&f).sum())
for x in np.linspace(-.03,.03,13):
    q=np.nonzero(f&(np.abs(b[:,0]-x)<.0025)&(b[:,1]<b[f&(np.abs(b[:,0]-x)<.004)][:,1].min()+.02))[0]; q=q[np.argsort(-b[q,2])]; print('INFO x jx',round(x,3),[(round(b[i,2]*1000),round(b[i,1]*1000),round(k[i,2]*1000,1)) for i in q[:16]])
