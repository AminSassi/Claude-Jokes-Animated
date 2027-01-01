# Captions: python cap.py OUT.ass t-file [t-file...]  One short line at a time, on the word. Narrator white, characters warm yellow.
import json,re,sys
FIX=[(r"\$\s?(\d+) ?,(\d+)",r"$\1,\2"),(r"\s+([,.?!])",r"\1")]
def load(f):
    s=open(f,encoding="utf8").read();return json.loads(s[s.index("{"):].strip().rstrip(";"))
def chunks(W,n=38):
    W=[w[:] for w in W];o=[];i=0
    while i<len(W)-1: # whisper splits "$11 ,000"
        if W[i+1][0].startswith(","):W[i][0]+=W[i+1][0];W[i][2]=W[i+1][2];del W[i+1]
        else:i+=1
    ln=lambda c:len(" ".join(x[0] for x in c));cl=[];c=[]
    for k,w in enumerate(W): # first whole clauses, then even halves or thirds: never one lonely word
        c.append(w)
        if (re.search(r"[.?!]$",w[0]) and w[0]!="Mrs.") or (w[0].endswith(",") and ln(c)>11 and ln(W[k+1:])>9):cl.append(c);c=[]
    if c:cl.append(c)
    for c in cl:
        k=-(-ln(c)//n);t=ln(c)/k;p=[]
        for q in range(k-1):
            b=min(range(1,len(c)),key=lambda z:abs(ln(c[:z])-t)+(5 if c[z-1][0].lower() in("a","the","of","to","in","and","but","that","his","your","he","you","it's") else 0));p.append(c[:b]);c=c[b:]
        o+=p+[c]
    i=0
    while i<len(o)-1: # a caption that would flash by joins its neighbour
        if ln(o[i])+1+ln(o[i+1])<=n and min(o[i][-1][2]-o[i][0][1],o[i+1][-1][2]-o[i+1][0][1])<.95 and o[i+1][0][1]-o[i][-1][2]<.5:o[i]+=o[i+1];del o[i+1]
        else:i+=1
    return o
def ts(t):return f"{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}"
def build(out,files,who,fixes={}):
    L=[]
    for f in files:
        T=load(f) if isinstance(f,str) else f
        for k in T:
            if k.endswith("_w"):
                for c in chunks(T[k]):
                    s=" ".join(x[0] for x in c)
                    for a,b in FIX+list(fixes.items()):s=re.sub(a,b,s)
                    L.append([c[0][1]-.04,c[-1][2]+.12,s[0].upper()+s[1:] if who(k) else s,who(k)])
    L.sort(key=lambda x:x[0])
    for a,b in zip(L,L[1:]):
        a[1]=max(a[1],a[0]+.55)
        if b[0]-a[1]<.35:a[1]=b[0]
    H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: N,Comic Sans MS,84,&H00F2FBFF,&H00F2FBFF,&H00260E1D,&H90260E1D,-1,0,0,0,100,100,0,0,1,6,2,2,100,100,46,1
Style: C,Comic Sans MS,84,&H0084E0FF,&H0084E0FF,&H00260E1D,&H90260E1D,-1,0,0,0,100,100,0,0,1,6,2,2,100,100,46,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open(out,"w",encoding="utf8").write(H+"".join(f"Dialogue: 0,{ts(max(0,a))},{ts(b)},{'C' if w else 'N'},,0,0,0,,{{\\fad(50,40)}}{s}\n" for a,b,s,w in L));print(out,len(L),"captions");[print(f"  {a:6.2f}-{b:6.2f} {'*' if w else ' '} {s}") for a,b,s,w in L]
