# torn bits: triangle edges that got much longer than before the fitting.  python edges.py before.glb after.glb
import sys,json,struct,numpy as np
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); d=b[28+n:]
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; T={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(d,T,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    return {m['name']+f'/{i}':(acc(q['attributes']['POSITION']),acc(q['indices']).reshape(-1,3)) for m in g['meshes'] for i,q in enumerate(m['primitives'])}
A,B=load(sys.argv[1]),load(sys.argv[2])
for k in B:
    P,F=B[k]; e=lambda P,F:np.linalg.norm(P[F]-P[np.roll(F,1,1)],axis=2).max(1); b=e(P,F); print(f'{k:22s} tris {len(F):6d} longest edge mm {b.max()*1000:6.1f}  >12mm {int((b>.012).sum()):4d}',end='')
    if k in A and len(A[k][0])==len(P): a=e(A[k][0],F); w=(b>a*2.5)&(b>.006); print(f'  before {a.max()*1000:6.1f}  >12mm {int((a>.012).sum()):4d}  stretched {int(w.sum())}', ('around y %.2f..%.2f'%(P[F[w]][...,1].min(),P[F[w]][...,1].max())) if w.any() else '')
    else: print()
