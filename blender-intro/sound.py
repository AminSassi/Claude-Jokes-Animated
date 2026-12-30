"""all sounds of the intro, made to the picture -> OUT.wav (everything but the sea, switch and voice is made here)"""
import numpy as np,soundfile as sf,sys
SR=48000; DUR=282/30; N=int(DUR*SR); R=np.random.default_rng(5); L=np.zeros((N,2)); T=np.arange(N)/SR; A='D:/Work/Story Studio/'
sm=lambda a,b,t:(lambda x:x*x*(3-2*x))(np.clip((t-a)/(b-a),0,1))
def add(a,t,g,pan=0):
    a=np.asarray(a); k=int(t*SR); a=a[:max(0,N-k)]; L[k:k+len(a),0]+=a*g*(1-max(0,pan)); L[k:k+len(a),1]+=a*g*(1+min(0,pan))
def lp(x,f):
    X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(X/(1+(q/f)**4),len(x))
def bp(x,a,b): return lp(x,b)-lp(x,a)
def ting(d,b=1,f0=2350):
    t=np.arange(int(d*SR))/SR; o=0
    for m,g,q in((1,1,3.2),(1.52,.5,4.5),(2.74,.6,7),(3.9,.3,11),(5.3,.18,16)): o=o+g*b**(m-1)*np.sin(2*np.pi*f0*m*t+m)*np.exp(-q*t)
    return o*np.minimum(1,t*2500)
# ring: one touch of the table per half turn, faster and softer as it falls flat
ph=0; t=.05; 
while t<1.40:
    u=t/1.46; rate=5+34*u**3; add(ting(.35,.55+.3*R.random(),2350*(1+.012*R.normal())),t,.050*(1-.35*u)*sm(0,.35,t),.15*np.sin(9*t)); t+=1/rate
roll=bp(R.normal(size=N),1800,5200)*(.5+.5*np.sin(2*np.pi*(5*T+8*T**4/1.46**3)))*sm(0,.3,T)*(1-sm(1.36,1.47,T))*(.3+T/1.46); add(roll,0,.05)
add(ting(1.5,.9),1.46,.075)
# soft low cloth of music: a slow minor chord that opens until the moon fills the picture, then stops dead
def pad(fs,a,b,g):
    x=np.zeros((N,2))
    for f in fs:
        for d in(-.0035,.0012,.004):
            p=R.random()*6; w=sum(np.sin(2*np.pi*f*(1+d)*k*T+p*k)/k**1.7 for k in(1,2,3,4,5)); x[:,0]+=w*(.6+.4*np.sin(p)); x[:,1]+=w*(.6-.4*np.sin(p))
    return x*(sm(a[0],a[1],T)*(1-sm(b[0],b[1],T)))[:,None]*g/len(fs)
STOP=(6.02,6.05)
L+=pad((73.4,110,146.8,174.6),(1.5,3.2),(4.2,5.0),.055)+pad((58.3,116.5,146.8,233.1),(4.1,5.0),STOP,.075)+pad((293.7,349.2,440,587.3),(4.4,5.95),STOP,.075)
rise=bp(R.normal(size=N),500,3500)*sm(4.6,6.0,T)**2*(1-sm(*STOP,T)); add(rise,0,.10)
for t0,g in((1.72,.06),(3.02,.10)): tt=np.arange(int(.9*SR))/SR; add(np.sin(2*np.pi*(46*tt+9*(1-np.exp(-9*tt))))*np.exp(-4.5*tt)*np.minimum(1,tt*60),t0,g*1.6)
tt=np.arange(int(.5*SR))/SR; add(ting(.7,.35,1480),2.02,.022)
sea=sf.read(A+'audio/sfx/a_sea.wav')[0][8*SR:][:N]; add(sea/np.sqrt((sea**2).mean())*.035*(sm(2.95,3.7,T)*(1-sm(5.0,6.0,T)*.6)*(1-sm(*STOP,T)))[:len(sea)],0,1)
wind=bp(R.normal(size=N),180,700)*(.6+.4*np.sin(2.1*T))*sm(2.9,3.6,T)*(1-sm(*STOP,T)); add(wind,0,.035)
# toilet room: thin lamp hum, a tap that drips, his shirt when he turns
room=(np.sin(2*np.pi*100*T)*.5+np.sin(2*np.pi*200*T)*.35+np.sin(2*np.pi*400*T)*.12)*.007+bp(R.normal(size=N),200,1500)*.006; add(room*sm(6.03,6.08,T)*(1-sm(7.925,7.935,T)),0,1)
def drip(t,g):
    q=np.arange(int(.12*SR))/SR; d=np.sin(2*np.pi*(900*q+4200*q**2))*np.exp(-38*q)*np.minimum(1,q*900)
    for k,h in((0,1),(.061,.35),(.113,.2),(.19,.1)): add(d,t+k,g*h,.35)
drip(6.36,.15); drip(8.02,.05)
cl=bp(R.normal(size=N),900,5200)*(np.exp(-((T-6.86)/.09)**2)+.7*np.exp(-((T-7.08)/.07)**2)); add(cl,0,.05)
v=sf.read(A+'intro/mind.wav')[0]; v=v if v.ndim==1 else v.mean(1); v=v[int(.36*SR):int(1.16*SR)].copy(); v[-2400:]*=np.linspace(1,0,2400); v=v/np.abs(v).max()
e=np.zeros(int(.35*SR)+len(v)); e[:len(v)]=v
for d,g in((.017,.22),(.031,.16),(.047,.12),(.073,.08),(.11,.05)): k=int(d*SR); e[k:k+len(v)]+=lp(v,3500)*g
add(e,7.12,.27)
c=sf.read(A+'audio/sfx/h4_switch.wav')[0]; add(c/np.abs(c).max(),7.93-np.argmax(np.abs(c)>.3*np.abs(c).max())/SR,.20)
# title: the ring again, one turn, settling
for i,t in enumerate((8.12,8.30,8.50,8.74,9.02)): add(ting(1.0,.6-.05*i),t,.045*(1-.1*i))
L*=(1-sm(DUR-.18,DUR,T))[:,None]; sf.write(sys.argv[1],L.astype(np.float32),SR,subtype='FLOAT'); print('peak',np.abs(L).max())
for a in np.arange(0,DUR,.5): s=L[int(a*SR):int((a+.5)*SR)]; print(f'{a:.1f}:{20*np.log10(np.sqrt((s**2).mean())+1e-9):.0f}',end=' ')
