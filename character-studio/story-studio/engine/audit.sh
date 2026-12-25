#!/bin/bash
# audit.sh ID [every Nth frame] [shot,shot] : the strict check on a finished scene
cd "$(dirname "$0")/.." && node engine/drive.mjs dump $1 ${2:-1} $3 && python engine/scene_audit.py $1
