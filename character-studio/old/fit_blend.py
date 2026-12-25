# the same ageing on the working file the moves are solved with
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../build']
from common import *; import age
for n in ('Body','Shirt','Trousers'):
    o=bpy.data.objects[n]; me=o.data; D=age.field(vco(me)); print('INFO x',n,'moved mm',round(float(np.linalg.norm(D,axis=1).max())*1000,1),'at',o.matrix_world.translation[:])
    if me.shape_keys:
        for k in me.shape_keys.key_blocks: a=np.empty(len(D)*3); k.data.foreach_get('co',a); k.data.foreach_set('co',(a.reshape(-1,3)+D).ravel())
    setco(me,vco(me)+D)
z=dict(np.load(H+'/../build/collider.npz')); z['co']=z['co']+age.field(z['co']); np.savez_compressed(H+'/collider.npz',**z); bpy.ops.wm.save_as_mainfile(filepath=H+'/s4.blend',compress=True)
