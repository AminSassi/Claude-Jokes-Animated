import json,sys
from PIL import Image,ImageDraw
L=json.load(open('library/people.json')); S=sys.argv[1]
for w in('man','woman'):
    f=[w]+[p['f'] for p in L if p['who']==w]; c=17 if w=='man' else 13; W,H=(112,149) if w=='man' else (140,187); I=Image.new('RGB',(c*W,-(-len(f)//c)*H),'white'); d=ImageDraw.Draw(I)
    for i,n in enumerate(f): x,y=i%c*W,i//c*H; I.paste(Image.open(f'library/people/{n}.jpg').resize((W-2,H-2)),(x,y)); d.text((x+2,y+1),n,fill='black')
    I.save(S+f'/pp_{w}.jpg',quality=90)
