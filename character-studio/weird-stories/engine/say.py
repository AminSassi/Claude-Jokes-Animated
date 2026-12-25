"""say.py OUT.wav SEED "text" : one line with the narrator voice"""
import sys,uuid,io,urllib.request,urllib.error,time
def gen(t,seed=7,speed=1.0,prof='213b17a6'):
    f={'text':t,'language':'en','engine':'voxcpm2','profile_id':prof,'speed':speed,'seed':seed,'effect_preset':'raw'}
    b=uuid.uuid4().hex; d=b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k,v in f.items())+f'--{b}--\r\n'.encode()
    r=urllib.request.Request('http://127.0.0.1:3900/generate',d,{'Content-Type':'multipart/form-data; boundary='+b,'X-OmniVoice-Client-Id':'claude'})
    try: return urllib.request.urlopen(r,timeout=300).read()
    except urllib.error.HTTPError as e: raise RuntimeError(f'{e.code} {e.read()[:400]}')
if __name__=='__main__':
    t0=time.time(); w=gen(sys.argv[3],int(sys.argv[2])); open(sys.argv[1],'wb').write(w); print(len(w),round(time.time()-t0,1),'s')
