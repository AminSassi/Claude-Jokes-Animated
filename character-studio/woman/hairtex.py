# My own hair picture: left half = dense scalp hair with a soft hairline, right half = four loose locks with ragged edges and tips.
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
rng=np.random.default_rng(8); W,H=2048,2048; col=np.zeros((H,W,3),np.float32); al=np.zeros((H,W),np.float32); hgt=np.zeros((H,W),np.float32)
base=np.array([.350,.205,.120]); lite=np.array([.600,.400,.240]); dark=np.array([.185,.100,.060]); y=np.arange(H)/H   # y=0 root, 1 tip
def strand(x0,w,v0,v1,shade,x_lo,x_hi,wob,wrap=False):
    ph=rng.random(3)*6.28; xc=x0+wob*(np.sin(y*3.1+ph[0])+.5*np.sin(y*7.7+ph[1])); iy=np.nonzero((y>=v0)&(y<=v1))[0]; t=(y[iy]-v0)/(v1-v0); ww=np.maximum(w*np.minimum(1,np.minimum(.25+t/.10,(1-t)/.10)),.35); r=int(w)+2
    for d in range(-r,r+1):
        xx=np.round(xc[iy]).astype(int)+d; q=1-np.abs(xx-xc[iy])/ww; m=q>0
        xw=(xx-x_lo)%(x_hi-x_lo)+x_lo if wrap else xx; m&=(xw>=x_lo)&(xw<x_hi); a=np.sqrt(np.clip(q[m],0,1)); yy,xv=iy[m],xw[m]; tone=shade*(1+.16*np.sin(y[yy]*9+ph[2]))+.22*(y[yy]-.35)+.22*(y[yy]-.35)+.22*(y[yy]-.35)+.22*(y[yy]-.35)+.22*(y[yy]-.35)+.22*(y[yy]-.35); c=np.where((tone>0)[:,None],base+(lite-base)*np.clip(tone,0,1)[:,None],base+(dark-base)*np.clip(-tone,0,1)[:,None]); k=.55+.45*a; col[yy,xv]=c*k[:,None]; al[yy,xv]=np.maximum(al[yy,xv],np.clip(a*1.6,0,1)); hgt[yy,xv]=a+rng.random()*.6
for i in range(2600): strand(rng.random()*1024,rng.uniform(1.4,3.6),(.004+.085*rng.random()**1.7) if rng.random()<.88 else rng.random()*.5,1.01,rng.normal(0,.42),0,1024,5,True)
for k in range(4):
    a,b=1024+k*256,1024+(k+1)*256; n=(190,150,95,40)[k]
    for i in range(n):
        u=np.clip(rng.normal(.5,.19),.05,.95); edge=abs(u-.5)*2; strand(a+8+u*240,rng.uniform(1.2,3.2),rng.random()*.03,1-(.30*rng.random()**1.4+.22*edge*rng.random()),rng.normal(.02,.45),a+2,b-2,6*(1-edge))
m=al>.02; bg=np.empty_like(col); 
for c in range(3): bg[:,:,c]=gf(np.where(m,col[:,:,c],0),9)/np.maximum(gf(m.astype(np.float32),9),1e-3)
bg=np.where((gf(m.astype(np.float32),9)>.01)[:,:,None],bg,base); out=np.where(m[:,:,None],col,bg); im=np.dstack([np.clip(out,0,1),al]); Image.fromarray((im*255).astype(np.uint8)).save('tex/Hair_Color.png')
h=gf(hgt,(3,.8)); gx=np.gradient(h,axis=1)*1.5; gy=np.gradient(h,axis=0)*1.5; n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2)[:,:,None]; Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save('tex/Hair_Normal.png'); print('dense cover',(al[200:,:1024]>.5).mean().round(3),'locks',[(al[:1200,1024+k*256:1280+k*256]>.5).mean().round(2) for k in range(4)])
