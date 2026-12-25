#!/bin/bash
# run.sh s2_clothes s1.blend   -> runs one build stage headless
"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --disable-autoexec "$2" --python-expr "import sys; sys.path.insert(0, '../build'); import fullspeed" -P "$1.py" -- "$(cygpath -m "$PWD")" 2>&1 | grep -E "^INFO (Sh|Tr|bo|hold|grip|x)|Error|Traceback|line "
