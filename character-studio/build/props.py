# Simple, solid props used by the moves. All sit at the scene root; the moves carry their world transforms.
from common import *
def hexl(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (1,3,5)]
def mt(n,c,ro,metal=0,em=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*hexl(c),1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=metal; return m
import bmesh
def box(bm,c,h,rd,mi,R=None):
    b2=bmesh.new(); bmesh.ops.create_cube(b2,size=2,matrix=Matrix.Translation(c)@(R.to_4x4() if R else Matrix.Identity(4))@Matrix.Diagonal((*h,1))); bmesh.ops.bevel(b2,geom=b2.edges[:]+b2.verts[:],offset=rd,segments=3,affect='EDGES',profile=.5); t=bpy.data.meshes.new('t'); b2.to_mesh(t); b2.free(); n0=len(bm.faces); bm.from_mesh(t); bm.faces.ensure_lookup_table()
    for f in bm.faces[n0:]: f.material_index=mi; f.smooth=True
def torus(bm,Rm,rm,mi,n=96,k=16,R=None,c=(0,0,0)):
    v=[[bm.verts.new((Vector(((Rm+rm*math.cos(b))*math.cos(a),(Rm+rm*math.cos(b))*math.sin(a),rm*math.sin(b))))+Vector(c)) for b in np.linspace(0,2*np.pi,k,False)] for a in np.linspace(0,2*np.pi,n,False)]
    for i in range(n):
        for j in range(k): f=bm.faces.new((v[i][j],v[(i+1)%n][j],v[(i+1)%n][(j+1)%k],v[i][(j+1)%k])); f.material_index=mi; f.smooth=True
def fin(name,bm,mats):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); [m.materials.append(x) for x in mats]; o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); md=o.modifiers.new('wn','WEIGHTED_NORMAL'); return o
def build(seat=.413,back=.436,WR=.185,Wr=.015,BX=(.19,.15,.13),TAB=.86):
    wood=mt('Wood','#a9794f',.55); dark=mt('WoodDark','#6e4a2e',.6); 
    bm=bmesh.new(); y0,y1=.045,back+.03; cy=(y0+y1)/2-.30   # chair origin is at y=.30 in the scene
    ya,yb=y0-.30,y1-.30; pf=[(ya+.002,-.030),(ya,-.023),(ya+.004,-.0165),(ya+.018,-.0105),(ya+.045,-.0050),(ya+.085,-.0012),(ya+.120,0),(yb-.004,0),(yb,-.004),(yb,-.027),(yb-.003,-.030)]; n_=len(pf); vv=[[bm.verts.new((x,y,seat+z)) for y,z in pf] for x in (-.215,.215)]   # seat: flat, rounded down at the front
    for k in range(n_): q=bm.faces.new((vv[0][k],vv[1][k],vv[1][(k+1)%n_],vv[0][(k+1)%n_])); q.material_index=0; q.smooth=True
    for f_ in vv: q=bm.faces.new(f_); q.material_index=0
    for x in (-.19,.19):
        box(bm,(x,y0+.03-.30,(seat-.030)/2),(.016,.016,(seat-.030)/2),.005,1); box(bm,(x,back+.018-.30,.435),(.015,.0165,.435),.005,1); box(bm,(x,cy,.20),(.009,(y1-y0)/2-.04,.012),.004,1)
    for z in (.60,.70,.80): box(bm,(0,back+.014-.30,z),(.178,.0095,.030),.006,0)
    box(bm,(0,y0+.03-.30,.26),(.178,.009,.013),.004,1); fin('Prop_Chair',bm,[wood,dark])
    bm=bmesh.new(); box(bm,(0,0,TAB-.016),(.42,.26,.016),.006,0)
    for x in (-.37,.37):
        for y in (-.21,.21): box(bm,(x,y,(TAB-.032)/2),(.02,.02,(TAB-.032)/2),.005,1)
    box(bm,(0,.21,TAB-.07),(.35,.010,.035),.004,1); box(bm,(0,-.21,TAB-.07),(.35,.010,.035),.004,1); fin('Prop_Table',bm,[wood,dark])
    bm=bmesh.new(); box(bm,(0,0,0),(.0365,.0745,.0040),.0030,0); box(bm,(0,0,.0040),(.0335,.0705,.0004),.0003,1); box(bm,(-.018,.052,-.0044),(.011,.013,.0010),.0008,2); fin('Prop_Phone',bm,[mt('PhoneBody','#2a2d33',.35,.4),mt('PhoneGlass','#0b0d11',.08),mt('PhoneCam','#111318',.2)])
    bm=bmesh.new(); X,Y,Z=BX; box(bm,(0,0,0),(X,Y,Z),.003,0); box(bm,(0,0,Z+.0003),(.024,Y+.0004,.0004),.0002,1); box(bm,(0,-Y-.0003,Z-.045),(.024,.0004,.045),.0002,1); box(bm,(0,Y+.0003,Z-.045),(.024,.0004,.045),.0002,1)
    for s in (-1,1): box(bm,(0,0,Z+.0004),(.0008,Y,.0005),.0002,2)
    box(bm,(.09,-Y-.0003,-.05),(.055,.0004,.035),.0002,3); fin('Prop_Box',bm,[mt('Cardboard','#b98d5c',.85),mt('Tape','#d9c08f',.4),mt('BoxSeam','#8a6540',.9),mt('Label','#efece4',.7)])
    bm=bmesh.new(); torus(bm,WR,Wr,0); box(bm,(0,0,.012),(.052,.042,.016),.012,1)
    for a in (0,180,-90 if 0 else 270): R=Matrix.Rotation(math.radians(a),3,'Z'); box(bm,R@Vector((.115,0,.008)),(.070,.014,.005),.004,1,R)
    fin('Prop_Wheel',bm,[mt('WheelRim','#26282c',.6),mt('WheelHub','#3b3f46',.5)])
    bm=bmesh.new(); w,d,h=.42,.40,.70; cy=-d
    box(bm,(0,cy,h),(w,d,h),.004,0)
    for z in (.06,2*h-.06):
        box(bm,(0,cy,z),(w+.0,d-.0,.05),.004,1)
    fin('Prop_Crate',bm,[wood,dark])
if __name__=='__main__': pass
