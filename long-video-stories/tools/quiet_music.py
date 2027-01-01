# The quiet music under everything: a real recording, far below the voice, so no moment of the film is ever empty.
import glob,os,subprocess,numpy as np,soundfile as sf
SR=48000;FF="C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe"
def track(part): # part of the file name, e.g. "No.7"
    p=[x for x in glob.glob("real/*.mp3") if part in x][0];w="real/"+part.replace(".","").replace(" ","")+".wav"
    if not os.path.exists(w):subprocess.run([FF,"-v","error","-y","-i",p,"-ar",str(SR),"-ac","2",w],check=True)
    return sf.read(w)[0]
def under(bus,part,t0,t1,start,db=-35,env=None,fi=.8,fo=1.2,gaps=None):
    """db = average level. gaps = [(a,b)] stretches with no voice: there the music comes up 3 dB, slowly."""
    y=track(part)[int(start*SR):int((start+t1-t0)*SR)].copy();assert len(y)>=int((t1-t0)*SR)-2,("track too short",part);x=np.arange(len(y))/SR+t0
    # level the loud and the soft pages of the piece a little, so it is always there and never jumps out
    k=int(3*SR);r=np.sqrt(np.convolve((y**2).mean(1),np.ones(k)/k,"same")) if len(y)<k*2 else np.sqrt(np.interp(np.arange(len(y)),np.arange(0,len(y),480),np.convolve(np.add.reduceat((y**2).mean(1),np.arange(0,len(y),480))/480,np.ones(300)/300,"same")))
    y*=((np.median(r)+1e-6)/(r+np.median(r)*.25+1e-6))[:,None];y*=10**(db/20)/np.sqrt((y**2).mean())
    g=np.ones(len(y))
    for a,b in gaps or []:g=np.maximum(g,1+.41*np.clip(np.minimum((x-a)/.35,(b-x)/.35),0,1))
    if env:g*=np.interp(x,[p[0] for p in env],[p[1] for p in env])
    a,b=int(fi*SR),int(fo*SR);g[:a]*=np.linspace(0,1,a);g[-b:]*=np.linspace(1,0,b);i=int(t0*SR);n=min(len(y),len(bus)-i);bus[i:i+n]+=(y*g[:,None])[:n]
def holes(L,end,m=.7): # L = [(start,stop)] of the lines
    L=sorted(L);o=[];t=0
    for a,b in L+[(end,end)]:
        if a-t>m:o.append((t,a))
        t=max(t,b)
    return o
