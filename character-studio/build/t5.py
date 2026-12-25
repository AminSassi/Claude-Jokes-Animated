# quick look at retargeted frames
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from retarget import *
out=sys.argv[-1]; S_='C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad'; J={k:np.array(v) for k,v in json.load(open(out+'/joints.json'))['J'].items()}
rig=bpy.data.objects['Rig']; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; order=[b.name for b in rig.data.bones]; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
rt=Retarget([S_+'/ual1.npz',S_+'/ual2.npz'],J,par,order); print('INFO x leg scale',round(rt.k,3))
def apply(M):
    for b in order: P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
    bpy.context.view_layer.update()
rig.animation_data_clear() if rig.animation_data else None
for o in bpy.data.objects:
    if o.name.startswith('Prop_'): o.hide_render=True
want=json.load(open(out+'/look.json')); c=studio((380,520),6)
for i,(n,f,view) in enumerate(want):
    C=rt.clip(n); M=rt.frame(C[min(f,len(C)-1)]); apply(M); dg=bpy.context.evaluated_depsgraph_get(); z=vco(bpy.data.objects['Shoes'].evaluated_get(dg).to_mesh())[:,2].min(); h=ap(M['hips'],J['hips'][None])[0]; print('INFO x',n,f,'lowest shoe cm',round(z*100,1),'hip',h.round(2)); T_=Vector((h[0],h[1],max(.55,h[2]-.02)))
    shoot(c,T_+Vector({'f':(.9,-4.6,.35),'s':(4.6,-.7,.3),'b':(-1,4.6,.3)}[view]),T_,f'{out}/look_{i:02d}.png',72)
