"""moon -> grandpa's bald head -> dirty look -> light off -> title"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from common import *
s,cam,bg=start(); T0=5.70
bpy.ops.import_scene.gltf(filepath='D:/Work/Story Studio/assets/chars/oldman.glb'); r=D.objects['Rig']; body=D.objects['Body']
for o in list(D.objects):
    if o.name.startswith(('Prop_','Icosphere')): D.objects.remove(o)
# the neck under the open collar comes from his wardrobe file
old=set(D.objects); bpy.ops.import_scene.gltf(filepath='D:/Work/Story Studio/assets/chars/closet_oldman.glb'); new=[o for o in D.objects if o not in old]; nk=next(o for o in new if o.name.startswith('Skin_Neck')); wm=nk.matrix_world.copy(); nk.parent=r; nk.matrix_world=wm
for m in nk.modifiers:
    if m.type=='ARMATURE': m.object=r
for o in new:
    if o is not nk: D.objects.remove(o)
# a bald top with his own ring of hair (checked on photos of older men from behind)
h=D.objects['Hair']; import bmesh; b=bmesh.new(); b.from_mesh(h.data); W=h.matrix_world; bmesh.ops.delete(b,geom=[v for v in b.verts if (W@v.co).z>1.683],context='VERTS'); b.to_mesh(h.data); b.free()
for t in list(r.animation_data.nla_tracks): r.animation_data.nla_tracks.remove(t)
a=D.actions['Sit']; r.animation_data.action=a; r.animation_data.action_slot=a.slots[0]; s.frame_set(0); up=bpy.context.view_layer.update; up(); B={p.name:p.matrix_basis.copy() for p in r.pose.bones}; r.animation_data_clear()
for p in r.pose.bones: p.matrix_basis=B[p.name]
up(); RI=r.matrix_world.to_3x3().inverted()
def turn(n,yaw,pitch=0):
    "turn a bone about the room's upright line, then nod it"
    p=r.pose.bones[n]; m=p.matrix.copy(); loc=m.to_translation(); q=Matrix.Rotation(yaw,3,'Z'); q=(RI@q@Matrix.Rotation(pitch,3,'X')@RI.inverted()).to_4x4(); m.translation=(0,0,0); p.matrix=Matrix.Translation(loc)@q@m; up()
def pose(t):
    for p in r.pose.bones: p.matrix_basis=B[p.name]
    up(); k=sm(6.72,7.22,t); k2=sm(6.62,7.08,t); dd=math.radians
    turn('spine',dd(14)*k,dd(-7)); turn('chest',dd(16)*k,dd(-5)); turn('upperchest',dd(14)*k); turn('neck',dd(34)*k2,dd(-6)-dd(10)*k2); turn('head',dd(52)*k2,dd(-4)); turn('upperarm.L',dd(-44)*k)
    p=r.pose.bones['head']; m=p.matrix.copy(); loc=m.to_translation(); RW=r.matrix_world.to_quaternion().to_matrix(); want=(RW.inverted()@Matrix.Rotation(dd(137),3,'Z')@Matrix.Rotation(dd(5),3,'Y')@Matrix.Rotation(dd(-7),3,'X')@RW@r.data.bones['head'].matrix_local.to_3x3()).to_quaternion(); q=m.to_quaternion().slerp(want,k2); p.matrix=Matrix.Translation(loc)@q.to_matrix().to_4x4(); up()
    # face: annoyed, then the three words
    o=dict(browDown=.95*k,squint=.28*k,frown=.7*k,mouthPress=.25*k); w=SAY(t); o['jawOpen']=w[0]; o['mouthO']=w[1]; o['mouthWide']=w[2]; o['lipsOpen']=w[0]*.6
    if w[0]>.02: o['mouthPress']=0; o['frown']=.7*k*(1-min(1,w[0]*2.2))
    bl=math.exp(-((t-6.86)/.045)**2); o['blinkL']=o['blinkR']=bl
    for m in ('Body','Brows','Lashes','Teeth','Tongue'):
        ks=D.objects[m].data.shape_keys
        for q in ks.key_blocks[1:]: q.value=min(1,o.get(q.name,0))
VS=float(arg('voice','7.12')); J=keys([(0,0),(.04,.38),(.10,.24),(.17,.42),(.25,.18),(.34,.03),(.47,.80),(.60,.42),(.72,0)]); O=keys([(0,0),(.09,.7),(.17,.75),(.26,.45),(.33,0)]); WD=keys([(.36,0),(.50,.75),(.62,.45),(.72,0)])
def SAY(t): x=t-VS; return (J(x),O(x) if x<.34 else 0,WD(x) if x>.36 else 0) if 0<x<.72 else (0,0,0)
# the skin starts as the moon and warms into skin; everything else is already in the room
mixes=[]
for m in body.data.materials:
    if m and 'Face' in m.name:
        nt=m.node_tree; out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'); old=out.inputs[0].links[0].from_socket; g,mp,n,e=moonmix(m); n.inputs['Scale'].default_value=24; nt.links.new(g.outputs['Object'],mp.inputs[0]); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(old,mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); mixes.append(mx); bs(m).inputs['Roughness'].default_value=.36
        for l in list(bs(m).inputs['Roughness'].links): nt.links.remove(l)
# small tiled toilet room (grey)
tile=mat('tile',(.42,.47,.47),.25); nt=tile.node_tree; br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Color1'].default_value=(.40,.46,.46,1); br.inputs['Color2'].default_value=(.43,.49,.48,1); br.inputs['Mortar'].default_value=(.20,.22,.22,1); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.15; br.inputs['Row Height'].default_value=.15; br.inputs['Mortar Size'].default_value=.004; gg=nt.nodes.new('ShaderNodeNewGeometry'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cx=nt.nodes.new('ShaderNodeCombineXYZ'); ad=nt.nodes.new('ShaderNodeMath'); L=nt.links
for a_,b_ in((gg.outputs['Position'],sx.inputs[0]),(sx.outputs[0],ad.inputs[0]),(sx.outputs[1],ad.inputs[1]),(ad.outputs[0],cx.inputs[0]),(sx.outputs[2],cx.inputs[1]),(cx.outputs[0],br.inputs['Vector']),(br.outputs[0],bs(tile).inputs['Base Color'])): L.new(a_,b_)
wh=mat('white',(.72,.71,.68),.22); pap=mat('paper',(.80,.79,.76),.85); fl=mat('floor',(.20,.20,.21),.4); mt=mat('chrome',(.6,.6,.62),.2,1); wd=mat('door',(.30,.22,.16),.5)
def box(m,c,d,bev=.02):
    o=prim('cube',m,size=1,location=c); o.scale=d; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); q=o.modifiers.new('b','BEVEL'); q.width=bev; q.segments=4; return o
FW=-1.25; box(tile,(0,FW-.05,1.3),(1.5,.1,2.6),.001); box(tile,(.68,.2,1.3),(.1,3,2.6),.001); box(tile,(-.68,.2,1.3),(.1,3,2.6),.001); box(fl,(0,.2,-.05),(1.5,3,.1),.001); box(wh,(0,.2,2.65),(1.5,3,.1),.001)
box(wd,(-.12,FW+.02,1.0),(.74,.05,2.0),.01); prim('uv_sphere',mt,radius=.032,location=(.17,FW+.09,1.0))
prim('cylinder',mt,radius=.012,depth=.16,location=(.56,-.62,.95),rotation=(0,math.pi/2,0)); prim('cylinder',pap,radius=.058,depth=.11,location=(.55,-.62,.95),rotation=(0,math.pi/2,0)); box(pap,(.55,-.565,.86),(.105,.003,.18),.001)
box(wh,(0,.74,.70),(.46,.18,.40),.03); box(wh,(0,.74,.915),(.49,.205,.035),.012); prim('cylinder',mt,radius=.024,depth=.02,location=(0,.74,.94))
lathe('bowl',[(.10,0),(.12,.1),(.13,.25),(.20,.42),(.215,.46),(.15,.47)],wh).location=(0,.30,0)
for x,y in((-.155,.74),): prim('cylinder',pap,radius=.056,depth=.10,location=(x,y,.985)); prim('cylinder',mat('core',(.35,.26,.18),.9),radius=.02,depth=.102,location=(x,y,.985))
bulb=light('POINT',(.12,-.25,2.35),(0,0,1),42,(1,.86,.68),.07); back=light('AREA',(-.5,1.75,2.3),(0,.1,1.2),30,(.95,.93,1),.9)
bpy.context.view_layer.update(); pose(6.0); dg=bpy.context.evaluated_depsgraph_get(); em=body.evaluated_get(dg).to_mesh(); V=[body.matrix_world@v.co for v in em.vertices]; top=max((v for v in V if abs(v.x)<.02 and v.z>1.12),key=lambda v:.66*v.y+.75*v.z); print('CROWN',tuple(round(q,3) for q in top))
# camera: one straight pull-back from the bald spot, in even steps of size
CR=Vector(top); d0=0; 
def camera(t):
    k=sm(5.72,6.72,t); k=k*.999; dist=math.exp(math.log(.055)*(1-k)+math.log(1.34)*k); q=sm(6.0,6.72,t); az=math.radians(-27)*sm(6.62,7.35,t); el=math.radians(48.6*(1-q)+21*q-2*sm(6.7,7.3,t)); tg=CR.lerp(Vector((0,.13,1.17)),q); tg.x+=.05*sm(6.65,7.2,t); tg.z+=.045*sm(6.65,7.2,t); dist*=1-.40*sm(6.75,7.6,t); d=Vector((math.sin(-az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); p=tg+d*dist; cam.location=p; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
# title, far away in its own dark place, reached while the picture is fully black
TX=50; f=D.fonts.load('C:/Windows/Fonts/georgiab.ttf'); gold=mat('gold',(.86,.55,.19),.24,1); titles=[]
def txt(c,x,z,size,al):
    q=D.curves.new(c,'FONT'); q.body=c; q.font=f; q.size=size; q.align_x=al; q.align_y='CENTER'; q.extrude=.03; q.bevel_depth=.006; o=D.objects.new(c,q); s.collection.objects.link(o); o.location=(TX+x-.16,0,z); o.rotation_euler=(math.pi/2,0,0); q.materials.append(gold); titles.append(o); return o
RR=.235; txt('Y',-RR-.10,.42,.72,'RIGHT'); txt('UR',RR+.10,.42,.72,'LEFT'); txt('NAME',.16,-.42,.72,'CENTER')
ring=lathe('ring',[(q*RR,z*RR) for q,z in[(.80,-.17),(.79,0),(.80,.17),(.90,.2),(.97,.2),(1,.16),(1.012,0),(1,-.16),(.97,-.2),(.90,-.2)]],gold,128,True); titles.append(ring)
tl=[light('AREA',(TX-2,-3,2.5),(TX,0,0),0,(1,.85,.62),2),light('AREA',(TX+2.5,-1.5,-.5),(TX,0,0),0,(1,.6,.3),1.5)]
OFF=float(arg('off','7.93')); TS=OFF+.12
def tick(t,f):
    if t<TS:
        pose(t); camera(t); m=1-sm(5.97,6.15,t)
        for x in mixes: x.inputs[0].default_value=m
        on=1 if t<OFF else 0; bulb.data.energy=42*on; back.data.energy=30*on; bg.inputs[0].default_value=(.10*on,.105*on,.11*on,1)
        for x in mixes: x.inputs[0].default_value=m*on
        [show(o,False) for o in titles]
    else:
        [show(o,True) for o in titles]; k=sm(TS,TS+.55,t); tl[0].data.energy=260*k; tl[1].data.energy=90*k; bulb.data.energy=back.data.energy=0; bg.inputs[0].default_value=(.02*k,.016*k,.012*k,1)
        cam.location=(TX,-5.4+.35*sm(TS-.3,TS+1.8,t),0); cam.rotation_euler=(math.pi/2,0,0); u=(t-TS); ring.location=(TX-.16,0,.42); ring.rotation_euler=(math.pi/2,0,4*math.pi*(1-(1-min(1,u/1.0))**2))
run(s,which(),arg('out'),tick)
