import bpy, numpy as np, math
from mathutils import Matrix, Vector, Quaternion
FING=['thumb','index','middle','ring','pinky']
def vco(me):
    a=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(me,a): me.vertices.foreach_set('co',np.asarray(a).ravel()); me.update()
def look(c,p,t): c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def studio(res=(700,800),samples=24):
    sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=samples
    w=bpy.data.worlds.get('stu') or bpy.data.worlds.new('stu'); sc.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.75,.78,.82,1); b.inputs[1].default_value=.55
    for n,e,r in (('key',3.0,(.75,.1,.6)),('rim',1.6,(-1.0,.0,-.5))):
        if n not in bpy.data.objects:
            l=bpy.data.objects.new(n,bpy.data.lights.new(n,'SUN')); l.data.energy=e; l.data.angle=.15; l.rotation_euler=r; sc.collection.objects.link(l)
    c=bpy.data.objects.get('cam') or bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    sc.camera=c; c.data.clip_start=.01; sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'; return c
def shoot(c,p,t,f,lens=60):
    c.data.lens=lens; look(c,p,t); bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True)
