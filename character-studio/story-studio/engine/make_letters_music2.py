"""Own music and sounds for The Dead Soldier's Letters: m_letters (slow felt piano), pencil (writing), slide (paper on wood)."""
import numpy as np, soundfile as sf, os
SR=48000; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/audio/sfx/'; rng=np.random.default_rng(4)
def note(m,L=5.0,v=1.0):
    f=440*2**((m-69)/12); t=np.arange(int(L*SR))/SR; y=np.zeros_like(t)
    for d in (-.0006,.0007):
        for k in range(1,9): y+=np.sin(2*np.pi*f*(1+d)*k*np.sqrt(1+.0002*k*k)*t+k)*np.exp(-t*(.55+.42*k+f/900))/k**1.9
    th=rng.normal(0,1,len(t)); th=np.convolve(th,np.ones(90)/90,'same')*np.exp(-t*55)*.25
    return (y+th)*v*np.minimum(1,t/.008)
o=np.zeros(int(78*SR)); 
def put(m,t,v): y=note(m,5.5,v); a=int(t*SR); y=y[:len(o)-a]; o[a:a+len(y)]+=y
B=2.7; prog=[(45,[69,72,76]),(41,[69,72,77]),(48,[67,72,76]),(43,[67,71,74]),(45,[69,72,76]),(41,[69,72,77]),(38,[65,69,74]),(40,[64,68,71])]
for i,(b,c) in enumerate((prog*4)[:27]):
    q=.45 if 19<=i<=20 else 1
    if i==20: continue
    put(b,i*B,.8); put(b+12,i*B+.02,.35)
    for j,n in enumerate(c): put(n,i*B+.68*(j+.98),.5-.07*j)
ir=rng.normal(0,1,int(2.4*SR))*np.exp(-np.arange(int(2.4*SR))/SR*2.6); ir=np.convolve(ir,np.ones(12)/12,'same'); n=len(o)+len(ir); w=np.fft.irfft(np.fft.rfft(o,n)*np.fft.rfft(ir,n),n)[:len(o)]
o=o/np.abs(o).max()+.55*w/np.abs(w).max(); sf.write(R+'m_letters2.wav',(o/np.abs(o).max()*.7).astype(np.float32),SR)
