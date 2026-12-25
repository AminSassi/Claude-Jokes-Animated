#!/bin/bash
# whole woman from scratch; independent steps side by side
S="C:/Users/ma267/AppData/Local/Temp/claude/s/885726633797/scratchpad"; t(){ echo "[$SECONDS s] $1"; }
bash run.sh w1_shape ../build/s4.blend | grep -E "garment|Error|line"; t shape
(python mk_hair.py; bash run.sh w2_hair w1.blend) & bash run.sh ../build/s4_pose w1.blend | grep -E "deepest|sleeve|Error" | cut -c1-150 & bash run.sh ../build/collider w1c.blend & wait; mv s4.blend w4.blend; cp w4.blend w4m.blend; t pose
bash paint.sh | grep -E "mean|empty|Error" & (TIGHT=1 ADDK=1.3 SEED=6 SEC=6 TUCK=0 CLAV=18 bash run.sh ../build/fold w4.blend | grep -E "gaps|palm" | cut -c1-230) & wait; cp fold_6.npz fold.npz; t paint
bash moves.sh > moves.log & bash run.sh ../build/s6_export w4.blend | grep -E "Error|line|removed" & wait; python readmoves.py | grep -E "missing|<--|Phone|Kneel"; t moves
python w5_hair.py | sort -k2 -n -r | head -6; python ../build/inject.py woman_test.glb; t model
python ../build/contact_audit.py woman_test.glb --json audit.json; t audited
