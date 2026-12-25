"""Last step of the closet: python fit.py closet_in.glb model.glb who closet_out.glb
The moves are solved for the default clothes. Where something touches (sleeves, back, shoulders, belly, seat, thighs, soles) no other garment may stand out further than those;
loose tops also move with the waistband they hang over."""
import sys,json,numpy as np,contact_audit as A   # contact_audit also asks for full speed
from scipy.spatial import cKDTree,ConvexHull
src,mod,who,dst=sys.argv[1:5]; C=A.Glb(src); M=A.Glb(mod); b=bytearray(open(src,'rb').read()); jl=int.from_bytes(b[12:16],'little'); B0=28+jl; J=C.j
def get(G,name):
    n=next(q for q in G.N if q.get('name')==name and 'mesh' in q); jn=[G.N[k]['name'] for k in G.j['skins'][n['skin']]['joints']]; r=[]
    for p in G.j['meshes'][n['mesh']]['primitives']: a=p['attributes']; r.append(dict(a=a,V=G.acc(a['POSITION']).astype(float),N=G.acc(a['NORMAL']).astype(float),J=G.acc(a['JOINTS_0']).astype(int),W=G.acc(a['WEIGHTS_0']).astype(float),F=G.acc(p['indices']).reshape(-1,3).astype(int)))
    return r,jn
def put(i,X):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; d=np.dtype(A.CT[a['componentType']]); c=A.NC[a['type']]; o=B0+v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or d.itemsize*c
    X=np.round(X*np.iinfo(d).max) if a.get('normalized') else X; np.ndarray((len(X),c),d,b,o,(st,d.itemsize))[:]=X.astype(d)
    if 'min' in a: a['min']=X.min(0).tolist(); a['max']=X.max(0).tolist()
_n=next(q for q in M.N if q.get('name')=='Body' and 'mesh' in q); _s=M.j['skins'][_n['skin']]; _ib=M.acc(_s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); JP={M.N[k]['name']:np.linalg.inv(m)[:3,3] for k,m in zip(_s['joints'],_ib)}
def outer(V,N,k):   # is this the outside of the cloth? it faces away from the middle of the limb
    seg=[]
    for q in 'LR': seg+=[(JP[f'{a}.{q}'],JP[f'{b}.{q}']) for a,b in ((('upperarm','forearm'),('forearm','hand')) if k=='Top' else (('thigh','shin'),('shin','foot')))]
    h=JP['hips']; hi=np.array([0,1.47 if k=='Top' else 1.10,h[2]]); seg.append((np.array([0,.90 if k=='Top' else .84,h[2]]),hi)); best=np.full(len(V),9.); R=np.zeros_like(V)
    for i,(a,b) in enumerate(seg):
        t=np.clip(((V-a)@(b-a))/((b-a)@(b-a)),0,1); r=V-(a+t[:,None]*(b-a)); d=np.linalg.norm(r,axis=1); d=d if i<len(seg)-1 else d*.5; m=d<best; best[m]=d[m]; R[m]=r[m]
    return (N*R).sum(1)>0
def cat(G,names):
    V=[];N=[];Wt=[];jn=None
    for q in names:
        r,j=get(G,q); jn=jn or j
        for p in r: V.append(p['V']);N.append(p['N']); w=np.zeros((len(p['V']),len(jn))); [np.add.at(w,(np.arange(len(w)),p['J'][:,k]),p['W'][:,k]) for k in range(4)]; Wt.append(w)
    N=np.concatenate(N); return np.concatenate(V),N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None],np.concatenate(Wt),jn
