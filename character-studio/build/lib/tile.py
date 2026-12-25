import sys,glob,os
from PIL import Image,ImageDraw
out,cols,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); fs=sys.argv[5:]
S=Image.new('RGB',(cols*w,-(-len(fs)//cols)*h),'#888'); d=ImageDraw.Draw(S)
for i,f in enumerate(fs): x,y=i%cols*w,i//cols*h; S.paste(Image.open(f).convert('RGB').resize((w,h)),(x,y)); d.rectangle((x,y,x+92,y+13),fill='black'); d.text((x+3,y+1),os.path.basename(f)[:-4].lstrip('r'),fill='white')
S.save(out,quality=88)
