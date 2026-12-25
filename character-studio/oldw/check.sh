#!/bin/bash
# every check on him, side by side: own clothes, three outfits, mouth. bash check.sh [moves]
cd "$(dirname "$0")"; M=${1:+--moves $1}; a="python ../build/contact_audit.py test.glb"
(cd ../build; TUCKED=1 python fit.py ../oldw/closet.glb ../oldw/test.glb woman ../oldw/closet_fit.glb > ../oldw/fit.txt 2>&1)
($a $M > c0.txt 2>&1) & (cd ../build; python mouth.py ../oldw/test.glb > ../oldw/c4.txt 2>&1) & wait
($a --closet closet_fit.glb --wear Top_Blouse,Bottom_Wide,Shoes_Flats $M > c1.txt 2>&1) & ($a --closet closet_fit.glb --wear Top_Tee,Bottom_Crop,Shoes_Boots,Skin_Arms $M > c2.txt 2>&1) & ($a --closet closet_fit.glb --wear Top_Jumper,Bottom_Jeans,Shoes_Sneakers $M > c3.txt 2>&1) & wait
for i in 0 1 2 3; do echo "== outfit $i"; grep -v "^pass\|^$" c$i.txt | head -30; done; echo "== mouth"; tail -3 c4.txt; tail -2 fit.txt; echo "[$SECONDS s]"
