# quick look at frames of moves: python-free Eevee sheet. MV="Stand:0,Walk:5" VIEW=front|side|q
import sys,os,glob; sys.path.insert(0,'../build')
from common import *
out=sys.argv[-1]; rig=bpy.data.objects['Rig']; order=[str(b) for b in np.load(out+'/collider.npz')['order']]; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; Z={}
for f in glob.glob(out+'/moves_*.npz'):
    z=np.load(f); Z.update({n:z[n] for n in z.files if '|' not in n})
c=studio((420,640),8); k=0; V={'front':(0,-5.2,1.1),'side':(5.2,-.4,1.1),'q':(3.0,-4.2,1.3),'back':(0,5.2,1.1),'top':(.6,-3.6,3.6)}
for it in os.environ['MV'].split(','):
    n,f,v=it.split(':'); M={b:Z[n][int(f)][i] for i,b in enumerate(order)}
    for b in order: P0=M[par[b]] if par[b] in M else np.eye(4); rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@rest[b])@M[b]@rest[b])
    bpy.context.view_layer.update(); h=M['hips'][:3,3]*0; p=np.array(V[v]); shoot(c,p,(0,0,.88),f'{out}/pv_{k:02d}.png',82); k+=1
