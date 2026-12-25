# Shoulder-length cut: python cut_hair.py [k]   rest_long.glb + pony_rest_long.npz -> rest.glb + pony_rest.npz. Hair, bones and rest pose move together.
import sys,json,struct,numpy as np
k=float(sys.argv[1]) if len(sys.argv)>1 else .40; Z0,D0=1.612,.060
def cut(p):   # Blender axes
    p=np.array(p,float); d=Z0-p[...,2]; e=np.where(d<D0,d,D0+(d-D0)*k); t=np.clip((d-.09)/.19,0,1); t=t*t*(3-2*t); y=p[...,1]; p[...,1]=np.where(y<-.066,y+(-.066-y)*.75*t,y); p[...,0]*=1-.05*t; p[...,2]=Z0-e; return p
b=open('rest_long.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); B=bytearray(b[28+n:]); N=g['nodes']; par={c:i for i,q in enumerate(N) for c in q.get('children',[])}
def view(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; d=np.dtype({5121:np.uint8,5123:np.uint16,5126:np.float32}[a['componentType']]); c=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.ndarray((a['count'],c),d,B,o,(v.get('byteStride',0) or d.itemsize*c,d.itemsize))
def loc(q):
    if 'matrix' in q: return np.array(q['matrix']).reshape(4,4).T
    x,y,z,w=q.get('rotation',[0,0,0,1]); M=np.eye(4); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(q.get('scale',[1,1,1])); M[:3,3]=q.get('translation',[0,0,0]); return M
def world(i): return (world(par[i]) if i in par else np.eye(4))@loc(N[i])
f=lambda P:(lambda q:np.stack([q[...,0],q[...,2],-q[...,1]],-1))(cut(np.stack([P[...,0],-P[...,2],P[...,1]],-1)))   # the file is y-up
z=np.load('pony_rest_long.npz'); names=[str(q) for q in z['names']]; key=[q.replace('.','') for q in names]; J=[i for i,q in enumerate(N) if q.get('name','').replace('.','') in key]; W0={i:world(i) for i in J}; W1={}
for i in J: W1[i]=W0[i].copy(); W1[i][:3,3]=f(W0[i][:3,3])
for i in J: p=par[i]; L=np.linalg.inv(W1.get(p,world(p)) if p in W1 else world(p))@W1[i]; assert 'matrix' not in N[i]; N[i]['translation']=[float(q) for q in L[:3,3]]
done=set(); sk=set()
for q in N:
    if 'mesh' in q and 'skin' in q:
        jn=g['skins'][q['skin']]['joints']
        if q['skin'] not in sk:
            sk.add(q['skin']); ib=view(g['skins'][q['skin']]['inverseBindMatrices'])
            for a,i in enumerate(jn):
                if i in W1: ib[a]=np.linalg.inv(W1[i]).T.ravel()
        if q['name']=='Hair':
            for p in g['meshes'][q['mesh']]['primitives']:
                if p['attributes']['POSITION'] in done: continue
                done.add(p['attributes']['POSITION']); V=view(p['attributes']['POSITION']); d=Z0-V[:,1]; V[:]=f(V.astype(float)); a=g['accessors'][p['attributes']['POSITION']]; a['min']=V.min(0).tolist(); a['max']=V.max(0).tolist(); X=view(p['attributes']['NORMAL']); m=X.astype(float); m[:,1]/=np.where(d>D0,k**.5,1); X[:]=m/np.maximum(np.linalg.norm(m,axis=1),1e-9)[:,None]; print('hair',len(V),'lowest',V[:,1].min().round(3),'front',(-V[:,2].max()).round(3))
s=json.dumps(g,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); open('rest.glb','wb').write(struct.pack('<III',0x46546C67,2,20+len(s)+8+len(B))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(B),0x004E4942)+bytes(B))
P=cut(z['P']); np.savez('pony_rest.npz',P=P,C=z['C'],names=z['names']); print('bones lengths cm',(np.linalg.norm(np.diff(P,axis=1),axis=2)*100).round(1)[0],'tips z',P[:,4,2].round(3))
