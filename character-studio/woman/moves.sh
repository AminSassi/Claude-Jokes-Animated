#!/bin/bash
# all her moves, in parallel groups
rm -f moves_*.npz moves_*.json
i=0; for g in Stand,Talk,Wave,Point ArmsFolded,ThumbsUp,No,Paper Cup,Drink,Drill Phone,PickUp,CarryBox Walk,WalkFast,WalkCup,Jog,Run,Sneak SitDown,Sit,SitTalk,StandUp Drive,Push,Dance,Throw Kneel,Fall,GetUp,Jump; do i=$((i+1)); (PART=$i MOVES=$g bash run.sh ../build/s5_moves w4m.blend) & done; wait
