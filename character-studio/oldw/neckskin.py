# the skin of neck and collarbones that is left out under the shirt, for tops with a wide neck. -> neckskin.npz
from common import *; import sys
out=sys.argv[-1]; B=bpy.data.objects['Body']; me=B.data; co=vco(me); n=len(co); nr=np.empty(n*3); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3); names=[g.name for g in B.vertex_groups]; W=np.zeros((n,len(names)),np.float32)
for v in me.vertices:
    for e in v.groups: W[v.index,e.group]=e.weight
me.calc_loop_triangles(); T=np.array([t.vertices[:] for t in me.loop_triangles]); L=np.array([t.loops[:] for t in me.loop_triangles]); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); c=co[T].mean(1); k=(c[:,2]>1.33)&(c[:,2]<1.56)&(np.abs(c[:,0])<.20); print('INFO x neck triangles',int(k.sum()),'materials',[m.name for m in me.materials],'uv',uv.min(0),uv.max(0)); np.savez(out+'/neckskin.npz',co=co,nr=nr,W=W,names=names,T=T[k],UV=uv[L[k]])
