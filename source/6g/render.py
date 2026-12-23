import os,time,subprocess,sys,wave,math
from pathlib import Path
import film as f
import numpy as np
from PIL import Image
fps=24
def sound(j):return Path(f'audio/am_michael-{j:02}.wav')
def frames(j):
 if j==33:return 168
 with wave.open(str(sound(j))) as w:n=w.getnframes()/w.getframerate()
 return math.ceil((n+(.6 if j in [1,5,8,11,14,17,21,23,27,29,31] else 1.0 if j==32 else .24)+(.75 if not j else 0))*fps)
def render(j):
 out=Path(f'clips/{j:02}.mp4')
 if out.exists():return
 start=time.time()
 n=frames(j);w,h=1920,1080
 tmp=out.with_suffix('.tmp.mp4')
 proc=subprocess.Popen([os.environ['FF'],'-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:flags=fast_bilinear,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','veryfast','-threads','3','-crf','15','-g','48',str(tmp)],stdin=subprocess.PIPE)
 arr=np.empty((h,w,4),np.uint8)
 s=f.sk.Surface(arr,colorType=f.sk.ColorType.kBGRA_8888_ColorType)
 f.C=s.getCanvas();f.C.scale(1.2,1.2)
 for i in range(n):
  f.C.save();f.frame(j,i/n);f.C.restore()

  proc.stdin.write(memoryview(arr))
 proc.stdin.close();assert proc.wait()==0;tmp.replace(out)
 print(j,n,round(time.time()-start,1),flush=True)
if __name__=='__main__':
 for j in map(int,sys.argv[1:]):render(j)
