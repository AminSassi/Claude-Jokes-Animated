"""Tucked tops stay under the waistband: python tuck.py in.glb out.glb Bottom_A,Bottom_B Top_X,Top_Y
Near the waistband a top bends exactly like the trousers, lies a few mm inside them, and what nobody sees further down is removed."""
import sys,json,numpy as np,contact_audit as A
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
src,dst,bs,ts=sys.argv[1:5]; C=A.Glb(src); J=C.j; b=bytearray(open(src,'rb').read()); jl=int.from_bytes(b[12:16],'little'); B0=28+jl
def get(name):
    n=next(q for q in C.N if q.get('name')==name and 'mesh' in q); jn=[C.N[k]['name'] for k in J['skins'][n['skin']]['joints']]; r=[]
    for p in J['meshes'][n['mesh']]['primitives']: a=p['attributes']; r.append(dict(a=a,i=p['indices'],V=C.acc(a['POSITION']).astype(float),N=C.acc(a['NORMAL']).astype(float),J=C.acc(a['JOINTS_0']).astype(int),W=C.acc(a['WEIGHTS_0']).astype(float),F=C.acc(p['indices']).reshape(-1,3).astype(int)))
    return r,jn
def put(i,X):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; d=np.dtype(A.CT[a['componentType']]); c=A.NC[a['type']]; o=B0+v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or d.itemsize*c
    X=np.round(X*np.iinfo(d).max) if a.get('normalized') else X; np.ndarray((len(X),c),d,b,o,(st,d.itemsize))[:]=X.astype(d)
    if 'min' in a: a['min']=X.min(0).tolist(); a['max']=X.max(0).tolist()
