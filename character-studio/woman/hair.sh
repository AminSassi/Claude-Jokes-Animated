#!/bin/bash
# hair for every move, then put it all in the model, then the full contact check
t(){ echo "[$SECONDS s] $1"; }
python w5_hair.py | sort -k2 -n -r | head -8; t hair; python ../build/inject.py woman_test.glb; python ../build/contact_audit.py woman_test.glb --json audit.json | grep -A9 "FAIL\|clean"; t audited
