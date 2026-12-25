# bash cc.sh who outfit [moves]: one outfit in the check
python ../build/contact_audit.py $1_test.glb --closet test_closet_$1.glb --wear $2 ${3:+--moves $3} | grep -v "^pass\|^$"
