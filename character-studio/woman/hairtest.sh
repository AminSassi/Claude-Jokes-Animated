#!/bin/bash
# hair again for some moves only, then the check on them: bash hairtest.sh Jump,Fall
cp pony.npz pony_all.npz; python w5_hair.py $1 | sort -k2 -n -r | head -4
python - <<'P'
import numpy as np
a=np.load('pony.npz'); b=np.load('pony_all.npz'); d={k:b[k] for k in b.files}; d.update({k:a[k] for k in a.files}); a.close(); np.savez_compressed('pony.npz',**d)
P
python ../build/inject.py woman_test.glb | tail -1; python ../build/contact_audit.py woman_test.glb --moves $1
