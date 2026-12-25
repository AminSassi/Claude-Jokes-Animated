# quick look at the shirt in bending poses, straight from s3d + saved moves
import sys,os,json,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
out=sys.argv[-1]; rig=bpy.data.objects['Rig']; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; order=[b.name for b in rig.data.bones]; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}; c=studio((900,900),12); k=0
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
A={}
for f in glob.glob(out+'/moves_*.npz'):
    z=np.load(f); A.update({n:z[n] for n in z.files if '|' not in n})
for n,fr in (('GetUp',.4),('Sit',.3),('Kneel',.3)):
    M=A[n][int(fr*(len(A[n])-1))]; M={b:M[i] for i,b in enumerate(order)}
    for b in order:
        P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
    bpy.context.view_layer.update(); q=rig.pose.bones['hips'].head; shoot(c,(q.x+.35,q.y-1.5,q.z+.25),(q.x,q.y,q.z),f'{out}/sz_{k}.png',90); k+=1
