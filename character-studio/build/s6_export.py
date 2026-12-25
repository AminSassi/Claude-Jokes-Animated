# Final model file: rest pose, all props at the scene root, face shapes; moves are injected by inject.py
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import props,detail
out=sys.argv[-1]; rig=bpy.data.objects['Rig']
if rig.animation_data: rig.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for pb in rig.pose.bones: pb.matrix_basis=Matrix.Identity(4)
props.build(back=.418)
_p=bpy.data.objects.get('Prop_Paper')
if _p:   # the thumbs hold the sheet by its edge
    _w=max(abs(v.co.x) for v in _p.data.vertices)
    if _w>.102:
        for v in _p.data.vertices: v.co.x*=.101/_w
# skin that can never be seen goes: everything well under the shirt and trousers
import bmesh
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
B=bpy.data.objects['Body']; co=vco(B.data); nr=np.empty(len(co)*3); B.data.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3); cl=[BVHTree.FromPolygons(vco(bpy.data.objects[n].data).tolist(),[tuple(p.vertices) for p in bpy.data.objects[n].data.polygons]) for n in ('Shirt','Trousers','Shoes')]
cov=np.zeros(len(co),bool); idx=np.nonzero(co[:,2]<1.52)[0]
for i in idx:
    p=Vector(co[i]); n=Vector(nr[i]); cov[i]=any(t.ray_cast(p-n*.004,n,.06)[0] is not None for t in cl)
op=np.nonzero(~cov)[0]; big=[i for i in op if co[i,2]>1.36 and abs(co[i,0])<.13 or abs(co[i,0])>.30]; kd=KDTree(len(big)); [kd.insert(Vector(co[i]),i) for i in big]; kd.balance(); dead=np.zeros(len(co),bool)
for i in idx:
    if (cov[i] or i not in set()) and kd.find(Vector(co[i]))[2]>.030: dead[i]=True
bm=bmesh.new(); bm.from_mesh(B.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(dead)[0]],context='VERTS'); bm.to_mesh(B.data); bm.free(); print('INFO x hidden skin removed',int(dead.sum()),'of',len(co),'keys left',len(B.data.shape_keys.key_blocks))
# teeth: front ones visible, back ones lower
o=bpy.data.objects['Teeth']; low=np.zeros(len(o.data.vertices),bool)
for p in o.data.polygons:
    if 'Lower' in o.data.materials[p.material_index].name: low[list(p.vertices)]=True
b=np.empty(len(low)*3); o.data.shape_keys.key_blocks[0].data.foreach_get('co',b); b=b.reshape(-1,3); fr=np.clip((-.112-b[:,1])/.026,0,1); fr=fr*fr*(3-2*fr); dz=np.where(low,.0022*fr-.0065*(1-fr),-.0030*fr+.0035*(1-fr))
for k in o.data.shape_keys.key_blocks: q=np.empty(len(low)*3); k.data.foreach_get('co',q); q=q.reshape(-1,3); q[:,2]+=dz; k.data.foreach_set('co',q.ravel())
detail.apply(out)
if os.path.exists(out+'/w2_hair.py'):   # the woman grows her own hair
    sys.path.insert(0,out); import w2_hair; w2_hair.build(out,rig)
print('INFO x teeth y',b.min(0).round(3),b.max(0).round(3))
for o in bpy.data.objects:
    if o.name.startswith('Prop_'): o.parent=None; o.constraints.clear(); o.matrix_world=Matrix.Identity(4); o.hide_set(False); o.hide_viewport=False
    if o.type=='MESH' and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value=0
        print('INFO x keys',o.name,len(o.data.vertices),len(o.data.shape_keys.key_blocks)-1)
bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.type in ('MESH','ARMATURE'): o.select_set(True)
print('INFO x objects',[o.name for o in bpy.context.selected_objects])
bpy.ops.export_scene.gltf(filepath=out+'/rest.glb',export_format='GLB',use_selection=True,export_animations=False,export_image_format='WEBP',export_image_quality=88,export_vertex_color='MATERIAL',export_skins=True,export_morph=True,export_morph_normal=True,export_try_sparse_sk=True,export_rest_position_armature=True)
bpy.ops.wm.save_as_mainfile(filepath=out+'/s6.blend',compress=True)
