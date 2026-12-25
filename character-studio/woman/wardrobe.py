# Every garment in the closet, cut from the character's own body, on the same bones. blender -b w1c.blend -P wardrobe.py -- <folder>
import sys,os; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); sys.path.insert(0,os.path.join(H_,'..','build'))
from common import *
import json,garments as G
from garments import ss,un,WAIST,neck_phi
out=sys.argv[-1]; S1=bpy.data.objects.get('Body'); rig=bpy.data.objects['Rig']; J={k:np.array(v) for k,v in json.load(open(out+'/joints.json'))['J'].items()}; F=vco(S1.data); MF=[tuple(p.vertices) for p in S1.data.polygons]; order=[b.name for b in rig.data.bones if not b.name.startswith(('hair','pony'))]; gn={g.index:g.name for g in S1.vertex_groups}; W=np.zeros((len(F),len(order)))
for v in S1.data.vertices:
    for g in v.groups:
        if gn[g.group] in order: W[v.index,order.index(gn[g.group])]=g.weight
W/=np.maximum(W.sum(1),1e-9)[:,None]; uv=np.empty(len(S1.data.loops)*2); S1.data.uv_layers[0].data.foreach_get('uv',uv); lv=np.empty(len(S1.data.loops),int); S1.data.loops.foreach_get('vertex_index',lv); c=G.Cutter(F,MF,W,order,J,uv.reshape(-1,2),lv)
UNDER=[]   # every waistband a loose top has to hang over
def under(o): m=o.data; f=[tuple(p.vertices) for p in m.polygons]; v=vco(m); UNDER.append(G.BVHTree.FromPolygons(v.tolist(),f))
if os.environ.get('WHO')=='man': under(bpy.data.objects['Trousers'])
def over(P,sel,gap=.0055):
    P=P.copy(); C=np.array([0,-.01,0])
    for i in sel:   # straight out from the middle of the body
        p=P[i]; d=(p-C)*[1,1,0]; l=np.linalg.norm(d); d=d/l; far=0
        for b in UNDER:
            h=b.ray_cast(Vector(C*[1,1,0]+[0,0,p[2]]+d*.45),Vector(-d),.40)
            if h[0] is not None: far=max(far,.45-h[3])
        if far and l<far+gap: P[i]=p+d*(far+gap-l)
    return P
def crew(P,zf=1.432,zb=1.470): x,y,z=P.T; f=ss(-y,-.030,.030); wf=np.interp(z,[1.30,zf,zf+.006,zf+.020,zf+.036,1.62],[-.10,0,.030,.056,.074,.082]); wb=np.interp(z,[1.40,zb,zb+.005,zb+.012,zb+.022,1.62],[-.09,0,.036,.062,.076,.082]); return np.minimum(np.abs(x)-(wf*f+wb*(1-f)),1.505-z)
def turtle(P): x,y,z=P.T; return (1.520+.20*(y+.02))-z
def top(name,neck,sleeve='long',tor=.0062,arm=.0050,tuck=True,hem=1.045,puff=0.,kz=.62,smooth=14):
    x,y,z=F.T; a=c.arm['L']+c.arm['R']; ph=np.where(a>.5,neck(F),np.minimum(neck(F),z-hem)); T_={}
    for q in 'LR':
        A,B=(J['shoulder'+q],J['elbow'+q]) if sleeve=='short' else (J['elbow'+q],J['wrist'+q]); ax=un(B-A); end=(A+(B-A)*.56) if sleeve=='short' else B; t=(end-F)@ax-(0 if sleeve=='short' else .004); ph=np.where(c.arm[q]>.5,np.minimum(ph,t),ph); T_[q]=t
    tk=(1-ss(z,WAIST-.004,WAIST+.022))*(a<.5) if tuck else np.zeros(len(F)); e=np.where(a>.5,arm,tor)*(1-tk)+.0012*tk
    if not tuck: e=np.where(a<.5,tor+.006*(1-ss(z,1.00,1.14)),e)
    if sleeve=='short': e=np.where(a>.5,arm+.008*np.clip(1-np.minimum(T_['L'],T_['R'])/.12,0,1)*(np.minimum(np.abs(T_['L']),np.abs(T_['R']))<.3),e)
    if puff:
        for q in 'LR': t=(F-J['shoulder'+q])@un(J['wrist'+q]-J['shoulder'+q])/np.linalg.norm(J['wrist'+q]-J['shoulder'+q]); e=np.where(c.arm[q]>.5,arm+puff*np.sin(np.pi*np.clip(t,0,1)**2.0)**1.3,e)
    e=e*np.where(z>1.46,.75,1); ids,keep,q_,P=c.sheet(ph,e,smooth); to=a[ids]<.6; zl=WAIST-.004 if tuck else hem-.01
    P=c.span(P,False,.158,zl,1.40,.96,kz,to,.030); P=c.span(P,True,.150,zl+.006,1.44,.95,.55,to,.03); P=G.center(c,P,(P[:,2]>zl)&to&(P[:,2]<1.47),90)
    for _ in range(8): P=c.lap(P,.4)
    if tuck:
        P=c.out(P,e[ids]*.72); lw=(ss(P[:,2],WAIST-.03,WAIST-.005)*(1-ss(P[:,2],1.17,1.235))*to)[:,None]; P1=P.copy()
        for _ in range(160): P=c.lap(P,.6,lw)
        n2=un(c.N[ids]*[1,1,0]); P=P+n2*(np.maximum(0,((P1-P)*n2).sum(1)*.35)[:,None]*lw); k=np.nonzero(lw[:,0]>.02)[0]; P=c.out(P,np.where(lw[:,0]>.02,e[ids]*.55,0),2,k)
        for _ in range(12): P=c.lap(P,.5,lw)
    else:   # hangs loose over the waistband
        lw=((1-ss(P[:,2],1.19,1.27))*to)[:,None]
        bw=(1-ss(F[ids][:,2],WAIST+.01,WAIST+.11))*to*(1.0 if name=='Top_Tee' or WAIST>1.05 else 1.25)
        for _ in range(320): P=c.lap(P,.6,lw)
        P=c.out(P,np.maximum(e[ids]*.7,bw*.0125),2)
        for _ in range(40): P=c.lap(P,.5,lw)
        P=c.out(P,np.maximum(e[ids]*.5,bw*.0110),2); P=c.lap(P,.4,lw)
        k=np.nonzero(to&(P[:,2]<WAIST+.035))[0]
        for _ in range(4):
            P=over(P,k)
            for _ in range(5): P=c.lap(P,.5,lw)
        P=over(P,k,.0045)
    if tuck: P=G.tuckin(c,P,ids,to)
    return c.cut(name,ph,ids,keep,q_,P,*((.0010,.006) if tuck else (.0024,.010)))
