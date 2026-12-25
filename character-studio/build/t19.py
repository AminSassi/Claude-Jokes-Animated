import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from skin import *
# always from s4.blend: s6.blend already wears the finished skin
assert 'Skin_FaceR' not in bpy.data.materials,'wrong input: skin already applied'
rig=bpy.data.objects['Rig']; rig.animation_data_clear()
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update(); skin(sys.argv[-1],only=os.environ['TILE'])
