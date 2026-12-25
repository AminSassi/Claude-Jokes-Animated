# no unpainted background: every empty texel copies its nearest painted one, so far views never bleed a line along the joins
import sys,numpy as np; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt
t=sys.argv[1]; rd=lambda q:np.array(Image.open(f'tex/{t}_{q}.png').convert('RGB')); c=rd('Color'); m=c.max(2)<3; assert .02<m.mean()<.9,(t,'painted wrongly',m.mean()); print(t,'empty',round(m.mean(),3)); q=edt(m,return_distances=False,return_indices=True)
for n,a in (('Color',c),('Normal',rd('Normal'))): Image.fromarray(a[q[0],q[1]]).save(f'tex/{t}_{n}.png',compress_level=3)
r=rd('Rough'); m=r.max(2)<3; q=edt(m,return_distances=False,return_indices=True); Image.fromarray(r[q[0],q[1]]).save(f'tex/{t}_Rough.png')
