import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import glob
out=sys.argv[-1]; rig=bpy.data.objects['Rig']; order=[b.name for b in rig.data.bones]; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
if rig.animation_data: rig.animation_data_clear()
Z={}
for f in glob.glob(out+'/moves_*.npz'): z=np.load(f); Z.update({k:z[k] for k in z.files})
def apply(A):
    M=dict(zip(order,A))
    for b in order: P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
    bpy.context.view_layer.update()
sys.path.insert(0,out); import props as PR_; PR_.build()
props={o.name[5:]:o for o in bpy.data.objects if o.name.startswith('Prop_')}
for o in props.values(): o.parent=None; o.hide_render=True
c=studio((400,560),6); want=json.load(open(out+'/look.json'))
for i,(n,f,view) in enumerate(want):
    A=Z[n]; f=min(int(f*(len(A)-1)),len(A)-1); apply(A[f])
    for k,o in props.items(): o.hide_render=f'{n}|{k}' not in Z; 
    for k,o in props.items():
        if f'{n}|{k}' in Z: o.matrix_world=Matrix(Z[f'{n}|{k}'][f])
    h=(A[f][order.index('hips')]@np.array([0,0,.95,1]))[:3]; hd=(A[f][order.index('head')]@np.array([0,-.05,1.62,1]))[:3]; hR=(A[f][order.index('hand.R')]@np.r_[json.load(open(out+'/joints.json'))['J']['middle1R'],1])[:3]
    if view[0]=='H': T_=Vector(hd); shoot(c,T_+Vector({'f':(-.35,-1.3,.0),'s':(-1.3,-.35,.05)}[view[1]]),T_,f'{out}/look_{i:02d}.png',60)
    elif view[0]=='R': T_=Vector(hR); shoot(c,T_+Vector({'f':(-.25,-.8,.25),'s':(-.8,-.2,.2),'u':(.2,-.6,.5)}[view[1]]),T_,f'{out}/look_{i:02d}.png',50)
    else: T_=Vector((h[0],h[1],max(.6,h[2]-.03))); shoot(c,T_+Vector({'f':(-.9,-4.6,.35),'g':(.9,-4.6,.35),'s':(-4.6,-.7,.3),'b':(-1,4.6,.3)}[view[0]]),T_,f'{out}/look_{i:02d}.png',76)
