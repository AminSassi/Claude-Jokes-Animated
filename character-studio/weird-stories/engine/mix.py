"""mix.py ID : voice + effects + ambience + quiet music -> renders/ID.wav, then muxes the final mp4"""
import sys,json,os,subprocess,numpy as np,soundfile as sf
R='D:/Work/Weird Stories/'; FF='C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe'; SR=48000; i=sys.argv[1]
q=json.load(open(R+f'stories/{i}.cues.json')); tl=json.load(open(R+f'stories/{i}.tl.json',encoding='utf8')); N=int(round(q['dur']*SR)); C={}
def snd(n):
    if n not in C: C[n]=sf.read(R+f'audio/sfx/{n}.wav',dtype='float32')[0] if os.path.exists(R+f'audio/sfx/{n}.wav') else None
    if C[n] is None: raise SystemExit('missing sound '+n)
    return C[n]
def add(o,a,t,g):
    k=int(t*SR); a=a[max(0,-k):]; k=max(0,k); a=a[:max(0,N-k)]; o[k:k+len(a)]+=a*g
vo=sf.read(R+f'audio/{i}/vo.wav',dtype='float32')[0]; vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
fx=np.zeros(N,np.float32); amb=np.zeros(N,np.float32); mu=np.zeros(N,np.float32)
rms=lambda a:max(np.sqrt((a**2).mean()),1e-4)
for s in q['shots']:
    for e in s['sfx']:
        n,g=e[0],e[1]; off=e[2] if len(e)>2 else 0; a=snd(n)
        if n in('jazz','club','heaven','a_crowd','a_clinic','shower','snoreloop','room','planehum') or n.startswith('a_'): # keeps playing only as long as its shot
            L=int((s['b']-s['a']-off)*SR); a=np.tile(a,L//len(a)+1)[:L].copy(); f=min(2400,L//2); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
        add(fx,a,s['a']+off,g*.55)
# ambience: one bed per set, crossfaded at cuts
k=0; S=q['shots']
while k<len(S):
    j=k; nm=lambda s:s.get('amb') or q['amb'].get(s['set']) or 'room'
    while j+1<len(S) and nm(S[j+1])==nm(S[k]): j+=1
    a=snd(nm(S[k])); L=int((S[j]['b']-S[k]['a'])*SR); a=np.tile(a,L//len(a)+1)[:L]; lv=.0035 if nm(S[k])=='room' else .009; a=a/rms(a)*lv; f=min(3000,L//2); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f); add(amb,a,S[k]['a'],1); k=j+1
def tm(x):
    if isinstance(x,(int,float)): return tl['lines'][int(x)]['t'] if x<len(tl['lines']) else q['dur']
    p=str(x).split('+'); w=p[0].split(':'); L=tl['lines'][int(w[0])]; t=L['t']
    if len(w)>1: k,_,n=w[1].partition('#'); t=[y[1] for y in L['words'] if y[0].lower().strip('.,!?\'"').startswith(k.lower())][int(n or 1)-1]
    return t+(float(p[1]) if len(p)>1 else 0)
for a0,b0,n in q['music']:
    A,B=tm(a0),tm(b0); L=int((B-A)*SR); a=snd(n)[:L].copy(); a=np.tile(a,L//max(1,len(a))+1)[:L]; a=a/rms(a)*.02; f=min(int(.35*SR),L//3); a[:f]*=np.linspace(0,1,f); g=min(1600,L//3); a[-g:]*=np.linspace(1,0,g); add(mu,a,A,1)
e=np.convolve(np.abs(vo[::48]),np.ones(180)/180,'same'); e=np.interp(np.arange(N),np.arange(len(e))*48,e); duck=1-.55*np.clip(e/.05,0,1)
m=vo*1.0+fx*(1-.35*np.clip(e/.05,0,1))+amb+mu*duck; sf.write(R+f'renders/tmp/{i}_pre.wav',m,SR,subtype='FLOAT')
f1='loudnorm=I=-14.5:TP=-1.5:LRA=9'; r=subprocess.run([FF,'-hide_banner','-i',R+f'renders/tmp/{i}_pre.wav','-af',f1+':print_format=json','-f','null','-'],capture_output=True,text=True).stderr; J=json.loads(r[r.rindex('{'):r.rindex('}')+1])
gain=-14.5-float(J['input_i']); y=m*10**(gain/20); pk=.80; y=np.where(np.abs(y)>.55,np.sign(y)*(.55+(pk-.55)*np.tanh((np.abs(y)-.55)/(pk-.55))),y); sf.write(R+f'renders/{i}.wav',y.astype(np.float32),SR,subtype='PCM_24')
v=R+f'renders/tmp/{i}.mp4'
if os.path.exists(v):
    n=1
    while os.path.exists(R+f'renders/{i}_v{n}.mp4'): n+=1
    o=R+f'renders/{i}_v{n}.mp4'; subprocess.run([FF,'-y','-v','error','-i',v,'-i',R+f'renders/{i}.wav','-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p','-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','20','-b:v','0','-maxrate','40M','-bufsize','60M','-profile:v','high','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-t',f"{q['dur']:.4f}",o],check=True)
    r=subprocess.run([FF,'-hide_banner','-vn','-i',o,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; z=r[r.rindex('Summary'):]; g=lambda k:z.split(k)[1].split()[0]
    c=subprocess.run([FF.replace('ffmpeg.exe','ffprobe.exe'),'-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets,width,height,avg_frame_rate','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip()
    er=subprocess.run([FF,'-v','error','-i',o,'-f','null','-'],capture_output=True,text=True).stderr.strip(); print(o,'| loudness',g('I:'),'LUFS, peak',g('Peak:'),'dB | video',c,'expected',round(q['dur']*30),'| decode','clean' if not er else er[:200],'|',round(os.path.getsize(o)/1e6),'MB')
