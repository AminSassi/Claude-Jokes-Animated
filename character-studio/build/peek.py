import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
for o in bpy.data.objects:
    if o.type=='MESH' and not o.name.startswith('Prop_'): c=vco(o.data); print('INFO x',o.name,len(c),'faces',len(o.data.polygons),'quads',sum(len(p.vertices)==4 for p in o.data.polygons),c.min(0).round(3),c.max(0).round(3),[m.name for m in o.data.materials],[u.name for u in o.data.uv_layers])
