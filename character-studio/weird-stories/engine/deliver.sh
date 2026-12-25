#!/bin/bash
# deliver.sh NN : newest render of a story to the Desktop under its title, checked byte for byte
cd "/d/Work/Weird Stories"; for i in "$@"; do f=$(ls -t renders/${i}_v*.mp4 | head -1); t=$(grep "^=$i " stories/scripts.txt | sed 's/.*| //' | tr -d '\r'); o="/c/Users/ma267/Desktop/$i - $t.mp4"; cp "$f" "$o" && cmp "$f" "$o" && echo "$f -> $o"; done
