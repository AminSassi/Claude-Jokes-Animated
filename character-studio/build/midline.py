"""No arm pull on the middle of the chest and back: python midline.py in.glb out.glb Mesh1,Mesh2..."""
import sys,json,struct,numpy as np,contact_audit as A
G=A.Glb(sys.argv[1]); J=G.j; b=bytearray(open(sys.argv[1],'rb').read()); jl=int.from_bytes(b[12:16],'little'); B0=28+jl; ss=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def put(i,X):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; d=np.dtype(A.CT[a['componentType']]); c=A.NC[a['type']]; X=np.round(X*np.iinfo(d).max) if a.get('normalized') else X; np.ndarray((len(X),c),d,b,B0+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',0) or d.itemsize*c,d.itemsize))[:]=X.astype(d)
from scipy.spatial import cKDTree
for nm in sys.argv[3].split(','):
    n=next(q for q in G.N if q.get('name')==nm and 'mesh' in q); jn=[G.N[k]['name'] for k in J['skins'][n['skin']]['joints']]; arm=np.array([q.startswith(('clavicle','upperarm','forearm','hand','twist')) for q in jn]); torso=[jn.index(q) for q in('hips','spine','chest','upperchest','neck') if q in jn]
    LEG=nm.startswith(('Bottom','Trousers'))   # trousers: no leg pull on the middle of the waistband
    if LEG: arm=np.array([q.startswith(('thigh','shin')) for q in jn])
    for p in J['meshes'][n['mesh']]['primitives']:
        if 'Hand' in J['materials'][p['material']]['name'] or 'Face' in J['materials'][p['material']]['name']: continue
        a=p['attributes']; V=G.acc(a['POSITION']).astype(float); ji=G.acc(a['JOINTS_0']).astype(int); w=G.acc(a['WEIGHTS_0']).astype(float); D=np.zeros((len(V),len(jn))); [np.add.at(D,(np.arange(len(V)),ji[:,k]),w[:,k]) for k in range(4)]; D/=D.sum(1)[:,None]
        e=ss((1.41-V[:,1])/.07)*ss((V[:,1]-.95)/.05); f=1-e*(1-ss((np.abs(V[:,0])-.012)/.085))
        if LEG: e=ss((V[:,1]-.93)/.06); f=(1-e*(1-ss((np.abs(V[:,0])-.01)/.10)))
        d=D.copy(); d[:,arm]*=f[:,None]; lost=1-d.sum(1); t=d[:,torso]; d[:,torso]+=t/np.maximum(t.sum(1),1e-9)[:,None]*lost[:,None]
        ed=G.acc(p['indices']).reshape(-1,3).astype(int); key=np.unique(np.round(V,5),axis=0,return_inverse=True)[1].ravel(); K=key.max()+1; Y=np.zeros((K,len(jn))); np.add.at(Y,key,d); Y/=np.bincount(key,minlength=K)[:,None]; m=np.zeros(K); np.maximum.at(m,key,e*(1-ss((np.abs(V[:,0])-.13)/.05))*ss((V[:,1]-1.08)/.05) if not LEG else e); E=key[np.concatenate([ed[:,[0,1]],ed[:,[1,2]],ed[:,[2,0]]])]; dg=np.maximum(np.bincount(E.ravel(),minlength=K),1)[:,None]
        for _ in range(40): S=np.zeros_like(Y); np.add.at(S,E[:,0],Y[E[:,1]]); np.add.at(S,E[:,1],Y[E[:,0]]); Y+=.5*m[:,None]*(S/dg-Y)
        fifth=np.sort(Y,axis=1)[:,-5][:,None]; Y=np.clip(Y-fifth,0,None); Y/=Y.sum(1)[:,None]   # at most 4 bones, the fifth fades out instead of being cut
        d=np.where((e>0)[:,None],Y[key],D); ix=np.argsort(-d,axis=1,kind='stable')[:,:4]; ww=np.take_along_axis(d,ix,1); ww/=ww.sum(1)[:,None]; put(a['JOINTS_0'],ix); put(a['WEIGHTS_0'],ww); print(nm,'changed',int((e>0).sum()),'points')
s=json.dumps(J,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); bn=bytes(b[B0:]); open(sys.argv[2],'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(bn))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(bn),0x004E4942)+bn)
