from render import frames, fps, sound
import numpy as np,wave,os,json,subprocess,re,textwrap,math
from pathlib import Path
ff=os.environ['FF'];d=Path(os.environ['D']);d.mkdir(exist_ok=True)
order=[*range(32),34,35,33];rate=24000
chapter={0:'Two posts at the port',2:'The IMT-2030 framework',6:'Sending the video',9:'Steering a beam',12:'Measuring an echo',18:'Resolving two objects',24:'The bandwidth trade-off',28:'Leakage and reflections',34:'What changes with 6G?',33:'References'}
lines=Path('lines.txt').read_text().splitlines()
audio=[];captions=[];chap=[];now=0
def clock(t):
 v=round(t*1000)
 return f'{v//3600000:02}:{v//60000%60:02}:{v//1000%60:02},{v%1000:03}'
def subs(s,x,start):
 # Fit caption breaks to short silences close to each punctuation boundary.
 s=s.replace('Six G','6G').replace('six G','6G').replace('five G','5G').replace('I M T twenty thirty','IMT-2030')
 w=s.split();n=len(w)
 def best():
  dp={0:(0,[])}
  for i in range(1,n+1):
   opts=[]
   for k in range(i):
    st=' '.join(w[k:i]);l=len(st)
    if l>76: continue
    score=(l-52)**2/650+(0 if st[-1] in '?.!' else .4 if st[-1] in ',' else 1.6)
    if i==n:score*=.6
    opts.append((dp[k][0]+score,dp[k][1]+[st]))
   dp[i]=min(opts)
  return dp[n][1]
 parts=best();dur=len(x)/rate
 amp=np.sqrt(np.mean(x[:len(x)//240*240].reshape(-1,240)**2,axis=1))
 quiet=np.convolve(amp,np.ones(10)/10,mode='same')
 bounds=[0.]
 for i in range(1,len(parts)):
  target=dur*len(' '.join(parts[:i]))/len(s)
  opts=np.arange(max(int(100*(bounds[-1]+1)),round((target-.7)*100)),min(len(amp)-65,round((target+.7)*100)))
  ix=opts[np.argmin(quiet[opts]*18+.18*abs(opts/100-target))]
  bounds.append(ix/100)
 bounds.append(dur)
 for a,b,st in zip(bounds,bounds[1:],parts):
  captions.append((start+a,start+b,st))
for j in order:
 n=frames(j);pad=18000 if j==0 else 0
 if j in chapter:chap.append((now/fps,chapter[j]))
 data=np.zeros(n*1000)
 if j!=33:
  with wave.open(str(sound(j))) as f:
   assert f.getframerate()==rate
   x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)/32768
  x*=min(.103/np.sqrt((x*x).mean()),.94/np.max(abs(x)))
  data[pad:pad+len(x)]=x
  subs(lines[j],x,now/fps+pad/rate)
 audio.append(data);now+=n
with wave.open('narration.wav','wb') as f:
 f.setparams((1,2,rate,0,'NONE','NONE'));f.writeframes((np.concatenate(audio)*32767).astype('<i2').tobytes())
srt='';vtt='WEBVTT\n\n'
def wrap(s):
 if len(s)<=42:return s
 return min((s[:i]+'\n'+s[i+1:] for i,c in enumerate(s) if c==' '),key=lambda x:max(map(len,x.split('\n'))))
for i,(a,b,s) in enumerate(captions):
 st=f"{i+1}\n{clock(a)} --> {clock(b)}\n"+wrap(s)+'\n\n'
 srt+=st;vtt+=re.sub(r'(\d\d),(\d\d\d)',r'\1.\2',st)
(d/'6G.srt').write_text(srt)
Path('guide.json').write_text(json.dumps(dict(chap=chap,cues=captions)))
Path('chapters.txt').write_text(';FFMETADATA1\ntitle=6G | What a radio can see\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(t*1000)}\nEND={round(next_t*1000)}\ntitle={title}\n' for (t,title),(next_t,_) in zip(chap,chap[1:]+[(now/fps,None)])))
Path('concat.txt').write_text(''.join(f'file clips/{j:02}.mp4\nduration {frames(j)/fps:.9f}\n' for j in order))
print(now,now/fps,len(captions),flush=True)
subprocess.run([ff,'-v','warning','-y','-i','narration.wav','-af','aformat=sample_fmts=fltp,highpass=f=60,loudnorm=I=-16:LRA=8:TP=-1.8','-ar','48000','master.wav'],check=True)
if not all(Path(f'clips/{j:02}.mp4').exists() for j in order):raise SystemExit('Awaiting remaining clips')
subprocess.run([ff,'-v','warning','-y','-f','concat','-safe','0','-i','concat.txt','-i','master.wav','-i',str(d/'6G.srt'),'-f','ffmetadata','-i','chapters.txt','-map','0:v','-map','1:a','-map','2:s','-map_metadata','3','-map_chapters','3','-c:v','copy','-c:a','aac','-b:a','160k','-c:s','mov_text','-metadata:s:s:0','language=eng','-disposition:s:0','0','-movflags','+faststart',str(d/'6G.mp4')],check=True)
