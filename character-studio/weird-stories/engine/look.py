# look.py NN n0 : contact sheets of the finished file, 1 frame each 1.4 s, + times
import subprocess,sys,glob,os
i=sys.argv[1]; f=sorted(glob.glob(f'renders/{i}_v*.mp4'),key=os.path.getmtime)[-1]; print(f)
subprocess.run(['C:/Users/ma267/tools/ffmpeg/bin/ffmpeg','-v','error','-y','-hwaccel','auto','-i',f,'-vf','fps=1/1.3,scale=236:-2,tile=12x3:padding=2','-q:v','3',f'check/look{i}_%d.jpg'])
