import json,glob,sys
A={}
for d in ('../build','.'):
    r={}
    for f in glob.glob(d+'/moves_*.json'): r.update(json.load(open(f))['rep'])
    A[d]=r
print(len(A['.']),'moves; missing',set(A['../build'])-set(A['.']))
print(f"{'move':11}{'prop in':>14}{'hand in':>14}{'shoe-floor':>14}{'seam':>10}   (man/her, mm)")
for n in sorted(A['.']):
    a,b=A['../build'].get(n,{}),A['.'][n]; q=lambda k:f"{a.get(k,'?')}/{b[k]}"
    fl='  <--' if b['prop_in_mm']>2.5 or b['hand_after_mm']>4 or abs(b['shoe_floor_mm'])>3 else ''
    print(f"{n:11}{q('prop_in_mm'):>14}{q('hand_after_mm'):>14}{q('shoe_floor_mm'):>14}{b['seam']:>10}{fl}")
