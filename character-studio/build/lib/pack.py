"""Shrinks an exported .glb: same pictures once, photos as JPEG, unused parts out. python pack.py in.glb out.glb"""
import sys,json,struct,io,hashlib
from PIL import Image
def pack(src,dst,size=1024):
    b=open(src,'rb').read(); n=int.from_bytes(b[12:16],'little'); J=json.loads(b[20:20+n]); B=memoryview(b)[28+n:]
    views=J['bufferViews']; get=lambda i:bytes(B[views[i].get('byteOffset',0):views[i].get('byteOffset',0)+views[i]['byteLength']])
    alpha=set()
    for m in J.get('materials',[]):
        if m.get('alphaMode','OPAQUE')!='OPAQUE' and 'baseColorTexture' in m.get('pbrMetallicRoughness',{}): alpha.add(J['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
    data=[];seen={};remap={}
    def add(d,extra):
        h=(hashlib.md5(d).digest(),json.dumps(extra,sort_keys=True))
        if h not in seen: seen[h]=len(data); data.append((d,extra))
        return seen[h]
    imgs=[];im={}
    for i,q in enumerate(J.get('images',[])):
        raw=get(q['bufferView']); I=Image.open(io.BytesIO(raw)); a=i in alpha and I.mode=='RGBA' and I.getextrema()[3][0]<250
        if max(I.size)>size: I=I.resize([max(1,round(s*size/max(I.size))) for s in I.size],Image.LANCZOS); raw=None
        if a: 
            if raw is None or q['mimeType']!='image/png': o=io.BytesIO(); I.save(o,'PNG',optimize=True); raw=o.getvalue()
            mt='image/png'
        else:
            if raw is None or q['mimeType']!='image/jpeg': o=io.BytesIO(); I.convert('RGB').save(o,'JPEG',quality=88); raw=o.getvalue()
            mt='image/jpeg'
        v=add(raw,{}); k=(v,mt)
        if k not in im: im[k]=len(imgs); imgs.append(dict(bufferView=v,mimeType=mt))
        remap[i]=im[k]
    for t in J.get('textures',[]): t['source']=remap[t['source']]
    if imgs: J['images']=imgs
    acc={};A=[];ar={}
    for i,q in enumerate(J['accessors']):
        if 'bufferView' in q: e={k:v for k,v in views[q['bufferView']].items() if k in('byteStride','target')}; q['bufferView']=add(get(q['bufferView']),e)
        k=json.dumps(q,sort_keys=True)
        if k not in acc: acc[k]=len(A); A.append(q)
        ar[i]=acc[k]
    J['accessors']=A
    for m in J['meshes']:
        for p in m['primitives']:
            p['attributes']={k:ar[v] for k,v in p['attributes'].items()}
            if 'indices' in p: p['indices']=ar[p['indices']]
            for t in p.get('targets',[]): 
                for k in t: t[k]=ar[t[k]]
    for a in J.get('animations',[]):
        for s in a['samplers']: s['input']=ar[s['input']]; s['output']=ar[s['output']]
    for s in J.get('skins',[]): 
        if 'inverseBindMatrices' in s: s['inverseBindMatrices']=ar[s['inverseBindMatrices']]
    for q in J['nodes']:
        x=q.get('extensions',{}).get('EXT_mesh_gpu_instancing')
        if x: x['attributes']={k:ar[v] for k,v in x['attributes'].items()}
    out=bytearray();V=[]
    for d,e in data: out+=b'\0'*(-len(out)%4); V.append(dict(buffer=0,byteOffset=len(out),byteLength=len(d),**e)); out+=d
    out+=b'\0'*(-len(out)%4); J['bufferViews']=V; J['buffers']=[dict(byteLength=len(out))]; s=json.dumps(J,separators=(',',':')).encode(); s+=b' '*(-len(s)%4)
    open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(s)+len(out))+struct.pack('<II',len(s),0x4E4F534A)+s+struct.pack('<II',len(out),0x004E4942)+out); return len(b),28+len(s)+len(out)
if __name__=='__main__': print([round(x/1e6,1) for x in pack(sys.argv[1],sys.argv[2])],'MB')
