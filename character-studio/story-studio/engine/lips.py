"""Mouth shapes from the words really spoken: letters -> sounds -> shapes, spread over each word's own time and scaled by how loud the voice is.
Codes: A(ah) E(eh) I(ee) O(oh) U(oo) M(b m p) F(f v) L(l t d n) S(s z) C(ch sh j) R(r) T(th) K(k g h) W(w) """
import re,numpy as np
R=[(r'tion',"CUL"),(r'sion',"CUL"),(r'ough',"O"),(r'augh',"AF"),(r'eigh',"E"),(r'igh',"AI"),(r'tch',"C"),(r'sch',"SK"),(r'ch',"C"),(r'sh',"C"),(r'th',"T"),(r'ph',"F"),(r'wh',"W"),(r'ck',"K"),(r'qu',"KW"),(r'ng',"K"),(r'kn',"L"),(r'wr',"R"),(r'mb$',"M"),(r'oo',"U"),(r'ou',"AU"),(r'ow$',"O"),(r'ow',"AU"),(r'oa',"O"),(r'oi|oy',"OI"),(r'ee|ea|ie|ei',"I"),(r'ai|ay',"EI"),(r'au|aw',"O"),(r'ew|ue|ui',"U"),(r'er|ir|ur',"R"),(r'or',"OR"),(r'ar',"AR"),(r'x',"KS"),(r'a',"A"),(r'e',"E"),(r'i',"I"),(r'o',"O"),(r'u',"A"),(r'y$',"I"),(r'y',"I"),(r'[bmp]',"M"),(r'[fv]',"F"),(r'[ltdn]',"L"),(r'[sz]',"S"),(r'c(?=[eiy])',"S"),(r'[ckgh]',"K"),(r'g(?=e$)',"C"),(r'j',"C"),(r'q',"K"),(r'r',"R"),(r'w',"W")]
SPECIAL={"don't":"LOL",**dict(the="TA",a="A",i="AI",you="IU",your="IOR",of="AF",to="LU",two="LU",one="WAL",was="WAS",were="WR",what="WAL",who="KU",do="LU",does="LAS",my="MAI",by="MAI",why="WAI",me="MI",she="CI",he="KI",we="WI",be="MI",go="KO",no="LO",so="SO",they="TEI",there="TER",their="TER",are="AR",have="KAF",has="KAS",says="SES",said="SEL",wife="WAIF",life="LAIF",time="LAIM",people="MIML",love="LAF",come="KAM",coming="KAMIK",some="SAM",done="LAL",eyes="AIS",know="LO",give="KIF",live="LIF",once="WALS",woman="WUML",women="WIML",any="ELI",every="EFRI",really="RILI",home="KOM",gone="KOL",money="MALI",police="MOLIS",grandma="KRALMA")}
VOW=set('AEIOU')
def shapes(w):
    w=re.sub(r"[^a-z']",'',w.lower().replace('’',"'"))
    if w in SPECIAL: return SPECIAL[w]
    w=w.replace("'",''); magic=re.fullmatch(r'(.*[^aeiou])?([aeiou])([^aeiouwxyr])(e|es|ed|er)',w) is not None and len(w)>3
    if len(w)>3 and w.endswith('e'): w=w[:-1]; end=1
    else: end=0
    if len(w)>4 and re.search(r'[^td]ed$',w): w=w[:-2]+'d'
    o='';i=0
    while i<len(w):
        for p,s in R:
            m=re.compile(p.rstrip('$')).match(w,i)
            if m and (not p.endswith('$') or m.end()==len(w)):
                if magic and len(m[0])==1 and m[0] in 'aeiou' and i>=len(w)-(2 if end else 4) : s=dict(a='EI',i='AI',o='O',u='U',e='I')[m[0]]
                o+=s; i=m.end(); break
        else: i+=1
    return re.sub(r'(.)\1',r'\1',o) or 'E'
def track(words,a=None,sr=48000,t0=0.):   # words [[text,start,end]] in film time -> [[start,end,code,strength]]
    out=[]; env=None
    if a is not None:
        h=int(sr*.01); env=np.sqrt(np.convolve(np.pad(a,(0,h))**2,np.ones(h)/h,'same')[::h]+1e-9); ref=np.percentile(env[env>.01*env.max()],85)
    for w,s,e in words:
        c=shapes(w); L=np.array([2.1 if q in VOW else 1.0 if q in 'MFW' else .8 for q in c]); T=s+np.r_[0,np.cumsum(L)]/L.sum()*(e-s)
        for q,x,y in zip(c,T,T[1:]):
            k=1.
            if env is not None and q in VOW: i=int((x-t0)*100); j=max(i+1,int((y-t0)*100)); g=env[max(0,i):j]; k=float(np.clip((g.max()/ref)**.6 if len(g) else .7,.45,1.15))
            out.append([round(float(x),3),round(float(y),3),q,round(k,2)])
    return out
if __name__=='__main__':
    for w in "Your wife says, I don't get it, where do they keep coming from? must be the weather. bathroom basement spiders completely destroyed".split(): print(w,shapes(w),end=' | ')
