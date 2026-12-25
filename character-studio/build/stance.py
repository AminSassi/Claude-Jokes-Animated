# Natural standing: weight on his right leg, left knee soft, shoulders open, arms hanging free. Slow breathing and sway, loops perfectly.
from retarget import *
def handR(H,fdir,pdir):
    f1=unit(fdir); p=np.asarray(pdir,float); p1=unit(p-f1*(p@f1)); return np.array([f1,p1,np.cross(f1,p1)]).T@np.array([H.f,H.p,np.cross(H.f,H.p)])
def euler(x=0,y=0,z=0): return rotv([0,0,1],z)@rotv([0,1,0],y)@rotv([1,0,0],x)   # x>0 nods/bends forward? see sign below
STOOP=dict(spine=.35,chest=.75,upperchest=1.,neck=1.25,head=.12)
def stoop(R,deg,local=False):   # an old back: bent at the ribs, head pushed forward but still looking ahead
    if not deg: return
    H=R['hips'] if local else np.eye(3); k=deg*(float(np.clip(H[2,2],0,1)) if local else 1)
    for b,w in STOOP.items(): R[b]=H@euler(k*w,0,0)@H.T@R[b]
    if local:
        for s in 'LR': R['clavicle.'+s]=H@euler(k,0,0)@H.T@R['clavicle.'+s]
class Stand:
    """ph in 0..1 over the loop. Blender axes: -y is his front, +x his left."""
    def __init__(s,rt,Hd,REL,P=None): s.rt=rt; s.H=Hd; s.REL=REL; s.J=rt.J; s.P=dict(hips=(3.2,-5),sp=.8,ch=-1.4,up=-2.2,neck=-1.0,head=(-.8,4),R=(-.116,.022,-9),L=(.122,-.040,19),kneeL=19,off=-.030,hang=.205,hangz=1.); s.P.update(P or {})
    def torso(s,ph):
        b=math.sin(2*math.pi*ph*2); w=math.sin(2*math.pi*ph)     # breath (2 per loop), sway (1 per loop)
        p=s.P; R={}; R['hips']=euler(0,p['hips'][0]+.35*w,p['hips'][1]); R['spine']=euler(-1.0,p['sp'],-3); R['chest']=euler(-2.0-.3*b,p['ch'],-1); R['upperchest']=euler(-3.2-.7*b,p['up']-.3*w,1); R['neck']=euler(1.5,p['neck'],2); R['head']=euler(1.0+.4*b,p['head'][0],p['head'][1]+1.6*w); stoop(R,p.get('stoop',0)); return R,b,w
    def frame(s,ph,arms=True,extra=None,width=1.):
        rt,J=s.rt,s.J; R,b,w=s.torso(ph)
        if extra: extra(R)
        M={}; hc=(J['hipL']+J['hipR'])/2; p_=s.P; FT={'R':np.array([p_['R'][0]*width,p_['R'][1],J['ankleR'][2]]),'L':np.array([p_['L'][0]*width,p_['L'][1],J['ankleL'][2]])}
        off=np.array([p_['off']+.004*w,.004,0.]); hr=ap(mat(R['hips'],hc,hc+off),J['hipR'][None])[0]; ln=(np.linalg.norm(J['kneeR']-J['hipR'])+np.linalg.norm(J['ankleR']-J['kneeR']))*p_.get('leg',.9965); dz=FT['R'][2]+math.sqrt(ln**2-((hr-FT['R'])[:2]**2).sum())-hr[2]; off[2]=dz   # standing leg straight, not locked
        M['hips']=mat(R['hips'],hc,hc+off)
        for q in 'LR': R['clavicle.'+q]=R['upperchest']@euler(0,(2.6-.5*b)*(1 if q=='L' else -1),(4 if q=='L' else -4))
        for k in ('spine','chest','upperchest','neck','head','clavicle.L','clavicle.R','thigh.L','thigh.R','shin.L','shin.R'):
            h=J[{'upperchest':'upper'}.get(k) or {'clavicle':'clav','thigh':'hip','shin':'knee'}.get(k[:-2],k[:-2] if '.' in k else k)+(k[-1] if '.' in k else '')]; R.setdefault(k,np.eye(3)); M[k]=mat(R[k],h,ap(M[rt.par[k]],h[None])[0])
        for q,yaw,ky in (('R',p_['R'][2],p_['R'][2]),('L',p_['L'][2],p_['kneeL'])):
            F=euler(0,0,yaw); rt.leg(M,q,FT[q],F,F,euler(0,0,ky)@np.array([0,-1,0.]))
        if arms:
            for q,g in (('L',1),('R',-1)): s.hang(M,q,g,b)
        return M
    def hang(s,M,q,g,b=0,out=0):
        rt,J=s.rt,s.J; S=ap(M['clavicle.'+q],J['shoulder'+q][None])[0]; ln=np.linalg.norm(J['elbow'+q]-J['shoulder'+q])+np.linalg.norm(J['wrist'+q]-J['elbow'+q])
        d=unit([g*(s.P.get('hang'+q,s.P['hang'])+out),(-.085 if q=='L' else -.045),-1]); Rh=handR(s.H[q],[g*-.02,-.20,-1],[-g,.42 if q=='L' else .30,0]); rt.arm(M,q,Rh,S+d*ln*(.972 if q=='L' else .980)+np.array([0,0,.002*b]),[g*.62,1,0]); rt.fingers(M,q,s.REL[q])
