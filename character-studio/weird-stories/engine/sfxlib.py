"""builds audio/sfx/<name>.wav (48k mono, silence trimmed, peak 0.7) from the owner's library and from maths"""
import os,subprocess,numpy as np,soundfile as sf,glob
FF='C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe'; O='D:/Work/Weird Stories/audio/sfx/'; os.makedirs(O,exist_ok=True); SR=48000
A='C:/Users/ma267/Documents/Editing Assets/SFX/'; C=A+'Caricatura/'; P='C:/Users/ma267/threejs-film/audio/professor/sfx/'; B='D:/Work/Randoms/Prem&AE Presets/Templates/relhy pack/Gaming Sound Effects/'; M='D:/Work/Randoms/Prem&AE Presets/Templates/relhy pack/Background Music/'; U='D:/Work/Randoms/Prem&AE Presets/Templates/Free UI Click Sound Effects Pack/AUDIO/'
L={ # name:(file,start,length)
'whoosh':(A+'Whooshs/Smooth Woosh.wav',0,1),'whoosh2':(A+'Whooshs/Swoosh (3).wav',0,1),'whoosh3':(A+'Whooshs/Swoosh (5).wav',0,1),'slice':(A+'Whooshs/Slice Woosh.wav',0,1),'pop':(A+'Pops/Pop Clean.wav',0,.6),'pop2':(A+'Pops/Pop Standar (3).wav',0,.6),'pop3':(A+'Pops/Pop Standar (6).wav',0,.6),
'boing':(C+'Boing/Boing Sound Effect 1.wav',0,1.4),'boing2':(C+'Boing/Boing Sound Effect 4.wav',0,1.4),'bonk':(C+'Cartoon Sound Effects - Hit - Flat Bonk.mp3',0,1),'tiptoe':(C+'Tiptoeing.mp3',0,2.2),'slurp':(C+'Slurp.mp3',0,1.4),'smack':(C+'Smack.mp3',0,.7),'drop':(C+'Water droplet.mp3',0,.8),'wobble':(C+'Wobble.mp3',0,1.5),'xylo':(C+'Xylophone.mp3',0,1.6),'gliss':(C+'Violin Glissando.mp3',0,1.6),'chew':(C+'Bite Down or Chewing.mp3',0,1.6),'cuckoo':(C+'Cuckoo - 1.mp3',0,1.5),'noseblow':(C+'Nose blow.mp3',0,1.4),'tick':(C+'Clock ticking.mp3',0,4),
'kiss':(B+'Kiss.mp3',0,.9),'fart':(A+'Fail Mierda/FART.mp3',0,1.2),'fart2':(B+'FART #2.mp3',0,1.4),'fart3':(A+'Fail Mierda/Fart sound effect.mp3',0,1.5),'fartrev':(B+'Reverb Fart - Sound Effect (HD) ( 160kbps ).mp3',0,3),'crickets':(P+'crickets.mp3',0,3),'scratch':(P+'record_scratch.mp3',0,1.2),'rimshot':(P+'rimshot.mp3',0,1.6),'dun':(P+'sting_dun.mp3',0,2.2),'dundundun':(B+'DUN DUN DUNNN.mp3',0,3.5),'laugh':(P+'audience_laugh.wav',0,4),'fall':(P+'body_fall.mp3',0,1),'book':(P+'book_down.mp3',0,.8),'chair':(P+'chair_scrape.mp3',0,1.2),'bell':(P+'church_bell.mp3',0,3.5),'weddingbells':(P+'wedding_bells.mp3',0,4),'cork':(P+'cork_pop.mp3',0,.8),'door':(P+'door_open_close.mp3',0,1.6),'doorclose':(P+'door_close.mp3',0,1),'creak':(P+'door_open_creak.mp3',0,2),'slam':(P+'door_slam_open.mp3',0,1.2),'paper':(P+'paper_grab.mp3',0,.8),'paper2':(P+'paper_rustle.mp3',0,1.2),'money':(P+'paper_money.mp3',0,1.4),'steps':(P+'steps_tile.mp3',0,2.2),'table':(P+'table_hit.mp3',0,.7),
'ding':(A+'Ding/Sound 1.wav',0,1.5),'ding2':(A+'Ding/Sound 4.wav',0,1.5),'tada':(B+'TADAAH - Gaming Sound Effect (HD) ( 160kbps ).mp3',0,2.5),'trombone':(B+'Sad Trombone - Gaming Sound Effect (HD) ( 160kbps ).mp3',0,3.5),'buzzer':(B+'Buzzer Wrong Answer - Gaming Sound Effect (HD) ( 160kbps ).mp3',0,1.2),'cheer':(A+'Aplausos/applause_cheer_1.wav',0,4),'cheer2':(A+'Aplausos/applause_cheer_3.wav',0,4),'clap':(A+'Aplausos/Aplausos 2.wav',0,4),'awww':(A+'Awwww/AWW.mp3',0,2.5),'cash':(A+'Dinero Monedas/Cash Register 2.wav',0,1.6),'horn':(A+'Auto y bus/CAR HORN.mp3',0,1.2),'rooster':(A+'Animales/2. Gallo.mp3',0,2.5),'jaildoor':(A+'Puerta Celda/Puerta Carcel Cerrada (1).wav',0,2.5),'glass':(A+'Vidrio/Glass break 09, dropped.wav',0,1.8),'glass2':(A+'Vidrio/Glass break 05, short, dull.wav',0,1),'knock':(A+'Tocando Puerta/Tripple Knock 01.wav',0,1.2),'drumroll':(A+'Tambores/DRUM ROLL.mp3',0,4),'heart':(A+'Corazon/Heartbeat.wav',0,4),'heartslow':(A+'Corazon/Heartbeat slow.wav',0,5),'punch':(A+'Golpe/PUNCH.mp3',0,.7),'punch3':(A+'Golpe/PUNCH #3.mp3',0,.7),'boom':(A+'Cinematica (Boom, Impact, Etc...)/Cinematic Boom Soft.wav',0,3),'impact':(A+'Cinematica (Boom, Impact, Etc...)/Impact Clean.mp3',0,2),'chime':(A+'Idea/Chime Light.mp3',0,2),'idea':(A+'Alertas, Error, Acertado/DING (IDEA).mp3',0,1.5),'harp':(A+'Whooshs/Arpa sueño (Efecto de Sonido) Dream harp Sound Effect.mp3',0,3),'camera':(A+'Camara/Camera Shutter 1.mp3',0,.8),'rewind':(A+'Dj/Rewind 01.wav',0,1.2),'heaven':(B+'Heavenly Music - Gaming Sound Effect (HD) ( 160kbps ).mp3',0,5),'spin':(B+'CARTOON SPIN.mp3',0,1.2),'slip':(B+'Cartoon Slip - Gaming Sound Effect (HD) ( 160kbps ).mp3',0,1.5),'glug':(B+'Drinking Sound Effect.mp3',0,2),'eat':(B+'EAT OR MUNCH.mp3',0,1.5),'splat':(B+'Splat - Gaming Sound Effect (HD) ( 160kbps ).mp3',0,1),'suspense':(B+'SUSPENSE #1.mp3',0,4),'wolfwhistle':(C+'Altitude whistles.mp3',0,2),'scream':(A+'Sustos/Wilhelm Asustado.mp3',0,1.4),'manscream':(B+'Male Scream.mp3',0,2),'crying':(B+'Crying.mp3',0,3),'crash':(A+'Vidrio/Crash with glass.wav',0,2),'alarm':(A+'Alertas, Error, Acertado/_ Alarm 1.wav',0,2.5),'typing':(A+'Computadora/ES_Keyboard Typing - SFX Producer.mp3',0,2.5),'thunder':(A+'Ambiente/Ambiente (10) Trueno.mp3',0,5),
'a_crowd':(A+'Ambiente/Ambiente (16) Personas Hablando.mp3',2,40),'a_sea':(A+'Ambiente/Ambiente (6) Mar con aves.mp3',2,40),'a_nature':(A+'Ambiente/Ambiente (3) Naturaleza.mp3',2,40),'a_night':(A+'Ambiente/ambiente (1) Luciernagas .mp3',2,40),'a_wind':(A+'Ambiente/Ambiente (17) Viento Fuerte.mp3',2,40),'a_rain':(A+'Ambiente/Ambiente (14) Autos En lluvia.mp3',2,40),'a_cafe':(A+'Ambiente/Cafeteria.mp3',2,40),'a_street':(A+'Ambiente/Ambiente (2) Carros Pasando.mp3',2,40),'a_stadium':(A+'Ambiente/Estadio (1).wav',1,40),'a_clinic':(A+'Ambiente/Clinica.mp3',2,40),'a_airport':(A+'Ambiente/Areopuerto.mp3',2,40),
'm_monkeys':(M+'Monkeys Spinning Monkeys (Kevin MacLeod) - Gaming Background Music (HD) ( 160kbps ).mp3',0,125),'m_pizz':(M+'Divertissement Pizzicato (Kevin Macleod) - Background Music (HD) ( 160kbps ).mp3',0,125),'m_sneaky':(M+'Sneaky Snitch (Kevin MacLeod) - Gaming Background Music (HD) ( 160kbps ).mp3',0,125),'m_invest':(M+'Investigations (Kevin MacLeod) - Gaming Background Music (HD) ( 160kbps ).mp3',0,125),'m_duck':(M+'Fluffing a Duck - Vanoss Gaming Background Music (HD) ( 160kbps ).mp3',0,125),'m_marty':(M+'Marty Gots a Plan (Kevin McLeod) - Vanoss Gaming Background Music (HD) ( 160kbps ).mp3',0,125),'m_weasel':(M+'Scheming Weasel Faster (Kevin Macleod) - Vanoss Gaming Background Music (HD) ( 160kbps ).mp3',0,125),'m_hitman':(M+'Hitman (Kevin McLeod) - Vanoss Gaming Background Music (HD) ( 160kbps ).mp3',0,125)}
def save(n,a,pk=.7):
    a=a/max(np.abs(a).max(),1e-6)*pk; k=min(len(a)//3,int(.03*SR)); a[-k:]*=np.linspace(1,0,k); sf.write(O+n+'.wav',a.astype(np.float32),SR)
def lib():
    bad=[]
    for n,(f,s,l) in L.items():
        if not os.path.exists(f): bad.append(n); continue
        r=subprocess.run([FF,'-v','error','-ss',str(s),'-i',f,'-t',str(l+3),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True); a=np.frombuffer(r.stdout,np.float32).copy()
        if len(a)<500: bad.append(n+' empty'); continue
        th=.04*np.abs(a).max(); i=np.argmax(np.abs(a)>th) if n[1]!='_' else 0; a=a[max(0,i-200):][:int(l*SR)]; save(n,a)
    print('missing',bad)
rng=np.random.default_rng(4); T=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi): F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); F*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4); return np.fft.irfft(F,len(x))
def synth():
    # snore: noisy, pulsed breath in, whistle breath out
    def snore(f0=38,d=1.5,seed=0):
        r=np.random.default_rng(seed); t=T(d); e=np.sin(np.pi*np.clip(t/(d*.55),0,1))**.8; ph=2*np.pi*np.cumsum(f0*(1+.12*np.sin(5*t)+.05*r.standard_normal(len(t)).cumsum()/900))/SR; pulse=np.maximum(0,np.sin(ph))**5; a=bp(r.standard_normal(len(t)),90,900)*pulse*e*3+np.sin(ph*2)*pulse*e*.5; o=np.where(t>d*.6,np.sin(np.pi*np.clip((t-d*.6)/(d*.38),0,1)),0); return a+bp(r.standard_normal(len(t)),700,2600)*o*.35
    save('snore',snore()); save('snore2',snore(30,1.9,3)); save('snoreloop',np.concatenate([snore(38,1.6,1),snore(34,1.7,2),snore(40,1.5,5)]))
    def didg(d,f=66,rough=0,seed=1):
        r=np.random.default_rng(seed); t=T(d); w=f*(1+.012*np.sin(2*np.pi*4.2*t)+rough*np.sin(2*np.pi*1.3*t)+rough*.6*np.sin(2*np.pi*3.1*t)); ph=2*np.pi*np.cumsum(w)/SR; a=sum(np.sin(ph*k)*g for k,g in ((1,1),(2,.55),(3,.5),(4,.28),(5,.3),(6,.16),(7,.18),(9,.1),(11,.07))); wah=.6+.4*np.sin(2*np.pi*1.6*t); b=bp(a,350,1500)*wah*1.3+bp(a,40,330)+bp(r.standard_normal(len(t)),200,1200)*.12; e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.25); return b*e
    save('didg',didg(3.2)); save('didglong',didg(8.5,62)); save('didgbad',didg(2.6,71,.16,7))
    def buzz(d,f=190): t=T(d); w=f*(1+.05*np.sin(2*np.pi*3*t)+.03*np.sin(2*np.pi*7.3*t)); ph=np.cumsum(w)/SR; return bp(2*(ph%1)-1,150,3500)*(.6+.4*np.sin(2*np.pi*.9*t))
    save('flybuzz',buzz(4)); save('flyshort',buzz(1.2,210))
    t=T(6); save('shower',bp(rng.standard_normal(len(t)),900,8000)); t=T(1.6); save('pee',bp(rng.standard_normal(len(t)),900,4200)*(.7+.3*np.sin(2*np.pi*11*t))*np.minimum(1,t/.1)*np.minimum(1,(1.6-t)/.3))
    t=T(20); save('planehum',bp(rng.standard_normal(len(t)),40,420)+.15*np.sin(2*np.pi*98*t)); t=T(20); save('room',bp(rng.standard_normal(len(t)),60,500)); t=T(2.2); save('gong',sum(np.sin(2*np.pi*110*k*t)*np.exp(-t*(1+.5*i))*.8**i for i,k in enumerate((1,1.52,2.08,2.73,3.6))))
    def note(f,d=.5,dec=7): t=T(d); return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(2*np.pi*3.93*f*t))*np.exp(-t*dec)*np.minimum(1,t/.003)
    def seq(ns,d): o=np.zeros(int((len(ns)*d+.8)*SR)); [o.__setitem__(slice(int(i*d*SR),int(i*d*SR)+len(note(f))),o[int(i*d*SR):int(i*d*SR)+len(note(f))]+note(f)) for i,f in enumerate(ns) if f]; return o
    save('win',seq([523,659,784,1047],.085)); save('lose',seq([392,370,349,330],.17)); save('plink',note(880,.5)); save('plink2',note(660,.5))
    # penguin: braying honk ; chicken cluck ; soft skitter ; toy squeak
    def honk(d=.7,f=330): t=T(d); w=f*(1+.25*np.sin(np.pi*t/d)); ph=np.cumsum(w)/SR; return bp(2*(ph%1)-1,500,3800)*(.55+.45*np.sin(2*np.pi*38*t))*np.sin(np.pi*t/d)**.5
    save('honk',np.concatenate([honk(.28,300),np.zeros(2000),honk(.7,360)])); save('honk2',honk(.4,420)); save('honksing',np.concatenate([honk(.5,280),honk(.5,350),honk(.9,310)]))
    def cluck(f=720): t=T(.12); w=f*(1+.6*np.exp(-t*30)); return bp(2*((np.cumsum(w)/SR)%1)-1,600,4000)*np.exp(-t*28)
    save('cluck',np.concatenate([cluck(),np.zeros(5000),cluck(690),np.zeros(6500),cluck(940)])); save('clucks',np.concatenate([np.concatenate([cluck(600+200*rng.random()),np.zeros(int(2500+7000*rng.random()))]) for _ in range(14)]))
    o=np.zeros(int(2.4*SR)); 
    for i in range(130): k=int(rng.random()*2.3*SR); t=T(.006); o[k:k+len(t)]+=bp(rng.standard_normal(len(t)),2500,9000)*np.hanning(len(t))*rng.random()
    save('skitter',o)
    t=T(3.0); save('machinerain',bp(rng.standard_normal(len(t)),300,6000)); t=T(.35); save('thud',np.sin(2*np.pi*(95-120*t)*t)*np.exp(-t*14)+bp(rng.standard_normal(len(t)),80,500)*np.exp(-t*30)*.6); t=T(.12); save('step',bp(rng.standard_normal(len(t)),150,1400)*np.exp(-t*45)); save('click',bp(rng.standard_normal(2400),1500,7000)*np.exp(-np.arange(2400)/260))
    # club beat 124 bpm for the dancers, 8 s ; smooth jazz-ish loop 8 s
    b=60/124; o=np.zeros(int(b*32*SR)+SR); 
    for i in range(32):
        k=int(i*b*SR); t=T(.32); o[k:k+len(t)]+=np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*22))/3))*np.exp(-t*9)*1.0; k2=k+int(b/2*SR); h=T(.07); o[k2:k2+len(h)]+=bp(rng.standard_normal(len(h)),6000,14000)*np.exp(-h*55)*.25
        for q in range(4): kk=k+int(q*b/4*SR); f=[55,55,65.4,49][i//8]*(2 if q%2 else 1); t=T(b/4*.9); o[kk:kk+len(t)]+=bp(2*((f*t)%1)-1,50,700)*np.exp(-t*8)*.28
        if i%2: h=T(.16); o[k:k+len(h)]+=bp(rng.standard_normal(len(h)),900,6000)*np.exp(-h*22)*.35
        if i%4==0:
            for f in ([220,261.6,329.6],[196,246.9,293.7])[(i//8)%2]: t=T(b*1.5); o[k:k+len(t)]+=bp(2*((f*t)%1)-1,200,2400)*np.exp(-t*3.2)*.09
    save('club',o[:int(b*32*SR)])
    ch=[[130.8,261.6,329.6,392,493.9],[110,220,261.6,329.6,392],[146.8,220,261.6,349.2,440],[98,246.9,293.7,349.2,440]]; b=60/96; o=np.zeros(int(b*32*SR)+2*SR)
    for bar in range(8):
        c=ch[bar%4]; k=int(bar*4*b*SR)
        for q in range(4): kk=k+int(q*b*SR); f=c[0]*[1,1.25,1.5,1.25][q]; t=T(b*.95); o[kk:kk+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-t*4)*.5
        for f in c[1:]: t=T(b*3); o[k:k+len(t)]+=(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*1.6)*.12
        for q in (0,1,1.66,2,3,3.66): kk=k+int(q*b*SR); h=T(.1); o[kk:kk+len(h)]+=bp(rng.standard_normal(len(h)),5000,12000)*np.exp(-h*32)*.12
    save('jazz',o[:int(b*32*SR)])
lib(); synth(); print(len(glob.glob(O+'*.wav')),'sounds')
