#!/bin/bash
# checks.sh "NN shots" "NN shots" ... : photo checks one after another (one page at a time)
for x in "$@"; do set -- $x; MAXS=${MAXS:-300} bash engine/quick.sh $1 $2 > /dev/null 2>&1; echo "$1 $? $(tail -c 200 check/q$1.log)"; done
