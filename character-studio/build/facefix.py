"""The whole face moves with the head; the blend to the neck starts below the jaw. python facefix.py in.glb out.glb"""
import sys,json,struct,numpy as np,contact_audit as A
G=A.Glb(sys.argv[1]); J=G.j; b=bytearray(open(sys.argv[1],'rb').read()); jl=int.from_bytes(b[12:16],'little'); B0=28+jl
def put(i,X):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; d=np.dtype(A.CT[a['componentType']]); c=A.NC[a['type']]; X=np.round(X*np.iinfo(d).max) if a.get('normalized') else X; np.ndarray((len(X),c),d,b,B0+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',0) or d.itemsize*c,d.itemsize))[:]=X.astype(d)
n=next(q for q in G.N if q.get('name')=='Body' and 'mesh' in q); jn=[G.N[k]['name'] for k in J['skins'][n['skin']]['joints']]; h=jn.index('head')
for p in J['meshes'][n['mesh']]['primitives']:
    if 'Hand' in J['materials'][p['material']]['name']: continue
    a=p['attributes']; V=G.acc(a['POSITION']).astype(float); ji=G.acc(a['JOINTS_0']).astype(int); w=G.acc(a['WEIGHTS_0']).astype(float); D=np.zeros((len(V),len(jn))); [np.add.at(D,(np.arange(len(V)),ji[:,k]),w[:,k]) for k in range(4)]; D/=D.sum(1)[:,None]
    t=V[:,1]-(1.522+(.14-V[:,2])*.25); s=np.clip((t+.045)/.045,0,1); s=s*s*(3-2*s); o=D[:,h].copy(); s=np.where((V[:,1]>1.44)&(np.abs(V[:,0])<.13),np.maximum(s,o),o); D*=((1-s)/np.maximum(1-o,1e-9))[:,None]; D[:,h]=s
    ix=np.argsort(-D,axis=1,kind='stable')[:,:4]; ww=np.take_along_axis(D,ix,1); ww/=ww.sum(1)[:,None]; put(a['JOINTS_0'],ix); put(a['WEIGHTS_0'],ww); print(J['materials'][p['material']]['name'],'now fully on the head:',int((s>.999).sum()),'before',int((o>.999).sum()),'of',len(V))
s=json.dumps(J,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); bn=bytes(b[B0:]); open(sys.argv[2],'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(bn))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(bn),0x004E4942)+bn)
