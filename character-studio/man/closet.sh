#!/bin/bash
# the whole closet: cut, bake, paint, export. bash closet.sh <blend with the bare body>
t(){ echo "[$SECONDS s] $1"; }
bash ../woman/run.sh wardrobe $1 | grep -E "Error|line [0-9]"; t cut
n=($(python -c "import re,sys;s=open('${W:-wardrobe.py}',encoding='utf-8').read();print(' '.join(sorted(set(re.findall(r'\b((?:Top|Bottom|Shoes)_[A-Z][a-z]+)=lambda',s)))))")); a=(); for i in "${!n[@]}"; do k=$((i%3)); a[$k]="${a[$k]:+${a[$k]},}${n[$i]}"; done
rm -f closet/*.npz; for g in "${a[@]}"; do (ONLY=$g bash ../woman/run.sh closet_maps wardrobe.blend | grep -E "Error|line [0-9]" | grep -v HIPEW) & done; wait; t maps
python closet_paint.py | tail -2; bash ../woman/run.sh closet_export wardrobe.blend | grep -E "closet MB|Error|line [0-9]" | grep -v HIPEW; t done
