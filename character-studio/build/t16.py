import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
S=sys.argv[-1]+'/' ; S='C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad/prev/'
for n in ('lambert3SG_Diffuse','PantsFabric_Diffuse'):
    i=bpy.data.images[n]; i.filepath_raw=S+n+'.png'; i.file_format='PNG'; i.save()
o=bpy.data.objects['Body']; me=o.data; co=vco(me); uv=np.empty(len(me.uv_layers[0].data)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); me.calc_loop_triangles(); T=np.array([t.loops[:] for t in me.loop_triangles]); V=np.array([t.vertices[:] for t in me.loop_triangles])
c3=co[V].mean(1); t=np.floor(uv[T].mean(1)).astype(int); a3=np.linalg.norm(np.cross(co[V[:,1]]-co[V[:,0]],co[V[:,2]]-co[V[:,0]]),axis=1)/2; e1=uv[T[:,1]]-uv[T[:,0]]; e2=uv[T[:,2]]-uv[T[:,0]]; a2=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2
for k in np.unique(t,axis=0): s=(t==k).all(1); r=np.sqrt(a3[s]/np.maximum(a2[s],1e-12)); print('INFO x tile',k,'tris',s.sum(),'z',c3[s,2].min().round(2),c3[s,2].max().round(2),'x',c3[s,0].min().round(2),c3[s,0].max().round(2),'m per uv p10/50/90',np.percentile(r,[10,50,90]).round(3))
f=(c3[:,2]>1.52)&(c3[:,1]<-.06); print('INFO x face tiles',np.unique(t[f],axis=0,return_counts=True))
for n in ('Shirt','Trousers'):
    o=bpy.data.objects[n]; me=o.data; co=vco(me); uv=np.empty(len(me.uv_layers[0].data)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); me.calc_loop_triangles(); T=np.array([t.loops[:] for t in me.loop_triangles]); V=np.array([t.vertices[:] for t in me.loop_triangles]); a3=np.linalg.norm(np.cross(co[V[:,1]]-co[V[:,0]],co[V[:,2]]-co[V[:,0]]),axis=1)/2; e1=uv[T[:,1]]-uv[T[:,0]]; e2=uv[T[:,2]]-uv[T[:,0]]; a2=np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0])/2; r=np.sqrt(a3/np.maximum(a2,1e-12)); print('INFO x',n,'m per uv',np.percentile(r,[5,25,50,75,95]).round(2))
