# position + shadow maps for every garment. blender -b wardrobe.blend -P closet_maps.py -- <folder>   (ONLY=a,b to split the work)
import sys,os; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); sys.path.insert(0,os.path.join(H_,'..','build'))
from skin import *
out=sys.argv[-1]; R=2048; cycles(1); sc=bpy.context.scene; os.makedirs(out+'/closet',exist_ok=True)
G_=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('Top_','Bottom_','Shoes_')) and o.name in os.environ.get('ONLY',o.name).split(',')]
for o in G_:
    me=o.data; o.hide_render=False
    for q in bpy.data.objects:
        if q.type=='MESH': q.hide_render=q.name not in (o.name,'Body')
    me.materials.clear(); m=bpy.data.materials.new('b_'+o.name); me.materials.append(m); D={}
    for p in me.polygons: p.material_index=0
    for tag,sp in (('pos',1),('ao',16)):
        im=bpy.data.images.new(tag+o.name,R,R,float_buffer=tag=='pos'); im.colorspace_settings.name='Non-Color'; nt=NT(m); em=nt.t.nodes.new('ShaderNodeEmission'); om=nt.t.nodes.new('ShaderNodeOutputMaterial'); nt.t.links.new(em.outputs[0],om.inputs[0])
        s=nt.n('VectorMath',[nt.n('TexCoord',out=3),(2.,2.,2.)],operation='ADD') if tag=='pos' else nt.n('AmbientOcclusion',{0:(1,1,1,1),'Distance':.035},out=1,samples=8,only_local=True); nt.t.links.new(s,em.inputs[0]); t=nt.t.nodes.new('ShaderNodeTexImage'); t.image=im; nt.t.nodes.active=t
        sc.cycles.samples=sp; sc.render.bake.margin=0 if tag=='pos' else 6; bpy.ops.object.select_all(action='DESELECT'); o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='EMIT'); a=np.empty(R*R*4,np.float32); im.pixels.foreach_get(a); D[tag]=a.reshape(R,R,4)[:,:,:3].copy()
    nr=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',nr); np.savez(f'{out}/closet/{o.name}.npz',pos=D['pos'].astype(np.float32)-2.,has=D['pos'][:,:,0]>.5,ao=(D['ao'][:,:,0]*255).clip(0,255).astype(np.uint8),co=vco(me),nr=nr.reshape(-1,3)); print('INFO x map',o.name,(D['pos'][:,:,0]>.5).mean().round(3))
