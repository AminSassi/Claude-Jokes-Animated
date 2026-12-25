# recam.py: replace pieces of one shot's camera, by shot key, failing loudly if the piece is not there
import re
def recam(story,L):
    p=f'D:/Work/Weird Stories/stories/{story}.js'; ls=open(p,encoding='utf8').read().split('\n')
    for key,subs in L:
        n=[i for i,l in enumerate(ls) if re.match(r'\s*\["'+re.escape(key)+'"',l)]; assert len(n)==1,(story,key,n); i=n[0]
        for a,b in subs:
            if a=='CAM': ls[i],k=re.subn(r'cam: \{[^{}]*\}','cam: '+b,ls[i],count=1); assert k==1,key
            else: assert ls[i].count(a)==1,(key,a,ls[i].count(a)); ls[i]=ls[i].replace(a,b)
    open(p,'w',encoding='utf8').write('\n'.join(ls))
