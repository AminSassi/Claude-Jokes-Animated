import sys,os,json,pickle; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stance import *
from types import SimpleNamespace as NS
out=sys.argv[-1]; S_='C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad'; J={k:np.array(v) for k,v in json.load(open(out+'/joints.json'))['J'].items()}
g=pickle.load(open(out+'/grips.pkl','rb')); Hd={k:NS(**v) for k,v in g['H'].items()}
rig=bpy.data.objects['Rig']; par={b.name:(b.parent.name if b.parent else None) for b in rig.data.bones}; order=[b.name for b in rig.data.bones]; rest={b.name:np.array(b.matrix_local) for b in rig.data.bones}
for pb in rig.pose.bones: pb.rotation_mode='QUATERNION'
if rig.animation_data: rig.animation_data_clear()
rt=Retarget([S_+'/ual1.npz',S_+'/ual2.npz'],J,par,order); st=Stand(rt,Hd,g['REL'])
def apply(M):
    for b in order: P0=M[par[b]]@rest[par[b]] if par[b] else np.eye(4); L=(np.linalg.inv(rest[par[b]]) if par[b] else np.eye(4))@rest[b]; rig.pose.bones[b].matrix_basis=Matrix(np.linalg.inv(P0@L)@M[b]@rest[b])
    bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.name.startswith('Prop_'): o.hide_render=True
M=st.frame(0); apply(M); dg=bpy.context.evaluated_depsgraph_get(); sh=bpy.data.objects['Shoes'].evaluated_get(dg).to_mesh(); z=vco(sh); print('INFO x shoes low L/R cm',round(z[z[:,0]>0.02][:,2].min()*100,2),round(z[z[:,0]<0.02][:,2].min()*100,2))
for q in 'LR': E=ap(M['forearm.'+q],J['elbow'+q][None])[0]; print('INFO x elbow',q,E.round(3),'wrist',ap(M['hand.'+q],J['wrist'+q][None])[0].round(3))
c=studio((560,980),16)
for i,p in enumerate([(0,-5,1.15),(-2.6,-4.2,1.2),(5,0,1.1),(1.5,4.7,1.2)]): shoot(c,p,(0,0,.88),f'{out}/st_{i}.png',88)
