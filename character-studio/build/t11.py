# close-ups of eyes and mouth
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
out=sys.argv[-1]
def setk(**v):
    for n in ('Body','Brows','Lashes','Teeth','Tongue'):
        for kb in bpy.data.objects[n].data.shape_keys.key_blocks[1:]: kb.value=v.get(kb.name,0)
c=studio((520,400),16)
for i,(v,p,t,l) in enumerate([(dict(),(0,-1.0,1.64),(0,-.1,1.64),260),(dict(blinkL=1,blinkR=1),(0,-1.0,1.64),(0,-.1,1.64),260),(dict(blinkL=.5,blinkR=.5,lidArcL=1,lidArcR=1),(.3,-.9,1.62),(0,-.1,1.64),260),(dict(jawOpen=1),(0,-1.0,1.57),(0,-.1,1.565),260),(dict(jawOpen=1),(.4,-.9,1.57),(0,-.1,1.565),260),(dict(jawOpen=.55,smile=.7),(0,-1.0,1.57),(0,-.1,1.565),260),(dict(mouthO=1,jawOpen=.35),(0,-1.0,1.57),(0,-.1,1.565),260),(dict(),(0,-1.0,1.57),(0,-.1,1.565),260)]): setk(**v); shoot(c,p,t,f'{out}/fz_{i}.png',l)
