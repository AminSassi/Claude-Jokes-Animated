import numpy as np
def hull_low(x,y):   # lower convex hull of a curve, sampled back on x
    h=[]
    for p in zip(x,y):
        while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
        h.append(p)
    h=np.array(h); return np.interp(x,h[:,0],h[:,1])
def blur(a,s):
    r=int(3*s)+1; k=np.exp(-(np.arange(-r,r+1)/s)**2/2); k/=k.sum()
    for ax in (0,1): a=np.apply_along_axis(lambda v:np.convolve(np.pad(v,r,'edge'),k,'valid'),ax,a)
    return a
