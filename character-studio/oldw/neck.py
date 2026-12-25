"""Neck and collarbone skin under wide collars: one more piece for the closet, Skin_Neck. go(G) adds it to closet_man.glb before the ageing."""
import numpy as np; from scipy.spatial import cKDTree; from glbio import *; from age import ss
def go(G,body='../models/woman.glb',src='../build/neckskin.npz',tone=None):
    tone=tone or neckcolour(body); z=np.load(src); B=Glb(body); V=[]; Cn=[]
    for n,m,p in B.prims():
        if n=='Body': q=B.acc(p['attributes']['POSITION']); q=np.c_[q[:,0],-q[:,2],q[:,1]]; V.append(q); Cn.append(q[B.acc(p['indices']).ravel().astype(int).reshape(-1,3)].mean(1))
    co=z['co']; T=z['T']; t=cKDTree(np.r_[*V]); have=np.zeros(len(co),bool); u=np.unique(T); have[u]=t.query(co[u])[0]<2e-5
    c=co[T].mean(1); T=T[(cKDTree(np.r_[*Cn]).query(c)[0]>2e-5)&(np.abs(c[:,0])<.135)&(c[:,2]>1.375)]; u,f=np.unique(T,return_inverse=True); f=f.reshape(-1,3); P=co[u]; N=z['nr'][u]; print('neck skin triangles',len(f),'joined points',int(have[u].sum()))
    rim=cKDTree(co[u[have[u]]]); d=rim.query(P)[0]; P=P-N*(.0014*ss(d,.028,.055))[:,None]      # sinks a little under the cloth, away from the edge you see
    a=next(n for n in G.N if n.get('name')=='Skin_Arms'); J=[G.N[k]['name'] for k in G.j['skins'][a['skin']]['joints']]; W=np.zeros((len(u),len(J)))
    for k,n in enumerate(z['names']):
        if str(n) in J: W[:,J.index(str(n))]=z['W'][u][:,k]
    o,w=top4(weld(co[u],W,J,bodyskin(body,'Skin'),.030)); U=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]
    col=np.tile([*(tone or TONE),1.],(len(u),1)); mat=G.j['meshes'][a['mesh']]['primitives'][0]['material']; m=dict(G.j['materials'][mat]); m['name']='Skin_Neck'; G.j['materials'].append(m)
    G.j['meshes'].append(dict(name='Skin_Neck',primitives=[dict(attributes=dict(POSITION=G.add(U(P),'VEC3',mm=True),NORMAL=G.add(U(N),'VEC3'),TEXCOORD_0=G.add(np.zeros((len(u),2)),'VEC2'),COLOR_0=G.add(col,'VEC4'),JOINTS_0=G.add(o,'VEC4',5121),WEIGHTS_0=G.add(w,'VEC4')),indices=G.add(f.ravel(),'SCALAR',5125),material=len(G.j['materials'])-1)]))
    G.N.append(dict(name='Skin_Neck',mesh=len(G.j['meshes'])-1,skin=a['skin'])); par=next(n for n in G.N if G.N.index(a) in n.get('children',[])); par['children'].append(len(G.N)-1)
lin=lambda c:((c+.055)/1.055)**2.4
g=np.array([lin(v) for v in (.850,.680,.590)]); TONE=((g*.84+(g@[.3,.59,.11])*np.array([1.10,.98,.86])*.16)*.965).tolist()   # the same tone paint.py gives his skin
def neckcolour(body):
    from PIL import Image; B=Glb(body); c=[]
    for t in 'RL': p=next(p for n,m,p in B.prims() if m=='Skin_Face'+t); y=B.acc(p['attributes']['POSITION'])[:,1]; u=B.acc(p['attributes']['TEXCOORD_0'])[y<y.min()+.022]; I=np.asarray(Image.open(f'tex/Face{t}_Color.webp').convert('RGB'),np.float32)/255; h,w=I.shape[:2]; c.append(I[(u[:,1]*(h-1)).astype(int),(u[:,0]*(w-1)).astype(int)])
    return (((np.concatenate(c)+.055)/1.055)**2.4).mean(0).tolist()
