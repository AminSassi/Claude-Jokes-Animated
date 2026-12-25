# the man's whole bare body on his own bones, ready for the closet cutter
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build'))
from common import *
out=sys.argv[-1]; old=bpy.data.objects['Body']; old.name='Body_keep'
with bpy.data.libraries.load(out+'/../build/s1.blend') as (a,b): print('INFO x in s1',[o for o in a.objects]); b.objects=['Body']
o=b.objects[0]; bpy.context.scene.collection.objects.link(o); o.name='Body'; c=vco(o.data); k=vco(old.data); print('INFO x body',len(c),c.min(0).round(3),c.max(0).round(3),'groups',len(o.vertex_groups),'keys',bool(o.data.shape_keys),[u.name for u in o.data.uv_layers],'attrs',[a.name for a in o.data.attributes])
from mathutils.kdtree import KDTree
t=KDTree(len(c)); [t.insert(Vector(p),i) for i,p in enumerate(c)]; t.balance(); d=np.array([t.find(Vector(p))[2] for p in k[::50]]); print('INFO x same as the finished body, mm: median',round(float(np.median(d))*1000,2),'largest',round(float(d.max())*1000,2))
rig=bpy.data.objects['Rig']; [o.modifiers.remove(m) for m in list(o.modifiers)]; o.parent=rig; o.modifiers.new('Armature','ARMATURE').object=rig
if rig.animation_data: rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.ops.wm.save_as_mainfile(filepath=out+'/w1c.blend',compress=True)
