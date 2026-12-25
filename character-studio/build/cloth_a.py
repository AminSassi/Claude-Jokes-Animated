# position / shadow / old colour of every cloth texel + the real seams, for cloth_b.py
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from skin import *
import bmesh
out=sys.argv[-1]; R=4096; cycles(1); nm=os.environ['OBJ']; o=bpy.data.objects[nm]; me=o.data
for q in bpy.data.objects:
    if q.type=='MESH' and q.name not in ('Shirt','Trousers','Body','Belt',nm): q.hide_render=True
mats=list(me.materials); D={}
def run(tag,fn,sp,flt):
    im=bpy.data.images.new(tag,R,R,float_buffer=flt); im.colorspace_settings.name='Non-Color'; new=[]
    for m0 in mats: m=bpy.data.materials.new(tag); nt=NT(m); em=nt.t.nodes.new('ShaderNodeEmission'); om=nt.t.nodes.new('ShaderNodeOutputMaterial'); nt.t.links.new(em.outputs[0],om.inputs[0]); nt.t.links.new(fn(nt,m0),em.inputs[0]); t=nt.t.nodes.new('ShaderNodeTexImage'); t.image=im; nt.t.nodes.active=t; new.append(m)
    for i,m in enumerate(new): me.materials[i]=m
    bpy.context.scene.cycles.samples=sp; bpy.context.scene.render.bake.margin=6; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='EMIT'); a=np.empty(R*R*4,np.float32); im.pixels.foreach_get(a); D[tag]=a.reshape(R,R,4)[:,:,:3].copy()
def off(nt,m0): return nt.n('VectorMath',[nt.n('TexCoord',out=3),(2.,2.,2.)],operation='ADD')
run('pos',off,1,True); run('ao',lambda nt,m0:nt.n('AmbientOcclusion',{0:(1,1,1,1),'Distance':.035},out=1,samples=12),12,False)
def oldc(nt,m0):
    im=next((n.image for n in m0.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
    if im is None: return nt.n('RGB')
    x=nt.t.nodes.new('ShaderNodeTexImage'); x.image=im; x.interpolation='Cubic'; return x.outputs[0]
run('old',oldc,1,False)
bm=bmesh.new(); bm.from_mesh(me); u=bm.loops.layers.uv[0]; E=[]
for e in bm.edges:
    k=0
    if len(e.link_faces)==2:
        a,b=e.link_loops[0],e.link_loops[1]
        if (a[u].uv-b.link_loop_next[u].uv).length+(a.link_loop_next[u].uv-b[u].uv).length>1e-4: k=1
        if e.link_faces[0].material_index!=e.link_faces[1].material_index: k=2
    else: k=3
    if k: E.append((e.verts[0].index,e.verts[1].index,k))
nr=np.empty(len(me.vertices)*3); me.vertices.foreach_get('normal',nr)
np.savez(out+f'/clothmap_{nm}.npz',pos=D['pos'].astype(np.float32)-2.,has=(D['pos'][:,:,0]>.5),ao=(D['ao'][:,:,0]*255).astype(np.uint8),old=(D['old']*255).astype(np.uint8),E=np.array(E),co=vco(me),nr=nr.reshape(-1,3)); print('INFO x maps',nm,D['old'][D['pos'][:,:,0]>.5].mean(0).round(3),'cover',(D['pos'][:,:,0]>.5).mean().round(3))
