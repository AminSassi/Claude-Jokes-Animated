import sys,os; sys.path.insert(0,'../build')
from common import *
def info(o):
    me=o.data; co=vco(me); uv=np.empty(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); t=np.floor(uv).astype(int); print('INFO x',o.name,len(co),'min',co.min(0).round(3),'max',co.max(0).round(3),'attrs',[a.name for a in me.attributes][:12],'groups',len(o.vertex_groups),'keys',len(me.shape_keys.key_blocks) if me.shape_keys else 0)
    for k in sorted(set(map(tuple,t))): m=(t==k).all(1); c=co[vi[m]]; print('INFO x   tile',k,int(m.sum()),'min',c.min(0).round(2),'max',c.max(0).round(2))
B=bpy.data.objects['Body']; info(B); co=vco(B.data)
for zq in (1.30,1.34,1.38,1.42): m=(np.abs(co[:,2]-zq)<.005)&(np.abs(co[:,0])<.2); print('INFO x body at z',zq,int(m.sum()), co[m].min(0).round(3) if m.any() else '',co[m].max(0).round(3) if m.any() else '')
with bpy.data.libraries.load(os.path.abspath('w1c.blend')) as (a,b): b.objects=['Body']
info(b.objects[0]); print('INFO x mats',[m.name for m in B.data.materials])
