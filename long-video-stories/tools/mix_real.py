# The sound mix. REAL RECORDINGS ONLY: this file plays, cuts, filters and levels sounds, it never makes them.
#   import mix_real as M
#   M.start(seconds, "folder/with/wavs/", "music.wav")
#   M.S(...) one sound   M.bed(...) a room   M.music(...) the tune   M.crowd(...) heard through a small radio   M.big(...) the real place
#   M.voices([["line1",0.35],...], "segdir", ischar=lambda k:k[0] in "wbp")      M.finish("mix.wav")
import json,re,os,subprocess,numpy as np,soundfile as sf,voice_levels
from scipy.signal import resample_poly,butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000
def start(seconds,sfx,tune):
    global LEN,N,SFX,bus,C,W,vo
    LEN=seconds;N=int(LEN*SR);SFX=sfx;bus={k:np.zeros((N+SR*6,2)) for k in("mus","sfx","amb")};C={};vo=np.zeros((N+SR*4,2));W=sf.read(tune)[0];W=W/abs(W).max()
def src(n):
    if n not in C:
        y,sr=sf.read(SFX+n+".wav",always_2d=True);y=y[:,:2] if y.shape[1]>1 else np.repeat(y,2,1);g=np.gcd(sr,SR);C[n]=resample_poly(y,SR//g,sr//g,axis=0)
    return C[n]
def flt(y,lo=0,hi=0):
    if lo:y=sosfiltfilt(butter(2,lo,"high",fs=SR,output="sos"),y,axis=0)
    if hi:y=sosfiltfilt(butter(2,hi,"low",fs=SR,output="sos"),y,axis=0)
    return y
def fade(y,fi,fo):
    a,b=max(1,int(fi*SR)),max(1,int(fo*SR));y=y.copy();a=min(a,len(y));b=min(b,len(y));y[:a]*=np.linspace(0,1,a)[:,None]**.7;y[-b:]*=(np.linspace(1,0,b)[:,None])**1.5;return y
def speed(y,r):
    x=np.arange(0,len(y)-1,r);return np.stack([np.interp(x,np.arange(len(y)),y[:,c]) for c in(0,1)],1)
def put(b,t,y,g,pan=0):
    i=int(t*SR);y=y*10**(g/20)*np.array([min(1,1-pan),min(1,1+pan)]);n=min(len(y),len(bus[b])-i);bus[b][i:i+n]+=y[:n]
# t = film time, n = recording, a = where in it, d = how long, g = loudest point in dB
def S(t,n,a=0,d=None,g=-18,pan=0,rate=1,rev=0,fi=.004,fo=.06,lo=0,hi=0,b="sfx"):
    y=src(n)[int(a*SR):int((a+d)*SR) if d else None]
    if rev:y=y[::-1]
    if rate!=1:y=speed(y,rate)
    y=flt(y,lo,hi);y=fade(y,fi,fo);put(b,t,y/(abs(y).max()+1e-9),g,pan)
# a long bed: overlapped copies of a room recording, so no loop is heard
def bed(t0,t1,n,g,fi=.3,fo=.4,lo=0,hi=0,a=.3,rate=1,pan=0,env=None):
    y=flt(src(n)[int(a*SR):],lo,hi);y=speed(y,rate) if rate!=1 else y;x=int(.8*SR);L=int((t1-t0)*SR);o=np.zeros((L+len(y),2));i=k=0
    while i<L:
        z=y[::-1] if k%2 else y;z=z.copy();z[:x]*=np.sqrt(np.linspace(0,1,x))[:,None];z[-x:]*=np.sqrt(np.linspace(1,0,x))[:,None];o[i:i+len(z)]+=z;i+=len(z)-x;k+=1
    o=fade(o[:L],fi,fo);o/=np.sqrt((o**2).mean())+1e-9
    if env:o*=np.interp(np.arange(L)/SR+t0,*env)[:,None]
    put("amb",t0,o,g,pan)
def radio(y,drive=2.2):
    m=y.mean(1,keepdims=True);m=np.repeat(m,2,1);m=np.tanh(flt(m,380,2900)*drive);return m/abs(m).max()
def music(t,a,d,g,fi=.02,fo=.3,box=0,rate=1,env=None):
    y=W[int(a*SR):int((a+d*rate)*SR)];y=speed(y,rate) if rate!=1 else y.copy();y=radio(y) if box else y;y=fade(y,fi,fo)
    if env:y*=np.interp(np.arange(len(y))/SR+t,*env)[:,None]
    put("mus",t,y,g)
def room(d,seed):
    r=np.random.default_rng(seed);ir=r.normal(size=(int(d*SR),2))*np.exp(-np.arange(int(d*SR))/SR/(d*.2))[:,None];return flt(ir,280,4200)
def crowd(t0,t1,n,g,a=0,fi=.4,fo=.4,env=None): # a real stadium, heard through a small speaker
    y=radio(src(n)[int(a*SR):int((a+t1-t0)*SR)],1.4);y=fade(y,fi,fo)
    if env:y*=np.interp(np.arange(len(y))/SR+t0,*env)[:,None]
    put("amb",t0,y,g)
def big(t0,t1,n,g,a=0,fi=.1,fo=.3): # now we are really there: the same stadium, full size
    y=flt(src(n)[int(a*SR):int((a+t1-t0)*SR)],90,9000);y=fade(y,fi,fo);put("amb",t0,y/abs(y).max(),g)

# narrator x1.27 and characters x1.08 after matching their loudness: the balance the owner approved
def voices(place,seg,ischar,nar=1.27,cha=1.08):
    global vo,PLACE,SEG
    PLACE=[(x[0],x[1]) for x in place];SEG=seg;G=voice_levels.gains({k:f"{seg}/{k}.wav" for k,_ in PLACE},ischar)
    for k,t in PLACE:
        c=ischar(k);y=voice_levels.load(f"{seg}/{k}.wav")*G[k]*(cha if c else nar);pk=abs(y).max();y=np.concatenate([y,np.zeros(int(.6*SR))]);d,m=(.35,.13) if c else (.28,.07)
        w=np.stack([fftconvolve(y,room(d,7)[:,c]) for c in(0,1)],1);w*=pk*m/abs(w).max();y=np.concatenate([y,np.zeros(len(w)-len(y))])[:,None]+w;i=int(t*SR);vo[i:i+len(y)]+=y
    vo=np.tanh(sosfilt(butter(2,75,"high",fs=SR,output="sos"),vo,axis=0)*1.5)/1.5

def finish(path,want=12.,level=-15.):
    v=vo[:N].mean(1);e=np.sqrt(np.maximum(0,uniform_filter1d(v**2,4800)));e=np.clip(e/.045,0,1);e=uniform_filter1d(uniform_filter1d(e,6000),6000);duck=lambda d:(10**(-d*e/20))[:,None]
    B={k:bus[k][:N]*10**({"mus":4.,"sfx":1.5,"amb":2.}[k]/20) for k in bus};mixb=B["mus"]*duck(12)+B["sfx"]*duck(6)+B["amb"]*duck(4);
    # every sentence must be easy to follow: where the sounds are too close to the voice, they step back further, only while the words last
    rr=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);X=np.zeros(N);PL=[(k,int((t-l)*SR),int((t-l)*SR)+int(sf.info(f"{SEG}/{k}.wav").duration*SR)) for k,t,l in [(k,t,0) for k,t in PLACE]]
    WANT=want
    for _ in range(4):
        m2=mixb*(10**(-uniform_filter1d(uniform_filter1d(X,7200),7200)*e/20))[:,None]
        for k,i,j in PL:o=e[i:j]>.6;X[i:j]=min(14,X[i]+max(0,WANT-(rr(v[i:j][o])-rr(m2.mean(1)[i:j][o]))))
    mixb=mixb*(10**(-uniform_filter1d(uniform_filter1d(X,7200),7200)*e/20))[:,None]
    print("voice over sounds per line:"," ".join(f"{k}:{rr(v[i:j][e[i:j]>.6])-rr(mixb.mean(1)[i:j][e[i:j]>.6]):.0f}(-{X[i]:.0f})" for k,i,j in PL))
    out=mixb+vo[:N];n=int(.35*SR);out[-n:]*=np.linspace(1,0,n)[:,None]
    def lufs(a):
        sf.write(path+".tmp.wav",a,SR,subtype="FLOAT");q=subprocess.run(["ffmpeg","-hide_banner","-i",path+".tmp.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr;return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",q)[-1])
    for _ in(0,1):
        out*=10**((level-lufs(out))/20);a=maximum_filter1d(abs(out).max(1),961);out*=uniform_filter1d(np.minimum(1,.84/a),961)[:,None]
    r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);on=e>.6
    print("loudness",round(lufs(out),1),"peak dB",round(20*np.log10(abs(out).max()),1),"| voice over everything else while he speaks:",round(r(v[on])-r(mixb.mean(1)[on]),1),"dB")
    sf.write(path,out,SR,subtype="PCM_24");os.remove(path+".tmp.wav")
    q=out.mean(1);print("level per second:"," ".join(f"{i}:{round(r(q[i*SR:(i+1)*SR]))}" for i in range(int(LEN))))