D=dict(Top=cat(M,['Shirt']),Bottom=cat(M,['Trousers']),Shoes=cat(M,['Shoes'])) if who=='man' else dict(Top=cat(C,['Top_Knit']),Bottom=cat(C,['Bottom_Wide']),Shoes=cat(C,['Shoes_Boots']))
for k in ('Top','Bottom'): a,b_,c_,d_=D[k]; o=outer(a,b_,k); D[k]=(a[o],b_[o],c_[o],d_)
own=() if who=='man' else ('Top_Knit','Bottom_Wide','Shoes_Boots'); waist=D['Bottom'][0][:,1].max(); LOOSE=('Top_Jumper',) if who!='man' else ('Top_Jumper','Top_Tee','Top_Turtleneck')
for n in [q['name'] for q in C.N if 'mesh' in q]:
    k=n.split('_')[0]
    if n in own or k not in D or (who!='man' and k in('Bottom','Shoes')): continue
    pr,jn=get(C,n); V0,N0,W0,j0=D[k]; mx=0.
    for p in pr:
        V=p['V'].copy(); key=np.unique(np.round(V,5),axis=0,return_inverse=True)[1].ravel(); nk=key.max()+1; cnt=np.bincount(key,minlength=nk)[:,None]
        if k=='Shoes':
            for s in (1,-1):
                H=ConvexHull(V0[V0[:,0]*s>0]).equations; i=np.nonzero(V[:,0]*s>0)[0]
                for _ in range(40):
                    d=V[i]@H[:,:3].T+H[:,3]; m=d.argmax(1); e=d[np.arange(len(i)),m]; low=V[i,1]<.075; e=np.where(low,np.maximum(0,e),0); 
                    if e.max()<1e-4: break
                    V[i]-=H[m,:3]*e[:,None]
        else:
            T=cKDTree(V0); lab=np.array([A.part(q) for q in jn])[p['J'][np.arange(len(V)),p['W'].argmax(1)]]; arm=(np.char.find(lab.astype(str),'arm')>=0)|(np.char.find(lab.astype(str),'hand')>=0); x,y,z=V.T
            if k=='Top': front=np.clip((z-.02)/.05,0,1)*np.clip((.13-np.abs(x))/.05,0,1); back=np.clip((-z-.01)/.04,0,1); high=np.clip((y-1.22)/.08,0,1); w=np.maximum(np.maximum(front,back),high); w=w*np.maximum(np.clip((1.455-y)/.02,0,1),np.clip((np.abs(x)-.095)/.02,0,1))*np.where((z>0)&(np.abs(x)<.10),np.clip((1.36-y)/.03,0,1),1); w=np.where(arm,1,w*np.where(n in LOOSE,np.clip((y-waist-.03)/.05,0,1),1)); tol=np.where(arm,-.0016 if n=='Top_Jumper' else .0002,.0015 if who=='man' else np.where(front>np.maximum(back,high),.0012,-.0006))
            else: w=np.ones(len(V)); tol=np.where(y<.45,.0002,.0004)
            if k=='Bottom':   # never longer than the default pair, all the way round (its hem slants over the shoe)
                lo,l0=V[:,1].min(),V0[:,1].min()+.002
                if lo<l0:
                    for sd in (1,-1):
                        lw=V0[(V0[:,0]*sd>0)&(V0[:,1]<.15)]; c0=lw[:,[0,2]].mean(0); an=lambda q:np.degrees(np.arctan2(q[:,2]-c0[1],q[:,0]-c0[0]))%360; b_=(an(lw)//10).astype(int); h=np.array([lw[b_==q,1].min() if (b_==q).any() else np.nan for q in range(36)]); h=np.where(np.isnan(h),np.nanmax(h),h); h=np.max([np.roll(h,q) for q in (-1,0,1)],0)+.001
                        m=np.nonzero((V[:,0]*sd>0)&(V[:,1]<.15))[0]; a=an(V[m])/10-.5; f0=np.floor(a).astype(int); fr=a-f0; hh=h[f0%36]*(1-fr)+h[(f0+1)%36]*fr; V[m,1]=hh+(V[m,1]-lo)*(.15-hh)/(.15-lo)
            Ng=p['N']/np.maximum(np.linalg.norm(p['N'],axis=1),1e-9)[:,None]   # folds of a collar or cuff say nothing about its outside: sure=0 there
            for it in range(6):
                d,i=T.query(V,k=5); u=1/(d+.002); u/=u.sum(1)[:,None]; nn=(N0[i]*u[:,:,None]).sum(1); nl=np.linalg.norm(nn,axis=1); nn/=np.maximum(nl,1e-9)[:,None]; sure=np.clip((nl-.75)/.15,0,1); r=V-(V0[i]*u[:,:,None]).sum(1); s=(r*nn).sum(1); tan=np.linalg.norm(r-nn*s[:,None],axis=1); e=np.clip(s-tol,0,.09 if k=='Bottom' else .016)*sure*w*np.clip(((.030 if k=='Top' else .060)-tan)/.012,0,1)
                if k=='Bottom': e-=np.clip(tol-s,0,.02)*sure*np.clip((V[:,1]-.935)/.03,0,1)*((nn*Ng).sum(1)>.3)*(tan<.03)   # the waistband closes over a tucked shirt like his own
                E=np.c_[[np.bincount(key,(nn[:,c]*e),nk) for c in range(3)]].T/cnt; F=key[p['F']]
                for _ in range(2 if it<4 else 0):   # spread softly, so no ridge is left
                    a=np.zeros_like(E); m=np.zeros((nk,1)); [(np.add.at(a,F[:,q],E[F[:,(q+1)%3]]+E[F[:,(q+2)%3]]),np.add.at(m,F[:,q],2)) for q in range(3)]; E=.5*E+.5*a/np.maximum(m,1)
                V=V-E[key]
            if k=='Bottom':   # the last hand's width above the shoe is exactly the tested hem
                lm=V0[:,0]; g=np.clip((.19-V[:,1])/.05,0,1)[:,None]
                for sd in (1,-1):
                    o=V0[:,0]*sd>0; m=np.nonzero((V[:,0]*sd>0)&(g[:,0]>0))[0]
                    if len(m): S=V0[o]*[1,1,1]; d,i=cKDTree(S*[1,2.5,1]).query(V[m]*[1,2.5,1],k=4); u=1/(d+.002); u/=u.sum(1)[:,None]; tg=(S[i]*u[:,:,None]).sum(1); far=np.linalg.norm(V[m]-tg,axis=1)[:,None]; V[m]+=(tg-V[m])*g[m]*(((V[m]-tg)*(N0[o][i]*u[:,:,None]).sum(1)).sum(1)[:,None]>0)
            ow=np.zeros((len(V),len(jn))); [np.add.at(ow,(np.arange(len(V)),p['J'][:,c]),p['W'][:,c]) for c in range(4)]
            def follow(ow,Vb,Wb,jb,t,reach=.030):   # bend the way that garment bends
                q_,i=cKDTree(Vb).query(V,k=4); u=1/(q_+.004); u/=u.sum(1)[:,None]; nw=np.zeros_like(ow); np.add.at(nw,(slice(None),[jn.index(q) for q in jb]),(Wb[i]*u[:,:,None]).sum(1)); t=(t*np.clip((reach-q_[:,0])/.012,0,1))[:,None]; return ow*(1-t)+nw*t
            ow=follow(ow,V0,W0,j0,w)
            if k=='Top' and n not in LOOSE and __import__('os').environ.get('TUCKED'):   # under the belt line a tucked top bends with the waistband (old woman)
                Vb,Nb,Wb,jb=D['Bottom']; t=np.clip((waist+.004-V[:,1])/.030,0,1); ow=follow(ow,Vb,Wb,jb,t*t*(3-2*t)*~arm,.075)
            if n in LOOSE:   # the hem follows the waistband
                Vb,Nb,Wb,jb=D['Bottom']; q_,i=cKDTree(Vb).query(V,k=1); i=i[:,None]
                t=np.clip((waist+.10-V[:,1])/.09,0,1); ow=follow(ow,Vb,Wb,jb,t*t*(3-2*t)*~arm)
                r=V-Vb[i[:,0]]; s=(r*Nb[i[:,0]]).sum(1); g=np.where((V[:,1]<waist+.004)&~arm,np.clip(.0045-s,0,.012),0); V+=Nb[i[:,0]]*g[:,None]
        if k!='Shoes': ix=np.argsort(-ow,axis=1)[:,:4]; ww=np.take_along_axis(ow,ix,1); ww/=ww.sum(1)[:,None]; put(p['a']['JOINTS_0'],ix); put(p['a']['WEIGHTS_0'],ww)
        mx=max(mx,np.linalg.norm(V-p['V'],axis=1).max()); put(p['a']['POSITION'],V); fn=np.cross(V[p['F'][:,1]]-V[p['F'][:,0]],V[p['F'][:,2]]-V[p['F'][:,0]]); f0=np.cross(p['V'][p['F'][:,1]]-p['V'][p['F'][:,0]],p['V'][p['F'][:,2]]-p['V'][p['F'][:,0]]); S=[]
        for f_ in (fn,f0): a=np.zeros((nk,3)); [np.add.at(a,key[p['F'][:,q]],f_) for q in range(3)]; S.append(a/np.maximum(np.linalg.norm(a,axis=1),1e-12)[:,None])
        N=p['N']+(S[0]-S[1])[key]; put(p['a']['NORMAL'],N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None])
    print(n,'largest move mm',round(mx*1000,1))
