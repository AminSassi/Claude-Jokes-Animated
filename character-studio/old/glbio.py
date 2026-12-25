"""Read, change and write a .glb with numpy. Writing keeps only what is used."""
import json,struct,sys,os,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.b=bytearray(b[28+n:]); s.N=s.j['nodes']
    def bv(s,i): v=s.j['bufferViews'][i]; o=v.get('byteOffset',0); return s.b[o:o+v['byteLength']]
    def acc(s,i):
        a=s.j['accessors'][i]; c=NC[a['type']]; d=np.dtype(CT[a['componentType']]); n=a['count']
        if 'bufferView' in a: v=s.j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0) or d.itemsize*c; r=np.ndarray((n,c),d,s.b,o,(st,d.itemsize)).copy()
        else: r=np.zeros((n,c),d)
        if 'sparse' in a:
            q=a['sparse']; k=q['count']; iv=s.j['bufferViews'][q['indices']['bufferView']]; ix=np.frombuffer(s.b,CT[q['indices']['componentType']],k,iv.get('byteOffset',0)+q['indices'].get('byteOffset',0)); vv=s.j['bufferViews'][q['values']['bufferView']]; r[ix]=np.frombuffer(s.b,d,k*c,vv.get('byteOffset',0)+q['values'].get('byteOffset',0)).reshape(k,c)
        return r/np.iinfo(d).max if a.get('normalized') else r
    def view(s,raw):
        while len(s.b)%4: s.b.append(0)
        s.j['bufferViews'].append(dict(buffer=0,byteOffset=len(s.b),byteLength=len(raw))); s.b.extend(raw); return len(s.j['bufferViews'])-1
    def add(s,A,typ,ct=5126,mm=False):
        A=np.asarray(A,CT[ct]); a=dict(bufferView=s.view(A.tobytes()),componentType=ct,count=len(A),type=typ)
        if mm: a.update(min=np.atleast_1d(A.min(0)).tolist(),max=np.atleast_1d(A.max(0)).tolist())
        s.j['accessors'].append(a); return len(s.j['accessors'])-1
    def image(s,name,raw,mime='image/webp'):   # replace a picture by name
        i=next(k for k,m in enumerate(s.j['images']) if m.get('name')==name); s.j['images'][i].update(bufferView=s.view(raw),mimeType=mime)
    def prims(s,skip=('Prop_',)):
        for n in s.N:
            if 'mesh' in n and not n['name'].startswith(skip):
                for p in s.j['meshes'][n['mesh']]['primitives']: yield n['name'],s.j['materials'][p['material']]['name'],p
    def save(s,p):
        j=s.j; use=[]; seen={}
        def A(i):
            if i not in seen: seen[i]=len(use); use.append(i)
            return seen[i]
        used=set(); st=[r for sc in j['scenes'] for r in sc['nodes']]
        while st: i=st.pop(); used.add(i); st+=j['nodes'][i].get('children',[])
        ms=sorted({j['nodes'][i]['mesh'] for i in used if 'mesh' in j['nodes'][i]}); mm={o:k for k,o in enumerate(ms)}; j['meshes']=[j['meshes'][o] for o in ms]
        for i,n in enumerate(j['nodes']):
            if 'mesh' in n: n.pop('mesh') if i not in used else n.update(mesh=mm[n['mesh']])
        mats=sorted({q['material'] for m in j['meshes'] for q in m['primitives'] if 'material' in q}); m2={o:k for k,o in enumerate(mats)}; j['materials']=[j['materials'][o] for o in mats]
        for m in j['meshes']:
            for q in m['primitives']:
                if 'material' in q: q['material']=m2[q['material']]
                q['attributes']={k:A(v) for k,v in q['attributes'].items()}
                if 'indices' in q: q['indices']=A(q['indices'])
                if 'targets' in q: q['targets']=[{k:A(v) for k,v in t.items()} for t in q['targets']]
        for k in j.get('skins',[]): k['inverseBindMatrices']=A(k['inverseBindMatrices'])
        for a in j.get('animations',[]):
            for q in a['samplers']: q['input']=A(q['input']); q['output']=A(q['output'])
        if not j.get('animations'): j.pop('animations',None)
        T=set()
        def find(o):
            if isinstance(o,dict):
                for k,v in o.items():
                    if k.endswith('Texture') and isinstance(v,dict) and 'index' in v: T.add(v['index'])
                    find(v)
            elif isinstance(o,list): [find(v) for v in o]
        find(j['materials']); ims=set()
        for t in T: x=j['textures'][t]; ims|={x[k] for k in ('source',) if k in x}|{e['source'] for e in x.get('extensions',{}).values() if 'source' in e}
        old=j['bufferViews']; acc=j['accessors']; j['accessors']=[acc[i] for i in use]; out=bytearray(); nv=[]; vm={}
        def V(i):
            if i in vm: return vm[i]
            while len(out)%4: out.append(0)
            q=dict(old[i]); d=s.b[q.get('byteOffset',0):q.get('byteOffset',0)+q['byteLength']]; q['byteOffset']=len(out); q['buffer']=0; out.extend(d); vm[i]=len(nv); nv.append(q); return vm[i]
        for a in j['accessors']:
            if 'bufferView' in a: a['bufferView']=V(a['bufferView'])
            if 'sparse' in a: [a['sparse'][k].update(bufferView=V(a['sparse'][k]['bufferView'])) for k in ('indices','values')]
        tiny=None
        for i,m in enumerate(j.get('images',[])):
            if i in ims: m['bufferView']=V(m['bufferView'])
            else:   # unused picture: one clear pixel, so numbers stay the same
                if tiny is None:
                    import io; from PIL import Image; f=io.BytesIO(); Image.new('RGB',(1,1)).save(f,'WEBP'); d=f.getvalue()
                    while len(out)%4: out.append(0)
                    nv.append(dict(buffer=0,byteOffset=len(out),byteLength=len(d))); out.extend(d); tiny=len(nv)-1
                m['bufferView']=tiny; m['mimeType']='image/webp'
        while len(out)%4: out.append(0)
        j['bufferViews']=nv; j['buffers']=[dict(byteLength=len(out))]; t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4)
        open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(out))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(out),0x004E4942)+bytes(out)); return len(out)/1e6