def dense(p,m): w=np.zeros((len(p['V']),m)); [np.add.at(w,(np.arange(len(w)),p['J'][:,k]),p['W'][:,k]) for k in range(4)]; return w
Bt=[]
for n in bs.split(','):
    r,jn=get(n); V=np.concatenate([p['V'] for p in r]); N=np.concatenate([p['N'] for p in r]); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; W=np.concatenate([dense(p,len(jn)) for p in r]); hi=V[:,1]>.90; c=V[V[:,1]>.98][:,[0,2]].mean(0); o=hi&((N[:,[0,2]]*(V[:,[0,2]]-c)).sum(1)>0)
    ang=lambda q,c=c:np.degrees(np.arctan2(q[:,2]-c[1],q[:,0]-c[0]))%360; a=(ang(V[hi])//10).astype(int); h=np.array([V[hi][a==k,1].max() for k in range(36)]); h=np.minimum(h,gaussian_filter1d(h,1.5,mode='wrap')+.002); h=gaussian_filter1d(h,1.2,mode='wrap'); Bt.append((V[o],N[o],W[o],jn,ang,h,cKDTree(V[o])))
for n in ts.split(','):
    r,jn=get(n)
    for p in r:
        V=p['V'].copy(); key=np.unique(np.round(V,5),axis=0,return_inverse=True)[1].ravel(); nk=key.max()+1; cnt=np.bincount(key,minlength=nk)[:,None]; F=key[p['F']]; hh=[]
        arm=np.isin(np.array([A.part(q) for q in jn])[p['J'][np.arange(len(V)),p['W'].argmax(1)]],[x for x in {A.part(q) for q in jn} if x and ('arm' in x or 'hand' in x)])
        for Vb,Nb,Wb,jb,ang,h,T in Bt: x=ang(V)/10-.5; f0=np.floor(x).astype(int); f=x-f0; hh.append(h[f0%36]*(1-f)+h[(f0+1)%36]*f)
        H=np.min(hh,0); Hx=np.max(hh,0); own=~arm
        U=np.zeros((nk,3)); np.add.at(U,key,V); U/=cnt; band=np.zeros(nk); np.maximum.at(band,key,np.where(own,np.clip((V[:,1]-(H-.06))/.02,0,1)*np.clip((H+.17-V[:,1])/.06,0,1),0)); E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); dg=np.bincount(E.ravel(),minlength=nk)[:,None]
        for _ in range(25): S=np.zeros_like(U); np.add.at(S,E[:,0],U[E[:,1]]); np.add.at(S,E[:,1],U[E[:,0]]); U+=.5*band[:,None]*(S/np.maximum(dg,1)-U)   # no ridge above the waistband
        V=U[key]; t=np.where(own,np.clip((Hx+.050-V[:,1])/.050,0,1),0); t=t*t*(3-2*t)
        for rd in range(7):
            if rd>3: t=np.where(own,np.clip((Hx+.006-V[:,1])/.010,0,1),0)   # last: firmly inside
            for Vb,Nb,Wb,jb,ang,h,T in Bt:
                d,i=T.query(V,k=6); u=1/(d+.002); u/=u.sum(1)[:,None]; nn=(Nb[i]*u[:,:,None]).sum(1); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; s=((V-(Vb[i]*u[:,:,None]).sum(1))*nn).sum(1); e=np.clip(s+(.0065 if rd<4 else .0080),0,.03)*t; V=V-nn*e[:,None]
            X=np.zeros((nk,3)); np.add.at(X,key,V); X/=cnt; X0=X.copy()
            for _ in range(8 if rd<4 else 0): S=np.zeros_like(X); np.add.at(S,E[:,0],X[E[:,1]]); np.add.at(S,E[:,1],X[E[:,0]]); X+=.5*band[:,None]*(S/np.maximum(dg,1)-X)
            V=X[key]
        ow=dense(p,len(jn)); Vb,Nb,Wb,jb=Bt[0][:4]; q_,i=Bt[0][6].query(V,k=4); u=1/(q_+.004); u/=u.sum(1)[:,None]; nw=np.zeros_like(ow); np.add.at(nw,(slice(None),[jn.index(q) for q in jb]),(Wb[i]*u[:,:,None]).sum(1)); g=np.where(own,np.clip((Hx+.075-V[:,1])/.075,0,1),0); g=(g*g*(3-2*g))[:,None]; ow=ow*(1-g)+nw*g
        Y=np.zeros((nk,ow.shape[1])); np.add.at(Y,key,ow); Y/=cnt; b2=np.zeros(nk); np.maximum.at(b2,key,np.where(own,np.clip((V[:,1]-Hx-.004)/.02,0,1)*np.clip((Hx+.22-V[:,1])/.05,0,1),0))
        for _ in range(40): S=np.zeros_like(Y); np.add.at(S,E[:,0],Y[E[:,1]]); np.add.at(S,E[:,1],Y[E[:,0]]); Y+=.5*b2[:,None]*(S/np.maximum(dg,1)-Y)   # and it bends smoothly
        Y=np.clip(Y-np.sort(Y,axis=1)[:,-5][:,None],0,None); Y/=Y.sum(1)[:,None]; ow=Y[key]; ix=np.argsort(-ow,axis=1)[:,:4]; ww=np.take_along_axis(ow,ix,1); ww/=ww.sum(1)[:,None]; put(p['a']['JOINTS_0'],ix); put(p['a']['WEIGHTS_0'],ww); put(p['a']['POSITION'],V)
        def vn(V): a=np.zeros((nk,3)); fn=np.cross(V[p['F'][:,1]]-V[p['F'][:,0]],V[p['F'][:,2]]-V[p['F'][:,0]]); [np.add.at(a,F[:,q],fn) for q in range(3)]; return a/np.maximum(np.linalg.norm(a,axis=1),1e-12)[:,None]
        full=np.clip(band[key]*3,0,1)[:,None]; N=(p['N']+(vn(V)-vn(p['V']))[key])*(1-full)+vn(V)[key]*full; put(p['a']['NORMAL'],N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None])
        Q=p['F'].copy(); hide=((V[:,1]<H-.016)&own)[Q].all(1); Q[hide]=Q[hide][:,:1]; put(p['i'],Q.reshape(-1,1)); print(n,'moved up to mm',round(np.linalg.norm(V-p['V'],axis=1).max()*1000,1),'hidden',int(hide.sum()),'of',len(Q))
s=json.dumps(J,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); bn=bytes(b[B0:]); import struct
open(dst,'wb').write(struct.pack('<III',0x46546C67,2,20+len(s)+8+len(bn))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(bn),0x004E4942)+bn)
