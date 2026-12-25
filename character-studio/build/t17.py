import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from skin import *
out=sys.argv[-1]; t0=time.time(); skin(out,int(os.environ.get('RES','4096'))); brows(out); print('INFO x sec',round(time.time()-t0,1)); bpy.ops.wm.save_as_mainfile(filepath=out+'/s6s.blend',compress=True)
c=studio((900,900),24)
for i,(p,t,l) in enumerate([((.0,-1.0,1.62),(0,-.05,1.615),110),((.55,-.85,1.63),(0,-.06,1.60),200),((-.12,-.9,1.67),(-.03,-.1,1.655),300),((.62,-.35,.95),(.40,-.03,.83),130)]): shoot(c,p,t,f'{out}/sk_{i}.png',l)
