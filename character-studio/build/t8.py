import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
for m in bpy.data.objects['Shirt'].data.materials: 
    for n in m.node_tree.nodes: print('INFO x',m.name,n.type,n.name,(n.image.name,tuple(n.image.size),n.image.colorspace_settings.name) if n.type=='TEX_IMAGE' and n.image else '',[l.to_node.name+'.'+l.to_socket.name for o in n.outputs for l in o.links])
