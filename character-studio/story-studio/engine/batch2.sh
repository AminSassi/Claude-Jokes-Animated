#!/bin/bash
# batch2.sh NN NN ... : renders one after another; sound, final encode and look sheets run alongside the next render
for i in "$@"; do node engine/drive.mjs render $i 2 > rv/$i.render.log 2>&1 || { echo "$i RENDER FAILED $(tail -c 300 rv/$i.render.log)"; continue; }
( python engine/mix.py $i > rv/$i.mix.log 2>&1 && python engine/look.py $i > /dev/null 2>&1; echo "$i $? $(tail -1 rv/$i.mix.log)" ) & done; wait
