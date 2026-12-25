"""Puts pictures and big meshes that several files use in library/shared once; the .glb points at them. Every byte is compared after writing."""
import json,struct,hashlib,os
BIG=48000
def read(p):
    b=open(p,'rb').read(); n=int.from_bytes(b[12:16],'little'); return json.loads(b[20:20+n]),b[28+n:]
def split(p,shared):
    J,B=read(p); V=J['bufferViews']; im={i['bufferView']:i for i in J.get('images',[])}; want=[hashlib.md5(B[v['byteOffset']:v['byteOffset']+v['byteLength']]).hexdigest() for v in V]
    out=bytearray(); bufs=[None]; NV=[]; mp={}; used=[]; at={}
    def put(h,ext,d):
        f=f'{h[:20]}.{ext}'; q=os.path.join(shared,f)
        if not os.path.exists(q):
            t=q+f'.{os.getpid()}'
            with open(t,'wb') as o: o.write(d)
            try: os.replace(t,q)
            except PermissionError:   # another worker just wrote the same file; the byte check below still covers it
                if not os.path.exists(q): raise
                os.remove(t)
        used.append(f); return '../shared/'+f
    for i,v in enumerate(V):
        d=B[v['byteOffset']:v['byteOffset']+v['byteLength']]
        if i in im: q=im[i]; q['uri']=put(want[i],'png' if q['mimeType'].endswith('png') else 'jpg',d); del q['bufferView'],q['mimeType']; continue
        mp[i]=len(NV); w={k:x for k,x in v.items() if k in('byteStride','target')}
        if len(d)>=BIG:
            if want[i] not in at: at[want[i]]=len(bufs); bufs.append(dict(uri=put(want[i],'bin',d),byteLength=len(d)))
            NV.append(dict(buffer=at[want[i]],byteOffset=0,byteLength=len(d),**w))
        else: out+=b'\0'*(-len(out)%4); NV.append(dict(buffer=0,byteOffset=len(out),byteLength=len(d),**w)); out+=d
    for a in J['accessors']:
        if 'bufferView' in a: a['bufferView']=mp[a['bufferView']]
    out+=b'\0'*(-len(out)%4) if out else b'\0'*4; bufs[0]=dict(byteLength=len(out)); J['buffers']=bufs; J['bufferViews']=NV; s=json.dumps(J,separators=(',',':')).encode(); s+=b' '*(-len(s)%4)
    open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(out))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(out),0x004E4942)+out)
    J2,B2=read(p); files={}   # nothing lost
    for i,h in enumerate(want):
        if i in im: d=open(os.path.join(shared,os.path.basename(im[i]['uri'])),'rb').read()
        else:
            v=J2['bufferViews'][mp[i]]; b=B2 if v['buffer']==0 else files.setdefault(v['buffer'],open(os.path.join(shared,os.path.basename(J2['buffers'][v['buffer']]['uri'])),'rb').read()); d=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
        assert hashlib.md5(d).hexdigest()==h,(p,i)
    return sorted(set(used))
