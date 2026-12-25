#!/bin/bash
# all his moves in parallel groups; "bash moves.sh A,B" makes only those again
cd "$(dirname "$0")"; W=${1:-}; if [ -z "$W" ]; then rm -f moves_*.npz moves_*.json; G="Stand,Talk,Wave,Point ArmsFolded,ThumbsUp,No,Paper Cup,Drink,Drill Phone,PickUp,CarryBox Walk,WalkFast,WalkCup,Jog,Run,Sneak SitDown,Sit,SitTalk,StandUp Drive,Push,Dance,Throw Kneel,Fall,GetUp,Jump"; P=; else G=${W//,/ }; P=z; fi
i=0; for g in $G; do i=$((i+1)); (PART=$P$i MOVES=$g bash run.sh ../build/s5_moves s4.blend | cut -c1-260) & done; wait
if [ -n "$W" ]; then python - "$W" <<'P'
import numpy as np,json,glob,os,sys
new=set(sys.argv[1].split(','))
for f in glob.glob('moves_[0-9]*.npz'):
    z=np.load(f); d={k:z[k] for k in z.files if k.split('|')[0] not in new}; j=json.load(open(f[:-3]+'json')); [j[a].pop(n,None) for a in ('rep','meta') for n in new]
    if len(d)<len(z.files): z.close(); np.savez_compressed(f,**d); json.dump(j,open(f[:-3]+'json','w'))
for i,f in enumerate(sorted(glob.glob('moves_z*.npz'))): k=100+max([int(q[6:-4]) for q in glob.glob('moves_[0-9]*.npz')])%100+1; os.replace(f,f'moves_{k}.npz'); os.replace(f[:-3]+'json',f'moves_{k}.json')
P
fi
