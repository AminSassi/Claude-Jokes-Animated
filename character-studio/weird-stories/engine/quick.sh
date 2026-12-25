#!/bin/bash
# quick.sh NN shot,shot,... : one photo per shot, one page -> check/qNN_0.jpg
export NOHOLD=1 ONE=1 MAXS=${MAXS:-110}; i=$1; node engine/drive.mjs shots $i check/q$i $2 > check/q$i.log 2>&1 && python engine/tile.py check/q$i check/q$i ${3:-9}; tail -c 300 check/q$i.log
