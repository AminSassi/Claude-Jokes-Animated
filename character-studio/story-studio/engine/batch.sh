#!/bin/bash
# batch.sh NN NN ... : render, mix and photograph finished films one after another
for i in "$@"; do node engine/drive.mjs render $i 2 > rv/$i.render.log 2>&1 && python engine/mix.py $i > rv/$i.mix.log 2>&1 && python engine/look.py $i > /dev/null 2>&1; echo "$i $? $(tail -1 rv/$i.mix.log)"; done
