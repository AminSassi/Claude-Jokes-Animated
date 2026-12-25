"""timeline.py 01 : lines + word times + captions -> stories/01.tl.json and audio/01/vo.wav"""
import sys,os,re,json,difflib,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from vo import scripts,R,key; from lips import track
SW={'fucking':'F***ING','ass':'A**','shit':'SH*T','sex':'S*X',"dog's ass":''}
RED={'fucking','ass','shit','sex','snips','robbery','murdering','screams','scream','poop','butt'}
QUOTE=re.compile(r'\b(says|say|asks|whispers|scream),\s*',re.I)
cl=lambda w:re.sub(r"[^a-z0-9']",'',w.lower())
def align(text,words,dur):
    tk=text.split(); a=[cl(x) for x in tk]; b=[cl(w[0]) for w in words]; T=[None]*len(tk)
    for i,j,n in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for k in range(n): T[i+k]=(words[j+k][1],words[j+k][2])
    i=0
    while i<len(tk):
        if T[i] is None:
            j=i
            while j<len(tk) and T[j] is None: j+=1
            s=T[i-1][1] if i else 0; e=T[j][0] if j<len(tk) else dur; e=max(e,s+.05*(j-i)); L=[len(x)+1 for x in tk[i:j]]; c=s
            for k in range(i,j): d=(e-s)*L[k-i]/sum(L); T[k]=(c,c+d); c+=d
            i=j
        else: i+=1
    return [[tk[k],round(T[k][0],3),round(max(T[k][1],T[k][0]+.06),3)] for k in range(len(tk))]
def build(i,lead=.12,tail=1.3):
    S=scripts()[i]; t=lead; lines=[]; caps=[]; vis=[]; sr=48000; A=[]
    for n,(tx,gap) in enumerate(S['lines']):
        f=key(tx); m=json.load(open(f+'.json')); a,r=sf.read(f+'.wav')
        if r!=sr: a=np.interp(np.arange(0,len(a),r/sr),np.arange(len(a)),a)
        d=len(a)/sr; W=[[w,round(x+t,3),round(y+t,3)] for w,x,y in align(tx,m['words'],d)]; lines.append(dict(n=n,t=round(t,3),dur=round(d,3),text=tx,words=W)); A.append((t,a)); vis+=track(W,a,sr,t)
        # captions: 1 to 3 words, broken at punctuation; quotes in another colour
        g=[]; q=False; isq=[]; m2=QUOTE.search(tx); cut=len(tx[:m2.end()].split()) if m2 else 999
        for k,w in enumerate(W):
            g.append((k,w)); L=len(' '.join(x[1][0] for x in g)); nx=W[k+1] if k+1<len(W) else None
            if not nx or re.search(r'[.,!?;]$',w[0]) and w[0] not in('Dr.',) or len(g)>=3 or L+len(nx[0])>15 or cl(w[0]) in RED or cl(nx[0]) in RED or nx[1]-w[2]>.35:
                txt=' '.join(SW.get(cl(x[1][0]),x[1][0]) if cl(x[1][0]) in SW else x[1][0] for x in g); txt=re.sub(r'[.,;]+$','',txt).upper()
                caps.append(dict(a=g[0][1][1],b=w[2],t=txt,red=any(cl(x[1][0]) in RED for x in g),q=g[0][0]>=cut,big=len(W)<=2 and txt.endswith('!') or txt.endswith('!') and len(g)<=2)); g=[]
        t+=d+gap
    for k,c in enumerate(caps):
        c['a']=round(max(0,c['a']-.04),3); nx=caps[k+1]['a']-.04 if k+1<len(caps) else 1e9; c['b']=round(min(nx,c['b']+.45),3)
    dur=round((t+tail)*30)/30; v=np.zeros(int(dur*sr)+1)
    for s,a in A: k=int(s*sr); v[k:k+len(a)]+=a
    sf.write(R+f'audio/{i}/vo.wav',v,sr); json.dump(dict(id=i,title=S['title'],dur=dur,lines=lines,caps=caps,vis=vis),open(R+f'stories/{i}.tl.json','w',encoding='utf8'),ensure_ascii=False); return dur,lines
if __name__=='__main__':
    for i in sys.argv[1:]:
        d,L=build(i); print(i,'length',round(d,1),'s'); [print(f"{l['n']:2d} {l['t']:6.2f} {l['dur']:4.1f}  {l['text']}") for l in L]
