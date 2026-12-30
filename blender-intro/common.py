import bpy,math,sys
from mathutils import Vector,Matrix,Euler
FPS=30; D=bpy.data
def arg(k,d=None):
    a=sys.argv[sys.argv.index('--')+1:]
    return a[a.index(k)+1] if k in a else d
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.fps=FPS; s.render.engine='BLENDER_EEVEE'; s.eevee.taa_render_samples=int(arg('samples',16)); s.eevee.use_raytracing=True
    k=float(arg('scale','.5')); s.render.resolution_x=1080; s.render.resolution_y=1920; s.render.resolution_percentage=int(k*100); s.view_settings.look='AgX - Medium High Contrast'
    w=D.worlds.new('w'); s.world=w; w.use_nodes=True
    c=D.cameras.new('cam'); o=D.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.sensor_fit='HORIZONTAL'; c.angle_x=math.radians(32); c.clip_start=.005; c.clip_end=900
    return s,o,w.node_tree.nodes['Background']
def mat(n,c,r=.6,m=0,e=0):
    x=D.materials.new(n); x.use_nodes=True; b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e; x['b']=b.name; return x
def bs(x): return next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED')
def lathe(n,prof,m,N=128,closed=False):
    P=prof+([prof[0]] if closed else []); V=[(r*math.cos(2*math.pi*a/N),r*math.sin(2*math.pi*a/N),z) for r,z in P for a in range(N)]
    F=[(i*N+a,i*N+(a+1)%N,(i+1)*N+(a+1)%N,(i+1)*N+a) for i in range(len(P)-1) for a in range(N)]; me=D.meshes.new(n); me.from_pydata(V,[],F); me.update()
    for p in me.polygons: p.use_smooth=True
    me.materials.append(m); o=D.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
def prim(k,m,**a):
    getattr(bpy.ops.mesh,'primitive_'+k+'_add')(**a); o=bpy.context.object; o.data.materials.append(m)
    if k!='cube' and k!='plane':
        for p in o.data.polygons: p.use_smooth=True
    return o
def light(t,loc,to,e,c,size=1):
    l=D.lights.new(t,t); l.energy=e; l.color=c
    if t=='AREA': l.size=size
    if t in('POINT','SPOT'): l.shadow_soft_size=size
    o=D.objects.new(t,l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sm(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
def keys(K):
    "smooth curve through (time,value) pairs, never overshoots"
    X=[k[0] for k in K]; Y=[k[1] for k in K]; n=len(K); d=[(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(n-1)]; m=[0]*n
    for i in range(1,n-1):
        if d[i-1]*d[i]>0: h0=X[i]-X[i-1]; h1=X[i+1]-X[i]; w1=2*h1+h0; w2=h1+2*h0; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    def f(t):
        if t<=X[0]: return Y[0]
        if t>=X[-1]: return Y[-1]
        i=max(j for j in range(n-1) if X[j]<=t); h=X[i+1]-X[i]; u=(t-X[i])/h
        return (1+2*u)*(1-u)**2*Y[i]+u*(1-u)**2*h*m[i]+u*u*(3-2*u)*Y[i+1]+u*u*(u-1)*h*m[i+1]
    return f
def show(o,on):
    o.hide_render=not on
def moonmix(x):
    "pale moon surface as a node group output, same recipe on the moon and on grandpa's scalp"
    nt=x.node_tree; N=nt.nodes; g=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); n=N.new('ShaderNodeTexNoise'); r=N.new('ShaderNodeValToRGB'); e=N.new('ShaderNodeEmission'); n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.6
    r.color_ramp.elements[0].position=.36; r.color_ramp.elements[0].color=(.33,.34,.37,1); r.color_ramp.elements[1].position=.62; r.color_ramp.elements[1].color=(.80,.80,.78,1)
    L=nt.links; L.new(mp.outputs[0],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],e.inputs[0]); return g,mp,n,e
def run(s,frames,out,tick):
    bpy.app.driver_namespace['x']=1
    for f in frames:
        s.frame_set(f); tick(f/FPS,f); s.render.filepath=f'{out}/{f:04d}.png'; bpy.ops.render.render(write_still=True)
def which():
    a=arg('frames','1-10'); o=[]
    for p in a.split(','):
        q=p.split('-'); st=1
        if ':' in q[-1]: q[-1],st=q[-1].split(':')
        o+=range(int(q[0]),int(q[-1])+1,int(st))
    return o
