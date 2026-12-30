"""frames of both parts -> one film; the moon melts into the bald head while each fills the whole picture"""
import sys,subprocess,numpy as np; from PIL import Image
A,C,W,O=sys.argv[1:5]; F='C:/tools/ffmpeg/bin/ffmpeg.exe'
r=subprocess.run([F,'-hide_banner','-i',W,'-af','loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; import json; J=json.loads(r[r.rindex('{'):r.rindex('}')+1]); g=-14.5-float(J['input_i']); print('gain',g)
p=subprocess.Popen([F,'-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',W,'-af',f'volume={g}dB,alimiter=limit=0.80:level=false','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-shortest',O],stdin=subprocess.PIPE)
im=lambda d,f:np.asarray(Image.open(f'{d}/{f:04d}.png').convert('RGB')).astype(np.float32)
for f in range(1,283):
    k=min(1,max(0,(f-171)/8)); k=k*k*(3-2*k); x=im(A,f) if k==0 else im(C,f) if k==1 else im(A,f)*(1-k)+im(C,f)*k
    y,q=np.mgrid[0:1920,0:1080]; 
    if f==1: n=np.random.default_rng(2)
    x=x+n.normal(0,1.6,x.shape[:2])[...,None]; p.stdin.write(np.clip(x,0,255).astype(np.uint8).tobytes())
p.stdin.close(); print('exit',p.wait())
