"""Copies the studio into the public repository, without anything we may not hand on. python build/lib/share.py <repo>"""
import json,os,shutil,sys,glob,re
S=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); D=os.path.join(os.path.abspath(sys.argv[1]),'character-studio'); W='D:/Work/Weird Stories'
if os.path.isdir(D): shutil.rmtree(D)
def cp(a,b): os.makedirs(os.path.dirname(b),exist_ok=True); shutil.copyfile(a,b)
for f in('index.html','closet.js','world.js','people.js','faces.js','serve.mjs','models/closet_man.glb','models/closet_woman.glb','models/closet_oldman.glb','models/closet_oldwoman.glb','library/people.json','old/gait.json','oldw/tune.json','library/CREDITS.md'): cp(f'{S}/{f}',f'{D}/{f}')
for d in('build','build/lib','man','woman','old','oldw','story-cast'):
    for f in glob.glob(f'{S}/{d}/*'):
        if re.search(r'\.(py|js|mjs|sh|html|md)$',f) and not re.search(r'backup|index_|_v\d+\.html',os.path.basename(f)): cp(f,f'{D}/{d}/{os.path.basename(f)}')
for f in glob.glob(S+'/library/people/*.jpg'): cp(f,f'{D}/library/people/{os.path.basename(f)}')
L=json.load(open(S+'/library/library.json')); U=json.load(open(S+'/library/raw/uses.json')); out={}; left=[]; need=set()
for k in L:
    out[k]=[o for o in L[k] if o['share']]; left+=[o['label'] for o in L[k] if not o['share']]
    for o in out[k]:
        for e in('glb','jpg'): cp(f"{S}/library/{k}/{o['f']}.{e}",f"{D}/library/{k}/{o['f']}.{e}")
        need|=set(U[f"{k}/{o['f']}"])
for x in need: cp(f'{S}/library/shared/{x}',f'{D}/library/shared/{x}')
json.dump(out,open(D+'/library/library.json','w'),indent=0)
for d in('engine','stories'):
    for r,_,fs in os.walk(f'{W}/{d}'):
        for f in fs:
            p=os.path.join(r,f)
            if re.search(r'\.(js|mjs|py|sh|html|json|md|txt)$',f) and '__pycache__' not in r and 'engine'+os.sep+'lib' not in p.replace('/',os.sep): cp(p,os.path.join(D,'weird-stories',os.path.relpath(p,W)))
cp(W+'/assets/get.py',D+'/weird-stories/assets/get.py') if os.path.exists(W+'/assets/get.py') else 0
cp(S+'/build/lib/README_repo.md',D+'/README.md'); open(D+'/.gitattributes','w',newline='\n').write('*.glb binary\n*.bin binary\n*.jpg binary\n*.png binary\n')
print({k:len(v) for k,v in out.items()},'left on the PC:',left)
for r,_,fs in os.walk(D):   # no personal folder names in public
    for f in fs:
        if re.search(r'\.(py|js|mjs|sh|html|json|md|txt)$',f):
            p=os.path.join(r,f); s=open(p,encoding='utf-8',errors='surrogateescape',newline='').read(); q=re.sub(r'(?i)(users[\\/]+)[a-z0-9]+(?=[\\/])',r'\1me',s)
            if q!=s: open(p,'w',encoding='utf-8',errors='surrogateescape',newline='').write(q)
