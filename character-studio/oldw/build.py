"""Puts him together: aged shape + painted skin + white hair -> rest.glb, and his closet. python build.py"""
from glbio import *; from age import *; import hair,shape,os
shape.go('../models/woman.glb','rest0.glb'); import neck,subprocess; C=Glb('../woman/orig_closet.glb'); NT=neck.neckcolour('../models/woman.glb'); neck.go(C,src='neckskin.npz',tone=NT); from age import J as JJ; neck.wrists(C,JJ,tex='tex/Hand%s_Color.webp'); neck.arms(C); C.save('closet_src.glb'); shape.go('closet_src.glb','closet.glb')
G=Glb('rest0.glb'); j=G.j; T=lambda q:np.c_[q[:,0],-q[:,2],q[:,1]]; U=lambda q:np.c_[q[:,0],q[:,2],-q[:,1]]
for t in ('FaceR','FaceL','HandR','HandL'):
    for n in ('Color','Normal','Rough'): G.image(f'{t}_{n}',open(f'tex/{t}_{n}.webp','rb').read())
V=[];N=[];F=[];o=0; E_=[]; V0=[T(q.acc(p['attributes']['POSITION'])) for q in [Glb('../models/woman.glb')] for n,m,p in q.prims() if n=='Body' and 'Face' in m]
for n,m,p in G.prims():
    if n=='Body' and m=='Skin': q=G.acc(p['attributes']['COLOR_0']); q[:,:3]=q[:,:3]/q[:,:3].mean(0)*.12*np.array(NT)+.88*np.array(NT); p['attributes']['COLOR_0']=G.add(q,'VEC4' if q.shape[1]==4 else 'VEC3')
for n,m,p in G.prims():
    a=p['attributes']
    if n=='Body' and 'Face' in m: v=T(G.acc(a['POSITION'])); V.append(v); N.append(T(G.acc(a['NORMAL']))); F.append(G.acc(p['indices']).ravel().astype(int).reshape(-1,3)+o); o+=len(v); w=G.acc(a['TEXCOORD_0']); E_.append((w[:,0]>.70)&(w[:,1]<.27))
    if n=='Brows': q=T(G.acc(a['POSITION'])); assert len(q)%12==0; a['POSITION']=G.add(U(hair.brows(q)),'VEC3',mm=True)
hv,hn,hc,hf=hair.grow(np.r_[*V],np.r_[*N],np.r_[*F],np.r_[*E_],np.r_[*V0]); node=next(n for n in G.N if n.get('name')=='Hair'); me=j['meshes'][node['mesh']]; sk=j['skins'][node['skin']]['joints']; hd=[G.N[k]['name'] for k in sk].index('head')
j['materials'].append(dict(name='OldHair',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[.93,.92,.90,1],metallicFactor=0,roughnessFactor=.62)))
me['primitives']=[dict(attributes=dict(POSITION=G.add(U(hv),'VEC3',mm=True),NORMAL=G.add(U(hn),'VEC3'),COLOR_0=G.add(hc,'VEC4'),JOINTS_0=G.add(np.tile([hd,0,0,0],(len(hv),1)),'VEC4',5121),WEIGHTS_0=G.add(np.tile([1.,0,0,0],(len(hv),1)),'VEC4')),indices=G.add(hf.ravel(),'SCALAR',5125),material=len(j['materials'])-1)]
for m in j['materials']:
    c=dict(BrowDark=[.36,.31,.27,1],BrowLight=[.60,.55,.50,1],Lash=[.09,.065,.055,1]).get(m['name'])
    if c: m['pbrMetallicRoughness']['baseColorFactor']=c; m['pbrMetallicRoughness'].pop('baseColorTexture',None)
for m in j['materials']:
    if m['name'].startswith('Gold'): m['pbrMetallicRoughness'].update(baseColorFactor=[.90,.86,.80,1],metallicFactor=0,roughnessFactor=.25)   # small pearls
print('hair points',len(hv),'MB',round(G.save('rest.glb'),1))
