# how fast the planted foot moves back under each body: that is the ground speed that stops feet sliding
import numpy as np,json,glob
def run(d):
    J={k:np.array(v) for k,v in json.load(open(d+'/joints.json'))['J'].items()}; o=[str(b) for b in np.load(d+'/collider.npz')['order']]; R={}
    for f in glob.glob(d+'/moves_*.npz'):
        z=np.load(f)
        for n in ('Walk','WalkFast','WalkCup','CarryBox','Jog','Run','Sneak'):
            if n in z.files:
                M=z[n]; v=[]
                for s in 'LR':
                    b=o.index('foot.'+s); p=np.r_[J['ankle'+s]-[0,.06,0],1]; q=(M[:,b]@p)[:,:3]; dy=np.diff(q[:,1])*30; h=(q[1:,2]+q[:-1,2])/2; m=h<h.min()+.012; v+=dy[m].tolist()
                R[n]=(np.median(v),len(M))
    return R
a,b=run('../build'),run('.'); print({n:(round(a[n][0],2),round(b[n][0],2),'ratio',round(b[n][0]/a[n][0],3)) for n in a}); print(json.load(open('speed.json')))
