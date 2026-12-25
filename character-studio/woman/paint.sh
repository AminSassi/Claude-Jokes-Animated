#!/bin/bash
for t in FaceR FaceL HandR HandL; do (TILE=$t bash run.sh ../build/t19 w4.blend; python ../build/fill.py $t) & done
for o in Shirt Trousers; do (OBJ=$o bash run.sh ../build/cloth_a w4.blend; python her_cloth.py $o) & done
wait; echo painted
