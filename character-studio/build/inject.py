# Writes every move into the model file. World transforms (Blender) -> local node tracks (glTF), derived from the file's own rest pose.
import json,struct,glob,sys,os,numpy as np
PN=np.load('pony.npz') if os.path.exists('pony.npz') else None; SC=json.load(open('tune.json')).get('height_scale',1.) if os.path.exists('tune.json') else 1.
def rd(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=20+n; m=struct.unpack('<I',b[o:o+4])[0]; return j,bytearray(b[o+8:o+8+m])
def q2m(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def m2q(M):   # batch, robust
    m=M; K=np.empty((len(m),4,4)); a=m[:,0,0];b=m[:,1,1];c=m[:,2,2]
    K[:,0]=np.stack([a-b-c,m[:,0,1]+m[:,1,0],m[:,0,2]+m[:,2,0],m[:,2,1]-m[:,1,2]],1); K[:,1]=np.stack([m[:,0,1]+m[:,1,0],b-a-c,m[:,1,2]+m[:,2,1],m[:,0,2]-m[:,2,0]],1); K[:,2]=np.stack([m[:,0,2]+m[:,2,0],m[:,1,2]+m[:,2,1],c-a-b,m[:,1,0]-m[:,0,1]],1); K[:,3]=np.stack([m[:,2,1]-m[:,1,2],m[:,0,2]-m[:,2,0],m[:,1,0]-m[:,0,1],a+b+c],1)
    w,v=np.linalg.eigh(K); q=v[:,:,3]
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]*=-1
    return q
def loc(n):
    M=np.eye(4)
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    M[:3,:3]=q2m(n.get('rotation',[0,0,0,1]))*np.array(n.get('scale',[1,1,1])); M[:3,3]=n.get('translation',[0,0,0]); return M
j,B=rd('rest.glb'); N=j['nodes']; ix={n.get('name'):i for i,n in enumerate(N)}; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
def world(i): return (world(par[i]) if i in par else np.eye(4))@loc(N[i])
X=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]); Xi=X.T; order=[str(b) for b in np.load('collider.npz')['order']]+(([str(q) for q in PN['_names']] if '_names' in PN.files else [f'pony{i}' for i in range(1,5)]) if PN is not None else []); G={b:world(ix[b]) for b in order}; bpar={b:next((c for c in order if ix[c]==par.get(ix[b])),None) for b in order}
def acc(a,typ,mm=False):
    while len(B)%4: B.append(0)
    a=np.asarray(a,np.float32); v=len(j['bufferViews']); j['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes)); B.extend(a.tobytes()); d=dict(bufferView=v,componentType=5126,count=len(a),type=typ)
    if mm: d.update(min=[float(a.min())],max=[float(a.max())])
    j['accessors'].append(d); return len(j['accessors'])-1
j['animations']=[]; times={}; err=0; meta={}
for f in glob.glob('moves_*.json'): meta.update(json.load(open(f))['meta'])
for f in sorted(glob.glob('moves_*.npz')):
    z=np.load(f)
    for n in [k for k in z.files if '|' not in k]:
        A=z[n]; T=len(A); A=A if PN is None else np.concatenate([A,PN[n]],1); P={b:X@A[:,k]@Xi@G[b] for k,b in enumerate(order)}; ch=[];sa=[]
        def track(node,path,v,typ):
            if np.abs(v-v[0]).max()<2e-5: v=v[[0,-1]]; t=(0,(T-1)/30)
            else: t=None
            key=(T,t is None)
            if key not in times: times[key]=acc(np.arange(T)/30 if t is None else t,'SCALAR',True)
            sa.append(dict(input=times[key],output=acc(v,typ),interpolation='LINEAR')); ch.append(dict(sampler=len(sa)-1,target=dict(node=node,path=path)))
        W={}
        for b in order:
            p=bpar[b]; PW=P[p] if p else np.repeat((world(par[ix[b]]) if ix[b] in par else np.eye(4))[None],T,0); L=np.linalg.inv(PW)@P[b]; q=m2q(L[:,:3,:3]); track(ix[b],'rotation',q,'VEC4'); r0=loc(N[ix[b]])[:3,3]; dt=np.linalg.norm(L[:,:3,3]-r0,axis=1).max()
            if not p: track(ix[b],'translation',L[:,:3,3],'VEC3')
            else: err=max(err,dt)
        for k in z.files:
            if k.startswith(n+'|'): M=X@z[k]@Xi; i=ix['Prop_'+k.split('|')[1]]; track(i,'rotation',m2q(M[:,:3,:3]),'VEC4'); track(i,'translation',M[:,:3,3],'VEC3')
        j['animations'].append(dict(name=n,channels=ch,samplers=sa,extras=meta[n]))
if SC!=1:   # her real height: one scaled parent above everything, ground speeds scaled with it
    sc_=j['scenes'][j.get('scene',0)]; N.append(dict(name='Person',scale=[SC]*3,children=sc_['nodes'])); sc_['nodes']=[len(N)-1]
    for a in j['animations']: a['extras']['speed']=round(a['extras']['speed']*SC*1.012,3)
for m in j['materials']:
    if m['name'].startswith('Hair_') and PN is not None: m['alphaMode']='MASK'; m['alphaCutoff']=.5; m['doubleSided']=True
while len(B)%4: B.append(0)
cut=0   # a baked picture already holds the skin colour; the old vertex colour would multiply on top of it
for m in j['meshes']:
    for p in m['primitives']:
        if 'baseColorTexture' in j['materials'][p.get('material',0)].get('pbrMetallicRoughness',{}) and p['attributes'].pop('COLOR_0',None) is not None: cut+=1
print('vertex colours dropped from',cut,'parts')
j['buffers'][0]['byteLength']=len(B); s=json.dumps(j,separators=(',',':')).encode(); s+=b' '*(-len(s)%4); out=struct.pack('<III',0x46546C67,2,12+8+len(s)+8+len(B))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(B),0x004E4942)+bytes(B); open(sys.argv[1],'wb').write(out)
print('clips',len(j['animations']),'size MB',round(len(out)/1e6,1),'largest joint stretch dropped mm',round(err*1000,3))
