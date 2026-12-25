"""new.py ID SET name=base[:face] ... : turns the script in stories/scripts.txt into a rough story file, one plain shot per line, ready for: node engine/drive.mjs draft ID
SET is a room from engine/sets.js (living, kitchen, bedroom, hallway, ...). Never overwrites a story that exists. Needs engine/timeline.py ID first (voice and word times)."""
import sys,json,os,re
R='D:/Work/Story Studio/'; i,st,*who=sys.argv[1:]; p=R+f'stories/{i}.js'; tl=json.load(open(R+f'stories/{i}.tl.json',encoding='utf8'))
if os.path.exists(p): raise SystemExit('exists already: '+p)
if not re.search(rf'export (async )?(function|const) {st}\b',open(R+'engine/sets.js',encoding='utf8').read()): raise SystemExit('no room called '+st)
C={}
for w in who: n,b=w.split('='); b,_,f=b.partition(':'); C[n]=f'{{ base: "{b}"'+(f', face: {f}' if f else '')+' }'
N=list(C); out=[]
for k,l in enumerate(tl['lines']):
    t=l.get('text') or ' '.join(q[0] for q in l['words']); low=t.lower(); on=next((n for n in N if re.search(rf'\b{n}\b',low)),next((n for n in N if re.search(r'\bshe\b' if 'woman' in C[n] else r'\bhe\b',low)),N[k%len(N)])); say=', say: 1' if re.search(r'\b(says?|asks?|tells?)\b',low) else ''
    if k%3==2 and len(N)>1: o=N[(N.index(on)+1)%len(N)]; out.append(f'    ["{k}", {{ cam: {{ see: ["{on}:waist", "{o}:waist"], az: 0 }}, {on}: {{ at: [-.42, .6], face: 25, do: "Stand"{say} }}, {o}: {{ at: [.42, .6], face: -25, do: "Stand" }} }}],   // {t}')
    else: out.append(f'    ["{k}", {{ cam: {{ on: "{on}", f: "ms", az: {(-1)**k*12} }}, {on}: {{ at: [0, .6], do: "Stand"{say} }} }}],   // {t}')
out[0]=out[0].replace('{ cam','{ set: "a", tod: "day", cam',1)
open(p,'w',encoding='utf8').write('import * as X from "/engine/sets.js";\nexport default {\n  cast: { '+', '.join(f'{n}: {c}' for n,c in C.items())+' },\n  sets: { a: () => X.'+st+'() },\n  shots: [\n'+'\n'.join(out)+'\n  ] };\n'); print('wrote',p,len(out),'shots')
