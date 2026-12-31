# Our own synthesised sound kit (numpy only, no samples). import soundkit as K; K.put("sfx",time,K.thud(),gain_db,pan); K.save("bed.wav")
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
SR=48000;rng=np.random.default_rng(7);D=60.;N=int(D*SR)
db=lambda x:10**(x/20);rms=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
def bp(x,a,b,o=2):
    s=butter(o,[a/(SR/2),min(b,23000)/(SR/2)],"band",output="sos");return sosfiltfilt(s,x)
nz=lambda d:rng.normal(size=int(d*SR));tt=lambda d:np.arange(int(d*SR))/SR
bus={k:np.zeros((N+SR*3,2)) for k in("sfx","mus","hum")}
def put(b,t,x,g=0,pan=0):
    i=int(t*SR);x=x*db(g);bus[b][i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.414;bus[b][i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.414
nrm=lambda x:x/(abs(x).max()+1e-9)
hz=lambda m:440*2**((m-69)/12)
def hum(a,b,g=-27):
    # the one steady sound that tells the story: low, uneven, never a clean tone
    x=tt(b-a);h=sum(k*np.sin(2*np.pi*f*x+p+.25*np.sin(2*np.pi*r*x)) for f,k,p,r in[(43,1,.2,.31),(51.5,.75,1,.23),(64.5,.45,2,.17),(86,.2,.4,.4)])*(1+.16*np.sin(2*np.pi*1.28*x)**3)+bp(nz(b-a),30,75)[:len(x)]*3
    e=np.minimum(1,np.minimum(x,(b-a)-x)/.03);put("hum",a,nrm(h)*e,g)
def hush(a,b):
    # real silence, after a joke or before a turn
    i,j,k=int(a*SR),int(b*SR),int(.03*SR)
    for x in bus.values():x[i-k:i]*=np.linspace(1,0,k)[:,None];x[i:j]=0
def save(p):sf.write(p,sum(bus.values())[:N],SR)
def thud(f=70,d=.25,r=.06):x=tt(d);return nrm(np.sin(2*np.pi*(f*x+f*.6*(1-np.exp(-x*30))/30))*np.exp(-x/r)+bp(nz(d),150,900)*np.exp(-x/(r*.35))*.25)
def tick(f=2200,d=.08,r=.012):x=tt(d);return nrm(np.sin(2*np.pi*f*x)*np.exp(-x/r)+bp(nz(d),1500,8000)*np.exp(-x/(r*.4))*.6)
def ring(fs,d=1.,r=.3):x=tt(d);return nrm(sum(a*np.sin(2*np.pi*f*x)*np.exp(-x/(r*c)) for f,a,c in fs))
def cloth(d=.3,lo=700,hi=5200):x=tt(d);return nrm(bp(nz(d),lo,hi)*np.sin(np.pi*x/d)**1.4*(1+.5*np.sin(2*np.pi*17*x)))
def paper(d=.4):x=tt(d);g=np.repeat(rng.random(int(d*90)+2)**3,SR//90+1)[:len(x)];return nrm(bp(nz(d),1800,9500)*g*np.sin(np.pi*x/d)**.6)
def creak(d=.5,f0=310,f1=430):x=tt(d);ph=2*np.pi*np.cumsum(38+30*np.sin(np.pi*x/d))/SR;return nrm(bp(np.maximum(0,np.sin(ph))**14*(1+.4*nz(d)),f0,f1*4)*np.sin(np.pi*x/d)**.7)
def bubble(f=420,d=.12,up=1.6):x=tt(d);return nrm(np.sin(2*np.pi*f*(x+up*x*x*3))*np.sin(np.pi*x/d))
def poof(d=.35):x=tt(d);return nrm(bp(nz(d),180,2600)*np.exp(-x/.07)*np.minimum(1,x/.006))
def pop(f=520,d=.09):x=tt(d);return nrm(np.sin(2*np.pi*(f*x+f*4*x*x))*np.exp(-x/.02))
def pour(t,d,g=-24,p=.1):
    # water into china: noise narrows and its note climbs as the cup fills
    x=tt(d);f=520+900*(x/d)**1.4;ph=2*np.pi*np.cumsum(f*(1+.05*np.sin(2*np.pi*13*x)))/SR;w=np.repeat(rng.random(int(d*60)+2),SR//60+1)[:len(x)]
    put("sfx",t,nrm(bp(nz(d),700,5200)*.5*(.6+.4*w)+np.sin(ph)*bp(nz(d),8,45)*2.2)*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.08),g,p)
    for k in range(int(d*22)):put("sfx",t+k/22+rng.uniform(0,.03),bubble(480+k*26+rng.uniform(0,180),.05),g-7,p)
def pluck(f,d=.55,b=.5,seed=0):
    p=int(SR/f);r=np.random.default_rng(seed+int(f));y=np.zeros(int(d*SR));buf=np.convolve(r.uniform(-1,1,p),np.ones(5)/5,"same");n=len(y)
    k=0
    while k<n:
        m=min(p,n-k);y[k:k+m]=buf[:m];buf=.5*(buf+np.roll(buf,1))*(.985 if f<200 else .975);k+=p
    return nrm(bp(y,55,4200,1))*np.minimum(1,np.arange(n)[::-1]/2400)
hz=lambda m:440*2**((m-69)/12)
def brass(f,d,seed=0):
    x=tt(d);v=.004*np.sin(2*np.pi*5.3*x)*np.minimum(1,x/.4);ph=2*np.pi*f*np.cumsum(1+v)/SR;a=np.minimum(1,x/.05);return sum(np.sin(k*ph)/k**(1.7-.65*a) for k in range(1,14))*a
