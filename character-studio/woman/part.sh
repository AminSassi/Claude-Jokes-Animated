#!/bin/bash
# only some moves again: bash part.sh Jump,Paper   (keeps the others)
i=0; for m in ${1//,/ }; do i=$((i+1)); (PART=z$i MOVES=$m bash run.sh ../build/s5_moves w4m.blend | grep -E "INFO x (paper|$m)|Error|line [0-9]" | cut -c1-230) & done; wait
python - "$1" <<'P'
import numpy as np,json,glob,os,sys
new=set(sys.argv[1].split(','))
for f in glob.glob('moves_[0-9]*.npz'):
    z=np.load(f); d={k:z[k] for k in z.files if k.split('|')[0] not in new}; j=json.load(open(f[:-3]+'json')); [j[a].pop(n,None) for a in ('rep','meta') for n in new]
    if len(d)<len(z.files): z.close(); np.savez_compressed(f,**d); json.dump(j,open(f[:-3]+'json','w'))
for i,f in enumerate(sorted(glob.glob('moves_z*.npz'))): k=100+max([int(q[6:-4]) for q in glob.glob('moves_[0-9]*.npz')])%100+1; os.replace(f,f'moves_{k}.npz'); os.replace(f[:-3]+'json',f'moves_{k}.json')
P
