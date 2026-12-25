# All garments in one file, on the character's bones. blender -b wardrobe.blend -P closet_export.py -- <folder>
import sys,os; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); sys.path.insert(0,os.path.join(H_,'..','build'))
from skin import *
from detail import tiled,mpu
out=sys.argv[-1]; img=lambda p:bpy.data.images.load(p); N={k:img(f'{out}/tex/{k}_Normal.png') for k in ('knit','weave','twill','leather') if os.path.exists(f'{out}/tex/{k}_Normal.png')}; N.setdefault('knit',N['weave'])
ac=np.load(out+'/armcol.npz'); kd=KDTree(len(ac['co'])); [kd.insert(Vector(c),i) for i,c in enumerate(ac['co'])]; kd.balance(); keep=[]
HOW=dict(Top_Knit=('knit',.0190,.75,.88),Top_Jumper=('knit',.034,1.0,.92),Top_Turtleneck=('knit',.0130,.45,.80),Top_Tee=('weave',.0120,.35,.86),Top_Blouse=('weave',.0090,.30,.62),Bottom_Wide=('twill',.0165,.60,.95),Bottom_Jeans=('twill',.0200,.95,.93),Bottom_Crop=('twill',.0140,.45,.92),Shoes_Boots=('leather',.045,1.1,.45),Shoes_Sneakers=('leather',.060,.6,.60),Shoes_Flats=('leather',.035,.8,.40),Bottom_Suit=('twill',.0165,.50,.95),Shirt_Man=('weave',.0165,.55,.84))
for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('Top_','Bottom_','Shoes_','Skin_'))]:
    me=o.data; keep.append(o); o.hide_set(False); o.hide_viewport=False; k=mpu(o); idx=np.empty(len(me.polygons),int); me.polygons.foreach_get('material_index',idx); me.materials.clear(); m=bpy.data.materials.new(o.name); m.use_nodes=True; t=m.node_tree; p=t.nodes['Principled BSDF']; me.materials.append(m)
    if o.name.startswith('Skin_'):
        ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.array([[*ac['c'][kd.find(v.co)[1]],1.] for v in me.vertices],np.float32).ravel()); n=t.nodes.new('ShaderNodeVertexColor'); n.layer_name='Col'; t.links.new(n.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; idx[:]=0
    else:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=img(f'{out}/closet/{o.name}.png'); t.links.new(i.outputs[0],p.inputs['Base Color']); w,tile,st,ro=HOW[o.name]; tiled(m,N[w],k/tile,st,me.uv_layers[0].name,0,ro)
        if o.name.startswith('Shoes'): q=bpy.data.materials.new(o.name+'_Sole'); q.use_nodes=True; b=q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.82,.80,.76,1) if 'Sneak' in o.name else (.012,.010,.010,1); b.inputs['Roughness'].default_value=.75; me.materials.append(q)
        else: idx[:]=0
    me.polygons.foreach_set('material_index',idx); me.update(); print('INFO x closet',o.name,len(me.vertices))
rig=bpy.data.objects['Rig']; [setattr(b,'matrix_basis',Matrix.Identity(4)) for b in rig.pose.bones]; bpy.ops.object.select_all(action='DESELECT'); rig.hide_set(False); [o.select_set(True) for o in keep+[rig]]
bpy.ops.export_scene.gltf(filepath=out+'/closet.glb',export_format='GLB',use_selection=True,export_animations=False,export_image_format='WEBP',export_image_quality=86,export_vertex_color='MATERIAL',export_skins=True,export_morph=False,export_rest_position_armature=True); print('INFO x closet MB',round(os.path.getsize(out+'/closet.glb')/1e6,1))