def bottom(name,hemz,ease,smooth,taper):   # follows the leg, straightened a little; waistband like the first pair
    x,y,z=F.T; a=c.arm['L']+c.arm['R']; ph=np.where(a>.4,-1.,np.minimum(WAIST-z,z-hemz)); e=ease+taper*(1-ss(z,hemz,hemz+.42)); ids,keep,q,P=c.sheet(ph,e,smooth); P=c.span(P,True,.165,.80,1.05,.95,.35,None,.04); P=c.span(P,False,.165,.80,1.05,.95,.30,None,.04)
    for _ in range(10): P=c.lap(P,.45)
    P=G.center(c,P,P[:,2]>.97,80); P=c.out(P,e[ids]*.8); P=c.lap(P,.35); P+=c.N[ids]*(.0019*ss(F[ids][:,2],WAIST-.0385,WAIST-.0365))[:,None]; P=G.center(c,P,P[:,2]>.97,30); return c.cut(name,ph,ids,keep,q,P,.0024,.012)
def shoe(name,h,toe,point,sole):
    src=open(os.path.join(H_,'garments.py'),encoding='utf-8').read(); i=src.index('def boots(c):'); j=src.index('def make(c)'); s=src[i:j]; k_=s.find('def clipmesh('); s=s[:k_] if k_>0 else s   # only the boots recipe, not the default height
    for a_,b_ in (("*.52*k**1.5",f"*{point}*k**1.5"),(".024*k**2",f"{toe}*k**2"),("mesh('Shoes'",f"mesh('{name}'"),("(1-ss(V[:,2],.009,.0105))",f"(1-ss(V[:,2],{sole},{sole}+.0015))"),(".0022*sole",f"{.0022 if sole<.012 else .0050}*sole"),("p.center.z<.0098",f"p.center.z<{sole}+{.0008 if sole<.02 else .0035}")): assert s.count(a_)>=1,a_; s=s.replace(a_,b_)
    ns=dict(G.__dict__); ns.update(garments=G,RIM=h if callable(h) else (lambda V:h-V[:,2])); exec(s,ns); o=ns['boots'](c); m=o.data
    if sole>=.02:   # one straight line between the sole and the shoe
        k=[set(),set()]; [k[min(q.material_index,1)].update(q.vertices) for q in m.polygons]; print('INFO x sole line',name,len(k[0]&k[1]))
        for i in k[0]&k[1]: m.vertices[i].co.z=sole+.0035
        m.update()
    return o
def skinpart(name,sel):   # bare arms and ankles for short sleeves and cropped legs
    k=sel[c.Q].all(1); Q=c.Q[k]; ids=np.unique(Q); re=-np.ones(len(F),int); re[ids]=np.arange(len(ids)); U=c.uv.reshape(-1,4,2)[k]; t=np.floor(U.mean(1)).astype(int); UV=[[(*tl,*(u-tl)) for u in q] for q,tl in zip(U,t)]; return c.mesh(name,F[ids],W[ids],[list(q) for q in re[Q]],UV)
