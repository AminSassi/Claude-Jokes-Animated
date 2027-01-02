# transcribe the spoken-alone takes with word times -> vNN/s/x.json
import json,glob,os,sys
from concurrent.futures import ThreadPoolExecutor as P
from faster_whisper import WhisperModel
m=WhisperModel("small.en",device="cpu",compute_type="int8",cpu_threads=3,num_workers=4)
for D in sys.argv[1:]:
    C=f"v{D}/s/x.json";X=json.load(open(C)) if os.path.exists(C) else {}
    def go(p):
        try:return os.path.basename(p)[:-4],[[x.word.strip(),round(float(x.start),2),round(float(x.end),2)] for q in m.transcribe(p,word_timestamps=True,beam_size=3)[0] for x in q.words]
        except Exception as e:return os.path.basename(p)[:-4],None
    L=[p for p in glob.glob(f"v{D}/s/*.wav") if os.path.basename(p)[:-4] not in X]
    with P(4) as ex:
        for k,w in ex.map(go,L):
            if w is not None:X[k]=w
    json.dump(X,open(C,"w"));print(D,len(X),flush=True)
