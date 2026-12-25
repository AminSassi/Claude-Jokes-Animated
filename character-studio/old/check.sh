#!/bin/bash
# every check on him, side by side: own clothes, three outfits, mouth. bash check.sh [moves]
cd "$(dirname "$0")"; M=${1:+--moves $1}; a="python ../build/contact_audit.py test.glb"
(cd ../build; python fit.py ../old/closet.glb ../old/test.glb man ../old/closet_fit.glb > ../old/fit.txt 2>&1)
($a $M > c0.txt 2>&1) & (cd ../build; python mouth.py ../old/test.glb > ../old/c4.txt 2>&1) & wait
($a --closet closet_fit.glb --wear Top_Jumper,Bottom_Suit,Shoes_Sneakers $M > c1.txt 2>&1) & ($a --closet closet_fit.glb --wear Top_Tee,Bottom_Suit,Shoes_Boots,Skin_Arms $M > c2.txt 2>&1) & ($a --closet closet_fit.glb --wear Top_Turtleneck,Bottom_Jeans,Shoes_Sneakers $M > c3.txt 2>&1) & wait
for i in 0 1 2 3; do echo "== outfit $i"; grep -v "^pass\|^$" c$i.txt | head -30; done; echo "== mouth"; tail -3 c4.txt; tail -2 fit.txt; echo "[$SECONDS s]"