for p in get(C,'Skin_Arms')[0]:   # the arm starts just under the short sleeve, not in the armpit
    n=next(q for q in C.N if q.get('name')=='Skin_Arms'); V=p['V']; t=np.full(len(V),9.)
    for q in 'LR': a,b_=JP[f'upperarm.{q}'],JP[f'forearm.{q}']; m=V[:,0]*a[0]>0; t[m]=((V[m]-a)@(b_-a))/((b_-a)@(b_-a))
    n_=p['N']/np.maximum(np.linalg.norm(p['N'],axis=1),1e-9)[:,None]; put(p['a']['POSITION'],V-n_*(.0016*np.clip((V[:,1].min()+.040-V[:,1])/.022,0,1))[:,None])   # the arm ends just under the skin of the hand
    F=p['F'].copy(); hide=(t[F]<.52).all(1); F[hide]=F[hide][:,:1]; ia=next(z['indices'] for z in J['meshes'][n['mesh']]['primitives'] if z['attributes']==p['a']); put(ia,F.reshape(-1,1)); print('Skin_Arms hidden',hide.sum(),'of',len(F))
js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); body=bytes(b[20+jl:]); out=b'glTF'+(2).to_bytes(4,'little')+(20+len(js)+len(body)).to_bytes(4,'little')+len(js).to_bytes(4,'little')+b'JSON'+js+body; open(dst,'wb').write(out)
