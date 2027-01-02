# python stale.py MINUTE : draws the first, middle and last frame of EVERY shot again with today's code and compares them with the frames that go into the video.
# A shot that differs was not redrawn after its drawing changed = an old frame. Must print "old shots: 0" before any export. (owner, 2027-01-02)
import sys,re,json,subprocess,os,shutil,numpy as np;from PIL import Image;from concurrent.futures import ThreadPoolExecutor as P
M={"1":("out","introfilm"),"2":("out5","m2film"),"3":("out7","m3film"),"4":("out8","m4film"),"5":("out9","m5film")}
m=sys.argv[1];o,film=M[m];t="tmpS"+m;shutil.rmtree(t,ignore_errors=True)
r=subprocess.run(["node","drive.mjs",t,"0,1",film],capture_output=True,text=True,encoding="utf8").stdout
q=re.search(r"\d+ frames [\d.]+s (\[.*\])",r);L=[x[:3] for x in json.loads(q.group(1))] if q else [[f"{i/30:.0f}s",i,i+29] for i in range(0,len(os.listdir(o)),30)] # minute 1 has no shot list: every second
F=sorted({a+int((b-a)*k) for _,a,b in L for k in(0,.5,1)});F=[f for f in F if os.path.exists(f"{o}/{f:04d}.jpg")]
K=[F[i::5] for i in range(5)]
with P(5) as x:list(x.map(lambda c:subprocess.run(["node","drive.mjs",t,",".join(map(str,c)),film],capture_output=True),K))
bad=[]
for f in F:
    a,b=(np.asarray(Image.open(f"{d}/{f:04d}.jpg").convert("L").resize((240,135)),float) for d in(o,t));d=abs(a-b);v=float((d>20).mean()*100)
    if v>.3:bad.append((next(n for n,a0,b0 in L if a0<=f<=b0),f,round(v,2)))
print("minute",m,"shots",len(L),"frames compared",len(F),"old shots:",len({b[0] for b in bad}),bad)
