"""strip.py OUT.jpg COLS TOP BOTTOM pics... : crops the middle band of pictures (0..1) and lays them side by side"""
import sys; from PIL import Image
o,c,a,b,*f=sys.argv[1:]; c=int(c); I=[Image.open(x) for x in f]; I=[i.crop((0,int(i.height*float(a)),i.width,int(i.height*float(b)))) for i in I]; w,h=I[0].size; r=-(-len(I)//c); O=Image.new('RGB',(w*c,h*r))
for k,i in enumerate(I): O.paste(i,(k%c*w,k//c*h))
O.thumbnail((2000,2000)); O.save(o,quality=90); print(O.size)
