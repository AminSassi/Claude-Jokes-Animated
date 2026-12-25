"""raw exports -> library/places, library/objects, library/library.json, CREDITS.md. Every source is read from the .glb itself."""
import json,re,os,sys,glob,shutil
from concurrent.futures import ProcessPoolExecutor as P
sys.path.insert(0,os.path.dirname(__file__)); from pack import pack; from split import split
H=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../library')); LIB='D:/Work/Weird Stories/assets/lib/'
def names(f):
    b=open(f,'rb').read(int.from_bytes(open(f,'rb').read(20)[12:16],'little')+20); return sorted({n['name'] for n in json.loads(b[20:])['nodes'] if re.match(r'(ph:|lib/)',n.get('name',''))})
def job(a):
    k,f,o=a; src=f'{H}/raw/{k[0]}_{f}.glb'; dst=f'{H}/{k}/{f}.glb'; r=pack(src,dst); shutil.copyfile(f'{H}/pics/{k[0]}_{f}.jpg',f'{H}/{k}/{f}.jpg'); n=names(dst); u=split(dst,H+'/shared'); return k,f,(r[1],u),n
def lic(n,cache={}):
    if n.startswith('ph:'): return dict(title=n[3:].replace('_',' '),by='Poly Haven',licence='CC0',url='https://polyhaven.com/a/'+n[3:],share=True)
    d,x=n.split('/')[1:3]
    if d in('cars','houses','animals'): return dict(title=x,by='CGTrader download',licence='CGTrader royalty-free',url='',share=False)
    if d not in cache: cache[d]=json.load(open(f'{LIB}{d}/licences.json',encoding='utf-8')) if os.path.exists(f'{LIB}{d}/licences.json') else {}
    q=cache[d].get(x) or {}; l=q.get('licence') or 'unknown'; return dict(title=q.get('title') or x,by=q.get('author') or q.get('creator') or 'unknown',licence=l,url=q.get('source') or q.get('url') or q.get('page') or '',share=l.startswith(('CC0','CC-BY')))
if __name__=='__main__':
    t=open(os.path.join(os.path.dirname(__file__),'catalog.js'),encoding='utf-8').read(); pl=json.load(open(H+'/raw/places.json')); ob=json.load(open(H+'/raw/objects.json'))
    PL=re.findall(r'\["(\w+)","([^"]+)","([^"]+)","(\d\d)","(\w+)"\]',t); OB=[(re.sub(r'^(ph:|lib/[\w-]+/)','',n).lower(),l,g) if k=='P' else (n,m,l) if False else None for k,n,l,g,m in []]
    OB=[]
    for m in re.finditer(r'\bP\("([^"]+)","([^"]+)","([^"]+)"|\bH\("(\w+)","\w+","([^"]+)","([^"]+)"',t): OB.append((re.sub(r'^(ph:|lib/[\w-]+/)','',m[1]).lower(),m[2],m[3]) if m[1] else (m[4],m[5],m[6]))
    AN=re.findall(r'\["(\w+)","([^"]+)","([^"]+)","animal","(\w+)"',t); PLUS=dict(lake=dict(at=[.75,.85],y=.32),plane_sky=dict(empty=True))
    for k in('places','objects','shared'): os.makedirs(f'{H}/{k}',exist_ok=True)
    with P(8) as ex: R={(k,f):(s,n) for k,f,s,n in ex.map(job,[('places',p[0],0) for p in PL]+[('objects',o[0],0) for o in OB])}
    used={}; US={}; out=dict(places=[],objects=[])
    def share(ns):
        for n in ns: used[n]=lic(n)
        return all(used[n]['share'] for n in ns)
    for f,l,g,s,n in PL: r=pl[f]; (z,u),ns=R['places',f]; US[f'places/{f}']=u; out['places'].append({k:v for k,v in dict(f=f,label=l,group=g,story=s,tod=r.get('tod'),bg=r.get('bg'),fog=r.get('fog'),share=share(ns),mb=round(z/1e6,1),**PLUS.get(f,{})).items() if v is not None})
    for f,l,g in OB: (z,u),ns=R['objects',f]; US[f'objects/{f}']=u; out['objects'].append(dict(f=f,label=l,group=g,size=ob[f]['size'],share=share(ns),mb=round(z/1e6,2)))
    for f,l,g,n in AN: shutil.copyfile(f'{LIB}animals/{n}.glb',f'{H}/objects/{f}.glb'); shutil.copyfile(f'{H}/pics/o_{f}.jpg',f'{H}/objects/{f}.jpg'); out['objects'].append(dict(f=f,label=l,group=g,size=ob[f]['size'],scale=ob[f]['scale'],y=ob[f]['y'],alive=True,share=False,mb=round(os.path.getsize(f'{H}/objects/{f}.glb')/1e6,2)))
    json.dump(out,open(H+'/library.json','w'),indent=0); json.dump(US,open(H+'/raw/uses.json','w'))
    live={x for u in US.values() for x in u}; [os.remove(f'{H}/shared/{x}') for x in os.listdir(H+'/shared') if x not in live]
    with open(H+'/CREDITS.md','w',encoding='utf-8') as c:
        c.write('# Where the 3D library comes from\n\nRooms and everything not listed here were built for the Weird Stories videos. Wall, floor and ground pictures: Poly Haven (CC0).\n\nCC-BY models need the name of their maker in the video description.\n\n| Model | Made by | Licence | Link |\n|---|---|---|---|\n'+''.join(f"| {v['title']} | {v['by']} | {v['licence']} | {v['url']} |\n" for n,v in sorted(used.items(),key=lambda a:(a[1]['licence'],a[1]['by'],a[1]['title'])) if v['share']))
    print(len(out['places']),'places',round(sum(p['mb'] for p in out['places'])),'MB,',len(out['objects']),'objects',round(sum(p['mb'] for p in out['objects'])),'MB'); print('not shareable:',[p['f'] for k in out for p in out[k] if not p['share']]); print('no licence:',[n for n,v in used.items() if not v['share']])
