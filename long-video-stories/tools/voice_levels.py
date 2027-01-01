# Character voices are matched by ear-weighted loudness (K-weighting, ITU-R BS.1770), not by plain power:
# every character line goes UP: at least 3.5 dB above the narrator median, and never less than 1.5 dB above where it was,
import numpy as np,soundfile as sf
from scipy.signal import lfilter,resample_poly
CH=3.5
def kl(y,SR=48000):
    z=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],y);z=lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],z)
    h=int(.1*SR);w=int(.4*SR);p=np.array([(z[i:i+w]**2).mean() for i in range(0,max(1,len(z)-w),h)]);p=p[p>1e-7];p=p[p>.1*p.mean()];return -.691+10*np.log10(p.mean())
def load(f,SR=48000):
    y,sr=sf.read(f);y=resample_poly(y,SR,sr);a=abs(y);return y*.125/np.sqrt((y[a>a.max()*.08]**2).mean())
def gains(files,isch):
    L={k:kl(load(f)) for k,f in files.items()};m=float(np.median([v for k,v in L.items() if not isch(k)]));G={k:(10**(max(m+CH-L[k],1.5)/20) if isch(k) else 1.) for k in L}
    print("narrator",round(m,1),"| characters before:",{k:round(v-m,1) for k,v in L.items() if isch(k)});return G