def bodyskin(body,part):   # rest points, triangles' middles, and bone weights by name, of the skin that is already in the character
    B=Glb(body); P=[];C=[];W=[];N=[];names=None
    for n in B.N:
        if n.get('name')!='Body' or 'mesh' not in n: continue
        names=[B.N[k]['name'] for k in B.j['skins'][n['skin']]['joints']]
        for p in B.j['meshes'][n['mesh']]['primitives']:
            if not B.j['materials'][p['material']]['name'].startswith(part): continue
            a=p['attributes']; q=B.acc(a['POSITION']); q=np.c_[q[:,0],-q[:,2],q[:,1]]; f=B.acc(p['indices']).ravel().astype(int).reshape(-1,3); w=np.zeros((len(q),len(names))); np.add.at(w,(np.arange(len(q))[:,None],B.acc(a['JOINTS_0']).astype(int)),B.acc(a['WEIGHTS_0'])); P.append(q); C.append(q[f].mean(1)); W.append(w); m=B.acc(a['NORMAL']); N.append(np.c_[m[:,0],-m[:,2],m[:,1]])
    return np.r_[*P],np.r_[*C],np.r_[*W],names,np.r_[*N]
def weld(P,W,J,b,reach):   # at the seam: the weights of the body's own skin, own weights again `reach` further on
    d,i=cKDTree(b[0]).query(P,k=1); X=np.zeros_like(W)
    for k,n in enumerate(b[3]):
        if n in J: X[:,J.index(n)]=b[2][i,k]
    k=ss(d,.001,reach)[:,None]; return X*(1-k)+W*k
def top4(W): o=np.argsort(-W,axis=1)[:,:4]; w=np.take_along_axis(W,o,1); w/=w.sum(1)[:,None]; o[w==0]=0; return o,w
def wrists(G,J_,body='../models/woman.glb',tex=None):   # the wrist grows out of the edge of the hand's own skin, up into the sleeve
    import io; from PIL import Image; B=Glb(body); a=next(n for n in G.N if n.get('name')=='Skin_Arms'); J=[G.N[k]['name'] for k in G.j['skins'][a['skin']]['joints']]; bn=next(n for n in B.N if n.get('name')=='Body'); names=[B.N[k]['name'] for k in B.j['skins'][bn['skin']]['joints']]; PP=[];NN=[];CC=[];WW=[];FF=[];off=0; R=12
    U=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]; T=lambda q:np.c_[q[:,0],-q[:,2],q[:,1]]
    for s in 'LR':
        mi,p=next((p['material'],p) for p in B.j['meshes'][bn['mesh']]['primitives'] if B.j['materials'][p['material']]['name']=='Skin_Hand'+s); at=p['attributes']; q=T(B.acc(at['POSITION']).astype(float)); n=T(B.acc(at['NORMAL']).astype(float)); uv=B.acc(at['TEXCOORD_0']); w=np.zeros((len(q),len(names))); np.add.at(w,(np.arange(len(q))[:,None],B.acc(at['JOINTS_0']).astype(int)),B.acc(at['WEIGHTS_0'])); f=B.acc(p['indices']).ravel().astype(int).reshape(-1,3)
        if tex: raw=open(tex%s,'rb').read()
        else: t=B.j['textures'][B.j['materials'][mi]['pbrMetallicRoughness']['baseColorTexture']['index']]; k=t.get('source',next((e['source'] for e in t.get('extensions',{}).values()),None)); raw=bytes(B.bv(B.j['images'][k]['bufferView']))
        I=np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'),np.float32)/255; h,wd=I.shape[:2]
        _,rep,inv=np.unique(np.round(q*2e5).astype(int),axis=0,return_index=True,return_inverse=True); g=inv.ravel()[f]; e=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]; e=e[e[:,0]!=e[:,1]]; S={tuple(x) for x in e.tolist()}; nx={}
        for x,y in S:
            if (y,x) not in S: nx.setdefault(x,[]).append(y)
        wr=np.array(J_['wrist'+s]); d=wr-np.array(J_['elbow'+s]); d/=np.linalg.norm(d); best=[]; left={x:list(v) for x,v in nx.items()}
        while left:   # every open edge of the hand skin; the longest one is the wrist
            x=next(iter(left)); L=[x]
            while left.get(x):
                y=left[x].pop()
                if not left[x]: del left[x]
                x=y
                if x==L[0]: break
                L.append(x)
            left.pop(x,None) if not left.get(x) else None; best=max(best,L,key=len)
        r=rep[np.array(best)]; P=q[r]; t=(P-wr)@d; print(s,'wrist edge points',len(r),'along mm',(t.min()*1000).round(1),(t.max()*1000).round(1),'closed gap mm',round(float(np.linalg.norm(P[0]-P[-1])*1000),2)); m=len(r)
        ax=wr+t[:,None]*d; rad=P-ax; un=rad/np.linalg.norm(rad,axis=1)[:,None]; sm=lambda v,k:np.stack([np.roll(v,i,0) for i in range(-k,k+1)]).mean(0); far=wr-.046*d+sm(rad,6)*1.02; col=((I[(uv[r,1]*(h-1)).astype(int),(uv[r,0]*(wd-1)).astype(int)]+.055)/1.055)**2.4; own=np.zeros((m,len(J)))
        for k,nm in enumerate(names):
            if nm in J: own[:,J.index(nm)]=w[r][:,k]
        fore=np.zeros(len(J)); fore[J.index('forearm.'+s)]=1
        for k in range(R+1):
            z=(k/R)**1.4; X=P*(1-z)+far*z; g_=min(1,k/4); nv=n[r]*(1-g_)+un*g_; PP.append(X); NN.append(nv/np.linalg.norm(nv,axis=1)[:,None]); CC.append(sm(col,min(6,k))*(1-g_)+col.mean(0)*g_ if k else col); y=ss(np.array([z*.05]),.0,.030)[0]; WW.append(own*(1-y)+fore*y)
        o=np.arange(m); o2=np.roll(o,-1); Q=[]
        for k in range(R): A=off+k*m; Q+= [np.c_[A+o2,A+o,A+m+o],np.c_[A+o2,A+m+o,A+m+o2]]
        Q=np.concatenate(Q); X=np.concatenate(PP); c=np.cross(X[Q[:,1]]-X[Q[:,0]],X[Q[:,2]]-X[Q[:,0]]); out=(c*np.concatenate(NN)[Q[:,0]]).sum(); FF.append(Q if out>0 else Q[:,::-1]); off+=m*(R+1)
    X=np.concatenate(PP); o,w=top4(np.concatenate(WW)); c=np.c_[np.concatenate(CC),np.ones(len(X))]; p=G.j['meshes'][a['mesh']]['primitives'][0]
    m=dict(G.j['materials'][p['material']]); m['name']='Skin_Wrists'; G.j['materials'].append(m); G.j['meshes'].append(dict(name='Skin_Wrists',primitives=[dict(attributes=dict(POSITION=G.add(U(X),'VEC3',mm=True),NORMAL=G.add(U(np.concatenate(NN)),'VEC3'),TEXCOORD_0=G.add(np.zeros((len(X),2)),'VEC2'),COLOR_0=G.add(c,'VEC4'),JOINTS_0=G.add(o,'VEC4',5121),WEIGHTS_0=G.add(w,'VEC4')),indices=G.add(np.concatenate(FF).ravel(),'SCALAR',5125),material=len(G.j['materials'])-1)]))
    G.N.append(dict(name='Skin_Wrists',mesh=len(G.j['meshes'])-1,skin=a['skin'])); next(n for n in G.N if G.N.index(a) in n.get('children',[]))['children'].append(len(G.N)-1)
