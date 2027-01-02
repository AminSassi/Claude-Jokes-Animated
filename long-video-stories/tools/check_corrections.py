# python check_corrections.py MINUTE "VIDEO.mp4" OUT.jpg : every correction the owner ever gave for this minute, shown from the FINISHED video.
# Look at every picture and read its line before giving the minute to the owner. A new correction is added to CORRECTIONS.json first, then fixed.
import json,sys,subprocess,io,os;from PIL import Image,ImageDraw,ImageFont;from concurrent.futures import ThreadPoolExecutor as P
m,v,o=sys.argv[1:4];L=sorted(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"CORRECTIONS.json"),encoding="utf8"))[m])
g=lambda t:Image.open(io.BytesIO(subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",v,"-frames:v","1","-vf","scale=476:268","-f","image2pipe","-c:v","png","-"],capture_output=True).stdout))
with P(6) as x:I=list(x.map(lambda r:g(r[0]),L))
n=(len(L)+3)//4;S=Image.new("RGB",(1920,n*312),"#111");d=ImageDraw.Draw(S);f=ImageFont.truetype("arial.ttf",14)
for i,((t,s),im) in enumerate(zip(L,I)):
    x,y=i%4*480,i//4*312;S.paste(im,(x+2,y+2));w="";k=0
    for q in f"{t:.1f}s  {s}".split():
        if d.textlength(w+q,f)>466:d.text((x+5,y+272+k*18),w,"#ffe28a",f);w="";k+=1
        w+=q+" "
    d.text((x+5,y+272+k*18),w,"#ffe28a",f)
S.save(o);print("minute",m,len(L),"corrections")
