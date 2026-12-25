JOBS=10 python w5_hair.py | sort -k2 -n -r > hair_log.txt; echo "[$SECONDS s] hair"; head -9 hair_log.txt; sort -k4 -n -r hair_log.txt | head -5; python hang.py | head -14
python ../build/inject.py woman_test.glb | tail -1; python ../build/contact_audit.py woman_test.glb --json audit.json | grep -v "^pass\|^$"; echo "[$SECONDS s] audited"
