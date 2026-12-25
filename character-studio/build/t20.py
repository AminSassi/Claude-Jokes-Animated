import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from detail import *
out=sys.argv[-1]
if os.environ.get('MAKE'): apply(out); bpy.ops.wm.save_as_mainfile(filepath=out+'/s6s.blend',compress=True)
[setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('Prop_')]
c=studio((900,900),24); V=[((.0,-1.0,1.62),(0,-.05,1.615),110),((.45,-.75,1.63),(0,-.08,1.62),200),((-.12,-.9,1.67),(-.03,-.1,1.655),300),((.35,-1.4,1.36),(.07,-.1,1.32),120),((.1,-1.0,1.36),(.06,-.12,1.30),190),((-.35,1.6,1.4),(0,0,1.33),75),((-.35,-1.3,1.02),(0,-.1,.99),100),((.5,-1.4,.35),(.2,0,.08),110)]
for i in map(int,os.environ.get('SHOT','0,1,2,3,4,5,6,7').split(',')): p,t,l=V[i]; shoot(c,p,t,f'{out}/dt_{i}.png',l)
