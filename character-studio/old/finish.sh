#!/bin/bash
# model + moves -> test.glb, with ground speeds measured on his own feet
cd "$(dirname "$0")"; python build.py && python - <<'P'
import numpy as np,json,glob
def run(d):
    J={k:np.array(v) for k,v in json.load(open(d+'/joints.json'))['J'].items()}; o=[str(b) for b in np.load(d+'/collider.npz')['order']]; R={}
    for f in glob.glob(d+'/moves_*.npz'):
        z=np.load(f)
        for n in ('Walk','WalkFast','WalkCup','CarryBox','Jog','Run','Sneak'):
            if n in z.files:
                M=z[n]; v=[]
                for s in 'LR': b=o.index('foot.'+s); p=np.r_[J['ankle'+s]-[0,.06,0],1]; q=(M[:,b]@p)[:,:3]; dy=np.diff(q[:,1])*30; h=(q[1:,2]+q[:-1,2])/2; v+=dy[h<h.min()+.012].tolist()
                R[n]=np.median(v)
    return R
a,b=run('../build'),run('.'); S=json.load(open('../build/speed.json')); new={k:round(S[k]*b[k]/a[k],3) for k in S}; print('ground speed',S,'->',new)
for f in glob.glob('moves_*.json'):
    j=json.load(open(f)); [j['meta'][n].update(speed=new[n]) for n in j['meta'] if n in new]; json.dump(j,open(f,'w'))
P
python ../build/inject.py test.glb
