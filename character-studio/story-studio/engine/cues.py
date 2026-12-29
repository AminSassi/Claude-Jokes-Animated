# every shot cue under three matching rules; show where they differ and which give broken order
import re,json,glob
for f in sorted(glob.glob('stories/[01][0-9].js')):
    i=f[8:10]; T=json.load(open(f'stories/{i}.tl.json'))['lines']; keys=re.findall(r'^ *\["(\d+(?::[^"+]+)?(?:\+[\d.]+)?)", *\{',open(f,encoding='utf8').read(),re.M)
    def at(k,rule):
        m=re.match(r"(\d+)(?::([^+]+))?(?:\+([\d.]+))?$",k); L=T[int(m[1])]; t=L['t']
        if m[2]:
            w,_,n=m[2].partition('#'); n=int(n or 1); W=[(re.sub(r"[^A-Za-z0-9']","",x[0]),x[1]) for x in L['words']]
            cs=[t for a,t in W if a==w]; ci=[t for a,t in W if a.lower()==w.lower()]; sw=[t for a,t in W if a.lower().startswith(w.lower())]
            for c in {'cs':(cs,ci,sw),'ci':(ci,sw),'sw':(sw,)}[rule]:
                if len(c)>=n: t=c[n-1]; break
            else: return None
        return t+float(m[3] or 0)
    R={r:[at(k,r) for k in keys] for r in('cs','ci','sw')}
    out=[]
    for j,k in enumerate(keys):
        v={r:R[r][j] for r in R}
        if len(set(v.values()))>1 or None in v.values(): out.append((j,k,{r:(None if x is None else round(x-T[int(k.split(':')[0].split('+')[0])]['t'],2)) for r,x in v.items()}))
    bad={r:[keys[j] for j in range(len(keys)-1) if None in(R[r][j],R[r][j+1]) or R[r][j+1]-R[r][j]<0.3] for r in R}
    print(i,len(keys),'BROKEN',bad,'\n   DIFF',out)
