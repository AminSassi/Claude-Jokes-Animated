"""ring -> cup -> sea -> moon, one camera. Same gold ring object is the rim of the cup."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
s,cam,bg=start(); SW1,SW2=1.72,3.02
gold=mat('gold',(.86,.55,.19),.24,1); gb=bs(gold); gb.inputs['Emission Color'].default_value=(.9,.52,.15,1)
clay=mat('clay',(.34,.33,.32),.55); dark=mat('table',(.10,.075,.058),.5); cof=mat('coffee',(.012,.009,.008),.12); por=mat('cup',(.62,.60,.57),.28); gold2=mat('gold2',(.86,.55,.19),.24,1); seaM=mat('sea',(.012,.017,.024),.16)
ring=lathe('ring',[(.92,-.17),(.915,0),(.92,.17),(.945,.2),(.98,.2),(1,.16),(1.012,0),(1,-.16),(.98,-.2),(.945,-.2)],gold,192,True)
t1=prim('plane',dark,size=40,location=(0,0,-.2)); t2=prim('plane',dark,size=40,location=(0,0,-1.62))
cup=lathe('cup',[(.94,.17),(.92,-.1),(.80,-1.0),(.5,-1.35),(0,-1.36)],por); cupo=lathe('cupo',[(.99,.15),(.97,-.2),(.86,-1.0),(.56,-1.42),(.56,-1.5)],por)
sau=lathe('saucer',[(0,-1.5),(.8,-1.5),(1.5,-1.36),(1.78,-1.26),(1.80,-1.29),(1.5,-1.42),(.8,-1.6)],por); sr=lathe('sr',[(1.75,-1.27),(1.80,-1.25),(1.82,-1.28)],gold2,128,True)
han=prim('torus',por,location=(1.33,0,-.55),rotation=(math.pi/2,0,0),major_radius=.42,minor_radius=.075,major_segments=64)
coffee=lathe('coffee',[(0,-.15),(.93,-.15)],cof)
CUP=[t2,cup,cupo,sau,sr,han,coffee]
me=D.meshes.new('sea'); me.from_pydata([(0,0,0)],[],[]); sea=D.objects.new('sea',me); s.collection.objects.link(sea); me.materials.append(seaM); sea.location=(-60,0,-.15)
oc=sea.modifiers.new('o','OCEAN'); oc.geometry_mode='GENERATE'; oc.repeat_x=4; oc.repeat_y=5; oc.resolution=14; oc.viewport_resolution=14; oc.spatial_size=40; oc.size=1; oc.wind_velocity=7; oc.choppiness=1.0; oc.wave_alignment=.3; oc.random_seed=3
nt=seaM.node_tree; bp=nt.nodes.new('ShaderNodeBump'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=6; gc=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(gc.outputs['Position'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bs(seaM).inputs['Normal']); bp.inputs['Distance'].default_value=.12
# the moon's own reflection, worked out per wave, so it is there even while the moon is still out of the picture
def vm(op): q=nt.nodes.new('ShaderNodeVectorMath'); q.operation=op; return q
neg=vm('SCALE'); neg.inputs['Scale'].default_value=-1; rf=vm('REFLECT'); dt=vm('DOT_PRODUCT'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHERSTEP'; mr.inputs[1].default_value=.962; mr.inputs[2].default_value=.996; ge=nt.nodes.new('ShaderNodeMixRGB'); gl=nt.links.new
gl(gc.outputs['Incoming'],neg.inputs[0]); gl(neg.outputs[0],rf.inputs[0]); gl(bp.outputs[0],rf.inputs[1]); gl(rf.outputs[0],dt.inputs[0]); gl(dt.outputs['Value'],mr.inputs[0]); gl(mr.outputs[0],ge.inputs[0]); ge.inputs[1].default_value=(.006,.011,.019,1); ge.inputs[2].default_value=(.62,.66,.70,1); gl(ge.outputs[0],bs(seaM).inputs['Emission Color'])
M=Vector((0,75,19)); R=11; mm=D.materials.new('moon'); mm.use_nodes=True; g,mp,n,e=moonmix(mm); n.inputs['Scale'].default_value=.22; mm.node_tree.links.new(g.outputs['Object'],mp.inputs[0]); mm.node_tree.links.new(e.outputs[0],next(q for q in mm.node_tree.nodes if q.type=='OUTPUT_MATERIAL').inputs[0]); moon=prim('uv_sphere',mm,radius=R,location=M,segments=128,ring_count=64)
lamp=light('SPOT',(-2.2,-1.5,6),(0,0,0),900,(1,.80,.55),.35); lamp.data.spot_size=math.radians(58); lamp.data.spot_blend=.9; fill=light('AREA',(5,4,5),(0,0,0),90,(.55,.68,1),4); sun=light('SUN',tuple(M),(0,0,0),0,(.80,.88,1)); sun.data.angle=.30; s.eevee.use_raytracing=False
st=mat('steam',(1,1,1),1); q=st.node_tree; tr=q.nodes.new('ShaderNodeBsdfTransparent'); em=q.nodes.new('ShaderNodeEmission'); mx=q.nodes.new('ShaderNodeMixShader'); gr=q.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; tc=q.nodes.new('ShaderNodeTexCoord'); mu=q.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; ns=q.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=2.2; m2=q.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; em.inputs[0].default_value=(.6,.6,.62,1)
for a,b in((tc.outputs['Object'],gr.inputs[0]),(tc.outputs['Object'],ns.inputs[0]),(gr.outputs[1],mu.inputs[0]),(ns.outputs[0],mu.inputs[1]),(mu.outputs[0],m2.inputs[0]),(m2.outputs[0],mx.inputs[0]),(tr.outputs[0],mx.inputs[1]),(em.outputs[0],mx.inputs[2]),(mx.outputs[0],next(z for z in q.nodes if z.type=='OUTPUT_MATERIAL').inputs[0])): q.links.new(a,b)
st.surface_render_method='BLENDED'; puffs=[prim('plane',st,size=2) for _ in range(6)]
Z=keys([(1.6,5.6),(2.15,5.2),(2.7,2.6),(3.02,1.0),(3.5,.42),(4.1,.62),(4.7,2.2),(5.3,7.0),(5.95,13.2)]); Y=keys([(2.95,0),(3.12,.12),(3.6,2.4),(4.2,11),(4.8,28),(5.4,48),(5.95,60.5)]); RX=keys([(2.75,0),(3.0,3.5),(3.36,70),(3.76,98),(4.6,101),(5.2,104)])
BASE={m:(tuple(bs(m).inputs['Base Color'].default_value),bs(m).inputs['Specular IOR Level'].default_value) for m in(dark,por,gold2,cof)}
def dimm(m,k):
    c,q=BASE[m]; bs(m).inputs['Base Color'].default_value=(c[0]*k,c[1]*k,c[2]*k,1); bs(m).inputs['Specular IOR Level'].default_value=q*k; bs(m).inputs['Coat Weight'].default_value=0
    if m is gold2: bs(m).inputs['Specular Tint'].default_value=(k,k,k,1)
def tick(t,f):
    a=sm(-.15,1.62,t); r=math.radians(76*(1-a)); d=6.0-.4*a
    if t<1.65: cam.location=(0,-d*math.sin(r),d*math.cos(r)); cam.rotation_euler=(r,0,0)
    else:
        p=Vector((0,Y(t),Z(t))); cam.location=p; v=M-p; look=90+math.degrees(math.atan2(v.z,v.y)); w=sm(4.3,5.3,t); cam.rotation_euler=(math.radians(RX(t)*(1-w)+look*w),0,0)
    u=min(1,t/1.46); b=math.radians(80)*(1-u**1.7)**.8 if u<1 else 0; ph=2*math.pi*(1.15*t+.75*t*t); ring.matrix_world=Matrix.Translation((0,0,1.0*math.sin(b)-.0+.0*b))@Matrix.Rotation(ph,4,'Z')@Matrix.Rotation(b,4,'X')@Matrix.Rotation(-ph*.8,4,'Z')
    A,B,C=t<SW1,SW1<=t<SW2,t>=SW2; show(t1,A); [show(o,B) for o in CUP]; show(ring,A or B); show(sea,C); show(moon,C); [show(o,B or t<3.5) for o in puffs]
    dip=1-sm(1.46,1.68,t)+sm(1.76,2.2,t); fade=sm(0,.35,t); on=fade; [dimm(m,min(1,dip)) for m in BASE]; lamp.data.energy=1500*on*(1-sm(3.05,3.6,t)); fill.data.energy=150*on*(1-sm(3.1,3.7,t));  sun.data.energy=0; bs(seaM).inputs['Emission Strength'].default_value=sm(2.95,3.2,t); dt.inputs[1].default_value=(M-cam.location).normalized()
    n=sm(2.95,3.35,t); w=.004*fade*min(1,dip); bg.inputs[0].default_value=(w*(1-n)+.012*n,w*(1-n)+.018*n,w*(1-n)+.032*n,1); bg.inputs[1].default_value=1
    oc.time=t*1.6+3; oc.wave_scale=.02+.42*sm(2.95,3.7,t); bp.inputs['Strength'].default_value=.12+.45*sm(2.95,3.6,t)
    for i,o in enumerate(puffs):
        k=(t-2.0)/1.0+i/6; j=k%1; z=.1+j*2.6; o.location=(.35*math.sin(i*2.1+t),.35*math.cos(i*1.7+t*.7),z); q=.55+.7*j; o.scale=(q,q,q); o.rotation_euler=cam.rotation_euler
        if z>cam.location.z-.35: o.hide_render=True
    m2.inputs[1].default_value=.08*sm(1.95,2.5,t)*(1-sm(2.55,2.88,t))
run(s,which(),arg('out'),tick)