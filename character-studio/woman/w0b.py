import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','build'))
from common import *
import json
Z=np.load(sys.argv[-1]+'/bodies.npz'); K=1.76/np.ptp(Z['m_lo'][:,2]); 
for o in bpy.data.objects:
    if o.type=='MESH' and not o.name.startswith('Prop_'): me=o.data; print('INFO x',o.name,len(me.vertices),'keys',len(me.shape_keys.key_blocks)-1 if me.shape_keys else 0,'mats',[m.name for m in me.materials],[a.name for a in me.attributes if not a.name.startswith('.')][:9],[u.name for u in me.uv_layers],'mods',[m.type for m in o.modifiers])
B=bpy.data.objects['Body']; co=vco(B.data)
if len(co)==len(Z['m_hi']):
    M=Z['m_lo']; P=Z['m_hi']; print('INFO x body aligned, mean gap mm to plain male',(np.linalg.norm(co-(P-[0,0,M[:,2].min()])*K,axis=1).mean()*1000).round(1))
print('INFO x rig bones',len(bpy.data.objects['Rig'].data.bones))