what=os.environ.get('ONLY','').split(',') if os.environ.get('ONLY') else None; made=[]
R=dict(
 Top_Knit=lambda:G.top(c), Top_Tee=lambda:top('Top_Tee',crew,'short',.0075,.0075), Top_Turtleneck=lambda:top('Top_Turtleneck',turtle,'long',.0050,.0042), Top_Blouse=lambda:top('Top_Blouse',neck_phi,'long',.0110,.0060,puff=.0150,kz=.80), Top_Jumper=lambda:top('Top_Jumper',crew,'long',.0150,.0095,tuck=False,hem=.945,kz=.85,smooth=30),
 Bottom_Wide=lambda:G.trousers(c), Bottom_Jeans=lambda:bottom('Bottom_Jeans',.112,.0048,16,.0030), Bottom_Crop=lambda:bottom('Bottom_Crop',.150,.0068,26,.0090),
 Shoes_Boots=lambda:G.boots(c), Shoes_Sneakers=lambda:shoe('Shoes_Sneakers',.092,.010,.12,.021), Shoes_Flats=lambda:shoe('Shoes_Flats',lambda V:np.interp(V[:,1],[-.175,-.122,-.104,-.085,-.045,.03,.10],[.20,.20,.052,.036,.032,.036,.058])-V[:,2],.014,.34,.0065),
 Skin_Arms=lambda:skinpart('Skin_Arms',(np.abs(F[:,0])>.15)&((c.arm['L']+c.arm['R'])>.45)&(F[:,2]>.885)), Skin_Ankles=lambda:skinpart('Skin_Ankles',(F[:,2]<.26)&~((F[:,1]<-.108)&(F[:,2]<.09))))
if os.environ.get('WHO')=='man':   # his own shirt, trousers and leather shoes stay in his model; these come on top
    R=dict(Top_Tee=lambda:top('Top_Tee',crew,'short',.0085,.0085,tuck=False,hem=.925,kz=.80,smooth=20), Top_Turtleneck=lambda:top('Top_Turtleneck',turtle,'long',.0075,.0055,tuck=False,hem=.945,kz=.80,smooth=20), Top_Jumper=lambda:top('Top_Jumper',crew,'long',.0150,.0095,tuck=False,hem=.930,kz=.85,smooth=30),
     Bottom_Jeans=lambda:bottom('Bottom_Jeans',.114,.0068,30,.0085), Bottom_Suit=lambda:G.trousers(c),
     Shoes_Boots=lambda:shoe('Shoes_Boots',.140,.010,.16,.016), Shoes_Sneakers=lambda:shoe('Shoes_Sneakers',.092,.010,.12,.021), Skin_Arms=R['Skin_Arms'], Skin_Ankles=R['Skin_Ankles'])
for n,f in sorted(R.items(),key=lambda q:not q[0].startswith('Bottom')):
    if what and n not in what: continue
    o=f(); n.startswith('Bottom') and under(o); base={'Shirt':'Top_Knit','Trousers':'Bottom_Suit' if os.environ.get('WHO')=='man' else 'Bottom_Wide','Shoes':'Shoes_Boots'}.get(o.name.split('.')[0]); o.name=base or n; made.append(o); [os.replace(out+f'/{k}_{a}.npz',out+f'/{k}_{o.name}.npz') if False else None for k,a in ()]
import shutil
for a,b in (('Shirt','Top_Knit'),('Trousers','Bottom_Suit' if os.environ.get('WHO')=='man' else 'Bottom_Wide')):
    for k in ('rim','cloth'):
        if os.path.exists(f'{out}/{k}_{a}.npz'): shutil.copy(f'{out}/{k}_{a}.npz',f'{out}/{k}_{b}.npz')
S1.hide_render=True; bpy.ops.wm.save_as_mainfile(filepath=out+'/wardrobe.blend',compress=True)
b=bpy.data.objects['Body_keep']; cam=studio((420,640),10)
for i,o in enumerate(made if os.environ.get('SHOTS') else []):
    for q in bpy.data.objects:
        if q.type=='MESH': q.hide_render=q.name not in (o.name,'Body_keep','Eye_L','Eye_R')
    z=(.9,.9)
    if o.name.startswith('Shoes'): shoot(cam,(.9,-1.2,.45),(0,-.03,.06),f'{out}/wd_{i:02d}.png',90)
    elif o.name.startswith('Top'): shoot(cam,(.9,-2.4,1.35),(0,0,1.22),f'{out}/wd_{i:02d}.png',90)
    else: shoot(cam,(1.2,-4.2,.9),(0,0,.62),f'{out}/wd_{i:02d}.png',95)