def arms(G):   # arms and ankles take the tone of his painted hands
    from PIL import Image; H=np.asarray(Image.open('tex/HandR_Color.webp').convert('RGB'),np.float32)/255; B=Glb('../models/woman.glb'); p=next(p for n,m,p in B.prims() if m=='Skin_HandR'); y=B.acc(p['attributes']['POSITION'])[:,1]; u=B.acc(p['attributes']['TEXCOORD_0'])[y>.900]; c=H[(u[:,1]*2047).astype(int).clip(0,2047),(u[:,0]*2047).astype(int).clip(0,2047)]; hand=(((c+.055)/1.055)**2.4).mean(0); done={}
    for n,m,p in G.prims():
        if n in ('Skin_Arms','Skin_Ankles'):
            i=p['attributes']['COLOR_0']
            if i not in done:
                q=G.acc(i).astype(float); y=G.acc(p['attributes']['POSITION'])[:,1]; r=q[(y<.96)&(y>.90)] if n!='Skin_Ankles' else q; q[:,:3]=np.clip(.45*q[:,:3]*(hand/r[:,:3].mean(0))+.55*hand,0,1); done[i]=G.add(q,'VEC4' if q.shape[1]==4 else 'VEC3')
            p['attributes']['COLOR_0']=done[i]
    print('hand tone',hand.round(3))
if __name__=='__main__': G=Glb('../woman/orig_closet.glb'); go(G); G.save('closet_src.glb')
