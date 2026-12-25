# writes the credits + description file for the 15 videos
import re,json,glob,os
R='D:/Work/Weird Stories/'; T={}; cur=None
for l in open(R+'stories/scripts.txt',encoding='utf8'):
    m=re.match(r'=(\d\d) \S+ \| (.*)',l)
    if m: cur=m[1]; T[cur]=m[2].strip()
M=dict(m_monkeys='Monkeys Spinning Monkeys',m_pizz='Divertimento K131 / Pizzicato version',m_sneaky='Sneaky Snitch',m_invest='Investigations',m_duck='Fluffing a Duck',m_marty='Marty Gots a Plan',m_weasel='Scheming Weasel (faster version)',m_hitman='Hitman')
M['m_pizz']='Divertissement Pizzicato'
L={}
for f in glob.glob(R+'assets/lib/*/licences.json'):
    d=os.path.basename(os.path.dirname(f))
    for k,v in json.load(open(f,encoding='utf8')).items(): L[d+'/'+k]=v
sets=open(R+'engine/sets.js',encoding='utf8').read()+open(R+'engine/film.js',encoding='utf8').read(); out=[]; allcc={}
for i,t in sorted(T.items()):
    s=open(R+f'stories/{i}.js',encoding='utf8').read(); s+=open(R+'stories/03_kit.js',encoding='utf8').read() if i=='03' else ''
    mu=[M[k] for k in M if f'"{k}"' in s]
    cc=[]
    for k,v in L.items():
        lic=(v.get('licence') or ''); d,n=k.split('/')
        if 'BY' in lic and (f'"lib/{k}"' in s+sets or (f'lib/{d}/' in s and f'"{n}"' in s)): cc.append(f'"{v.get("title")}" by {v.get("author") or v.get("creator")} ({v.get("source") or v.get("page")})')
    out.append((i,t,mu,sorted(set(cc))))
with open(R+'stories/credits.txt','w',encoding='utf8') as f:
    f.write('CREDITS TO PASTE UNDER EACH VIDEO\n\nThe music is free to use, but only with this credit. Keep it in the description.\n')
    for i,t,mu,cc in out:
        f.write(f'\n{i} - {t}\nMusic: '+', '.join(mu)+' by Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0, http://creativecommons.org/licenses/by/4.0/\n')
        if cc: f.write('3D models (Creative Commons BY 3.0): '+'; '.join(cc)+'\n')
