from math import *
from pathlib import Path
import numpy as np, skia as sk, sys,json,os,subprocess,time,functools
from PIL import Image
cache=functools.lru_cache(None)
D='#102538'; K='#091c2c'; P='#f6f2e7'; W='#fffcf2'; O='#ed4b23'; T='#007771'; A='#67e1c0'; Y='#ffd14c'; M='#506371'; G='#9bacb5'; L='#bfcac6'; R='#ff8055'
def sat(v):return max(0,min(1,v))
def e(v):
 v=sat(v);return v*v*(3-2*v)
def ease(a,b,t):return e((t-a)/(b-a))
def lerp(a,b,t):return a+(b-a)*t
@cache
def col(c):return int(c[1:],16)|0xff000000
@cache
def paint(c,w=0,a=1):
 p=sk.Paint(AntiAlias=True,Color=col(c))
 if w:p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
 p.setAlphaf(sat(a));return p
def pen(c,w=0,a=1):return paint(c,w,round(a,2))
def rect(x,y,w,h,c,r=0,a=1,s=0):
 z=sk.Rect.MakeXYWH(x,y,w,h)
 if r:C.drawRoundRect(z,r,r,pen(c,s,a))
 else:C.drawRect(z,pen(c,s,a))
def line(x,y,X,Z,c,w=1,a=1):C.drawLine(x,y,X,Z,pen(c,w,a))
def circ(x,y,r,c,w=0,a=1):C.drawCircle(x,y,r,pen(c,w,a))
def poly(pts,c,w=0,a=1,close=True):
 p=sk.Path();p.addPoly(pts,close);C.drawPath(p,pen(c,w,a))
def path(pts,c,w=2,a=1):poly(pts,c,w,a,False)
def arrow(x,y,X,Z,c,w=3,tip=13):
 d=atan2(Z-y,X-x);line(x,y,X,Z,c,w)
 poly([(X,Z)]+[(X-tip*cos(d+j),Z-tip*sin(d+j)) for j in [-.48,.48]],c)
def dash(x,y,X,Z,c,w=1,a=1,d=8):
 n=max(1,int(hypot(X-x,Z-y)/d/2))
 for i in range(n):line(lerp(x,X,i/n),lerp(y,Z,i/n),lerp(x,X,(i+.54)/n),lerp(y,Z,(i+.54)/n),c,w,a)
@cache
def face(f):return sk.Typeface.MakeFromFile('fonts/'+f+'.ttf')
@cache
def font(f,z):
 a=sk.Font(face(f),z);a.setSubpixel(True);a.setHinting(sk.FontHinting.kNone);a.setLinearMetrics(True);a.setEdging(sk.Font.Edging.kAntiAlias);return a
def txt(x,y,s,z=30,c=D,f='reg',align=0,a=1,mw=2000):
 s=str(s);F=font(f,z);width=F.measureText(s)
 if width>mw:F=font(f,round(z*mw/width,1));width=F.measureText(s)
 C.drawString(s,x-width*align,y,F,pen(c,0,a))
def mono(x,y,s,z=19,c=M,align=0,a=1):txt(x,y,s,z,c,'ibmplexmono',align,a)
def begin(dark=False):
 C.clear(col(K if dark else P))
def head(n,section,dark=False):
 c=W if dark else D;h=Y if dark else O
 for i in range(5):line(72+i*7,53-abs(i-2)*-4,72+i*7,79-abs(i-2)*4,h,4)
 mono(125,73,'FIELD NOTES    /    6G',20,c)
 mono(1526,73,'%02d   /   '%n+section,20,c,1)
 line(72,103,1528,103,c,1,.32)
def title(s,dark=False):txt(68,204,s,75,W if dark else D,'bold',mw=1470)
def foot(s,dark=False):
 c=G if dark else M
 line(72,815,1528,815,c,1,.55);mono(74,858,s,18,c)
def dim(x,X,y,s,c=D):
 line(x,y,X,y,c,1.8)
 for k in (x,X):line(k,y-9,k,y+9,c,2)
 mono((x+X)/2,y-18,s,21,c,.5)
def trace(a,b,v,c):
 x,y=a;X,Z=b;line(x,y,X,Z,c,2,.6)
 for j in range(3):
  u=(v+j/3)%1
  line(lerp(x,X,u),lerp(y,Z,u),lerp(x,X,min(1,u+.09)),lerp(y,Z,min(1,u+.09)),c,6)
  circ(lerp(x,X,u),lerp(y,Z,u),4,c)
# Axonometric port. X and Y are orthogonal axes on the quay.
def port(j,u,t):
 begin()
 op=j==0
 end=j==32
 side=j in [1,6,12,13,30,31]
 zoom=(1+.09*u if op else 1.02-.07*u if end else 1.01+.035*u)
 C.save();C.translate(1105 if op or end else 795,566 if op or end else 594);C.scale(zoom,zoom)
 def pt(x,y,z=0):return (.88*x-.69*y,.38*x+.49*y-z)
 def edge(a,b,c=D,w=1):line(*pt(*a),*pt(*b),c,w)
 def face3(points,c,w=0,a=1):poly([pt(*p) for p in points],c,w,a)
 def block(x,y,z,w,d,h,c,s,b,outline=0):
  a1=[(x,y,z+h),(x+w,y,z+h),(x+w,y+d,z+h),(x,y+d,z+h)]
  side1=[a1[2],a1[3],(x,y+d,z),(x+w,y+d,z)]
  side2=[a1[1],a1[2],(x+w,y,z),(x+w,y+d,z)]
  for points,color in [(side1,s),(side2,b),(a1,c)]:
   face3(points,color)
   if outline:face3(points,D,outline)
 def flat(x,y,w,d,c):face3([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],c)
 def beam(a,b,w,c,light=None):
  edge(a,b,c,w)
  if light:edge(a,b,light,w*.35)
 # quiet sea, charts and nautical markings
 flat(-515,-425,1020,760,'#b3d9d4')
 for a in range(50):
  x=-499+(a*211%930);y=-400+(a*73%220)
  edge((x,y),(x+18+14*cos(a+t),y),W,2)
 for a in range(-400,501,100):edge((a,-425),(a,335),'#93c4be',.7)
 for a in range(-400,330,100):edge((-515,a),(505,a),'#93c4be',.7)
 block(-487,-171,-28,944,460,30,'#deddd3','#acb4b1','#849399')
 for x in range(-450,455,65):
  flat(x,-167,40,9,O);flat(x+40,-167,24,9,W)
 for a in range(-400,451,100):edge((a,-155,3),(a,285,3),'#c4c6bf',1)
 for a in range(-105,283,85):edge((-480,a,3),(446,a,3),'#c4c6bf',1)
 flat(-470,134,900,77,'#849398')
 for x in range(-450,412,58):flat(x,171,29,3,P)
 for y in [128,214]:flat(-470,y,900,3,W)
 def crate(x,y,z,p):
  top,s,b=[('#ff9067','#ce462a','#933128'),('#fff7df','#b9bec0','#7e8d92'),('#648190','#27475c','#182f41'),('#fddd79','#eba438','#965528')][p]
  block(x,y,z,92,42,37,top,s,b,.7)
  for m in range(6,90,7):edge((x+m,y+42,z+5),(x+m,y+42,z+32),b,1.7)
  edge((x+92,y+21,z+2),(x+92,y+21,z+36),s,1)
  edge((x+6,y+42,z+29),(x+17,y+42,z+29),W,3)
 for i in range(4):
  for k in range([2,1,2,1][i]):crate(-445+i*98,-120,3+k*37,(i+k)%4)
 for i in range(3):crate(-420+i*98,-70,3,(i+2)%4)
 # gantry, hoist and open truss
 def crane():
  for x in [65,245]:flat(x,-168,8,282,M)
  for y in [-120,65]:
   for x in [66,246]:
    block(x-17,y-13,3,36,64,14,M,D,K)
    for dx in [-7,6]:edge((x+dx,y,16),(x+dx,y,-4),K,8)
    beam((x,y,21),(x,y,323),20,'#a12c1c',O)
   for z in [87,236,319]:beam((66,y,z),(246,y,z),14,O)
   for x in [66,246]:beam((x,y,175),(156,y,315),8,O)
  for x in [66,246]:
   beam((x,-120,65),(x,65,283),7,O)
   beam((x,65,65),(x,-120,283),7,O)
   block(x-10,-256,312,21,403,22,'#ff9873',O,'#bc3720',1)
   for y in range(-250,120,40):
    beam((x,y,333),(x,y+20,362),4,O);beam((x,y+20,362),(x,y+40,333),4,O)
   beam((x,-250,362),(x,130,362),6,O)
   beam((x,-70,334),(x,0,450),10,O);beam((x,90,334),(x,0,450),10,O)
   for y in [-251,-163,141]:edge((x,0,450),(x,y,334),D,1.8)
  for y in [-248,0,138]:beam((66,y,324),(246,y,324),12,O)
  beam((66,0,450),(246,0,450),12,O)
  block(42,82,265,54,55,47,W,'#f9b849','#d4802b',1.3)
  block(41,81,279,56,57,23,M,D,K)
  for m in [47,67,89]:edge((m,138,279),(m,138,302),W,1.5)
  z=120+24*sin(.35*t)
  for x in [115,197]:
   for y in [-24,10]:edge((x,y,321),(x,y,z+37),D,1.6)
  crate(110,-27,z,3)
 crane()
 # base station
 def tower(x,y,h):
  block(x-27,y-27,3,54,54,11,W,L,M)
  for j in [-1,1]:beam((x+20*j,y,14),(x+6*j,y,h),6,D)
  for k in range(6):
   z=14+k*(h-14)/6;w=20-14*k/6
   for m in [-1,1]:edge((x+w*m,y,z),(x-(w-2)*m,y,z+(h-14)/6),D,2)
  block(x-22,y-8,h-16,45,17,8,W,D,K)
  for d in [-18,0,18]:
   block(x+d-5,y-6,h-4,11,13,53,W,'#e7e5d8',M,1)
   edge((x+d-3,y+7,h),(x+d+4,y+7,h),T,3)
  return pt(x,y,h+23)
 b=tower(-355,53,219)
 if j==31:b2=tower(372,56,136)
 carx=-355+u*345
 block(carx,148,8,91,36,8,G,M,D);crate(carx,148,17,2)
 block(carx+92,149,9,29,34,32,W,O,'#9b3422');block(carx+93,149,25,29,34,10,M,D,K)
 for dx in [11,24,75,105]:
  xy=pt(carx+dx,184,9);circ(*xy,9,K);circ(*xy,4,L)
 for x in [-434,-387,-340,324,374]:block(x,237,3,20,20,35,P,D,M)
 for x,y in [(-45,65),(-10,62)]:
  block(x-10,y-10,3,20,20,5,D,M,K)
  block(x-5,y-5,8,10,10,50,Y,D,M)
  block(x-6,y-6,43,12,12,10,W,O,O)
 cab=pt(65,118,298);post=pt(-45,65,55)
 if j!=0:
  def dot(v,c):
   circ(*v,18,c,2);circ(*v,9,W);circ(*v,6,c)
  trace(b,cab,t*.48,T);dot(cab,T)
  if j not in [6,12]:
   trace(b,post,t*.43,O);trace((post[0],post[1]-10),(b[0],b[1]-10),t*.43,O);dot(post,O)
  if j in [30,31]:
   mir=pt(-239,-161,8)
   trace(b,mir,t*.35,D);trace(mir,post,t*.35,D);dot(mir,D)
  if j==31:trace(b2,post,t*.35,T);dot(b2,T)
  dot(b,D)
 C.restore()
 if op or end:
  rect(0,0,531,900,P)
  mono(72,91,'FIELD NOTES    /    RADIO   01',20,D)
  line(72,116,412,116,D,2)
  txt(55,363,'6G',248,O,'black')
  for k,s in enumerate(['What a radio','can see'] if op else ['One signal,','two jobs.']):txt(67,468+k*78,s,75,D,'bold')
  for k,s in enumerate(['Communication','and sensing'] if op else ['Data to the crane.','Echoes from the quay.']):txt(72,666+44*k,s,34,M,'book')
  for i in range(32):line(73+i*10,808,73+i*10,808-(25 if i%5==0 else 10),D,2)
 else:
  text={1:'Listen to the echo.',6:'The video link',12:'The radio knows what it sent.',13:'A second use for the same signal',30:'A longer way home',31:'Change the viewing angle'}[j]
  rect(0,0,680,148,P)
  mono(70,62,'PORT STUDY    /    SCHEMATIC',19,M);txt(68,125,text,49,D,'bold',mw=660)
  labs=[(T,'Video to cab')]+([] if j in [6,12] else [(O,'Direct echo')])+([(D,'Indirect path')] if j>=30 else [])
  for i,(c,s) in enumerate(labs):
   rect(71,697+i*47,219,43,P);line(82,717+i*47,116,717+i*47,c,5);txt(132,725+i*47,s,23,D,'bold')
def frame(j,u):
 t=u*8
 if j==34:return takeaway(u)
 if j==35:return port(32,u,t)
 if j in (12,13,30,31):
  portion=.535 if j<20 else .43
  u=portion*u if j in [12,30] else portion+u*(1-portion)
  t=u*14
 if j in [0,1,6,12,13,30,31,32]:port(j,u,t)
 elif j<=5:scenarios(j,u,t)
 elif j<=8:tones(j,u,t)
 elif j<=11:array(j,u,t)
 elif j==14:match(u,t)
 elif j<=17:measure(j,u,t)
 elif j<=23:resolution(j,u,t)
 elif j<=27:capacity(j,u,t)
 elif j<=29:interference(j,u,t)
 else:credits(u)
def scenarios(j,u,t):
 begin();head(1,'THE FRAMEWORK')
 title('Six ways to use a network')
 labels=[('Immersive','communication'),('Massive','communication'),('Hyper reliable and','low latency links'),('Ubiquitous','connectivity'),('AI and','communication'),('Integrated sensing','and communication')]
 k=j+u
 for i,(l,h) in enumerate(labels):
  x=72+494*(i%3);y=250+268*(i//3)
  a=ease(2.07+i*.11,2.38+i*.11,k)
  hot= (j==3 and i==min(2,int(max(0,(u-.21)*3.9)))) or (j==4 and i==3+min(2,int(max(0,(u-.1)*3.2)))) or (j==5 and i==5)
  C.save();C.translate(x,y+30*(1-a));C.clipRect(sk.Rect.MakeXYWH(0,0,466*a,246))
  rect(0,0,466,246,D if hot else '#e5e6db');c=W if hot else D;accent=Y if hot else O
  mono(22,39,'0'+str(i+1),19,accent)
  txt(22,189,l,34,c,'bold');txt(22,226,h,34,c,'bold',mw=425)
  C.translate(231,82)
  if i==0:
   for m in range(5):
    q=(m+k*.52)%5;w=24+q*19
    rect(-w,-w*.53,2*w,1.06*w,accent if m==1 else c,5,.3+.7*sin(q*pi/5),2.6)
  if i==1:
   for m in range(-5,6):
    for n in range(-2,3):
     phase=(m+2*n+k*3)%9
     circ(18*m,18*n,7 if phase<1.6 else 4,accent if phase<1.6 else c)
  if i==2:
   for m in range(4):
    q=-83+m*40+12*sin(k*4)
    path([(q,-36),(q+36,0),(q,36)],accent if m==3 else c,7)
  if i==3:
   circ(0,0,51,c,2)
   for w in [17,35]:C.drawOval(sk.Rect.MakeXYWH(-w,-51,2*w,102),pen(c,1.6))
   for n in [-28,0,28]:line(-sqrt(51**2-n**2),n,sqrt(51**2-n**2),n,c,1.6)
   circ(51*cos(k*4),51*sin(k*4),8,accent)
  if i==4:
   layers=[[(m*62,n*29) for n in range(-1-abs(m),2+abs(m))] for m in [-1,0,1]]
   for a1,a2 in zip(layers,layers[1:]):
    for p in a1:
     for q in a2:line(*p,*q,c,1.1,.65)
   for layer in layers:
    for m,n in layer:circ(m,n,7,accent if (m+62-k*220)%186<62 else c)
  if i==5:
   for m in range(4):
    r=15+m*23
    path([(-60+r*cos(q/30),r*sin(q/30)) for q in range(-19,20)],c,3)
   circ(-60,0,6,c);circ(65,0,10,accent);line(42,0,52,0,accent,3)
   circ(65,0,10+42*(k*2%1),accent,2,1-(k*2%1))
  C.restore()
 foot('ITU–R M.2160    /    IMT–2030 usage scenarios' if j<5 else 'DEC 2026    /    Framework established   ·   Radio standard in development   ·   Port example hypothetical')
def tones(j,u,t):
 begin(True);head(2,'THE DOWNLINK',True)
 title('One band, many tones' if j==7 else 'Four phases carry two bits',True)
 if j==7:
  mono(79,288,'FREQUENCY DOMAIN',21,A)
  n=11;dx=114
  dim(168,1422,752,'Occupied bandwidth  B',A)
  for m in range(n):
   x=225+dx*m
   line(x,326,x,670,W,1,.2)
   a=ease(m*.037,.25+m*.037,u)
   v=265*a
   pts=[(x+dx*q/30,670-v*((sin(pi*q/30)/(pi*q/30) if q else 1)**2)) for q in range(-68,69) if 99<x+dx*q/30<1501]
   col1=Y if m==5 else A
   if a:poly(pts+[(pts[-1][0],670),(pts[0][0],670)],col1,0,.17);path(pts,col1,4)
   if u>.48:mono(x,372,['00','10','11','01'][(m+int(u*5))%4],25,col1,.5,ease(.48,.62,u))
  line(98,670,1502,670,W,2)
  mono(1520,288,'OFDM    /    ONE SYMBOL INTERVAL',20,G,1)
  foot('Subcarriers overlap. Each peak coincides with zeros of the other tones.    /    Ideal rectangular time window',True)
 else:
  x,y=420,498;r=194
  circ(x,y,r,W,1.6,.6)
  for a in range(0,360,5):
   q=radians(a);l=10 if a%45==0 else 4
   line(x+(r-l)*cos(q),y+(r-l)*sin(q),x+r*cos(q),y+r*sin(q),G,1)
  line(162,y,678,y,G,1);line(x,255,x,746,G,1)
  mono(690,y+6,'I',21,G);mono(x+15,273,'Q',21,G)
  b=u*4;idx=int(b)%4;theta=pi/4+pi/2*(int(b)+ease(.75,.99,b%1));bits=['00','01','11','10']
  for m,s in enumerate(bits):
   ang=pi/4+m*pi/2
   X=x+r*cos(ang);Z=y-r*sin(ang)
   circ(X,Z,8,A);mono(x+249*cos(ang),y-249*sin(ang)+9,s,30,Y if m==idx else W,.5)
  X=x+r*cos(theta);Z=y-r*sin(theta)
  line(x,y,X,Z,Y,5);circ(X,Z,13,Y);circ(x,y,6,W)
  mono(836,308,'PHASE',20,G);mono(1440,308,'BITS',20,G,1)
  txt(830,401,str(round(theta*180/pi)%360)+'°',84,W,'bold');mono(1440,399,bits[idx],83,Y,1)
  for y1 in [473,570,667]:line(837,y1,1440,y1,G,1,.5)
  path([(837+i,570-94*cos(6*pi*i/603+theta)) for i in range(604)],A,5)
  mono(836,726,'ONE CARRIER   /   FIXED AMPLITUDE',20,A)
  foot('QPSK    /    Quadrature phase shift keying     ·     I = in-phase     ·     Q = quadrature',True)
def match(u,t):
 begin(True);head(3,'ECHO TIMING',True);title('Find the matching delay',True)
 shift=420*ease(.05,.52,u);locked=shift>419
 seq=[1,1,1,-1,-1,1,-1];x0=225;w=96
 def bars(x,y,c,name):
  line(94,y,1500,y,G,1,.52)
  mono(90,y-91,name,22,c)
  for i,q in enumerate(seq):
   xx=x+i*w
   rect(xx,y-60 if q>0 else y,w-3,60,c,3,.83)
   mono(xx+w/2,y-30*q+8,'+1' if q==1 else '−1',23,K,.5)
 bars(645,373,A,'RECEIVED ECHO')
 bars(x0+shift,606,Y,'REFERENCE')
 for x in [225,645]:dash(x,256,x,755,W,1.7,.58)
 if shift>150:dim(225,225+shift,757,'delay',W)
 if locked:
  txt(1498,752,'7 / 7 aligned',44,A,'bold',1,ease(.52,.63,u))
 else:
  mono(1498,754,'SEARCHING',21,Y,1)
 foot('Correlation compares the echo against delayed copies of a known signal.    /    Simplified binary pattern',True)
@cache
def fields():
 yy,xx=np.mgrid[0:200,0:360].astype('f')
 return [np.exp(1j*2*pi*np.hypot((xx+.01)/26,(yy-100)/26-.5*(m-3.5))).astype('complex64') for m in range(8)]
@functools.lru_cache(maxsize=60)
def pattern(deg):
 w=sum(g*np.exp(-1j*(m-3.5)*pi*sin(radians(deg))) for m,g in enumerate(fields()))/8
 return np.stack((w.real,w.imag,abs(w))).astype('f')
def array(j,u,t):
 begin(True);head(2,'BEAM STEERING',True)
 title(['Eight antennas, one signal','Where the peaks add','Steering with phase'][j-9],True)
 deg=round(21*ease(.08,.75,u),1) if j==11 else 0
 a,b,p=pattern(deg);phase=(j+u)*2*pi*9
 v=(a*cos(phase)+b*sin(phase))
 tint=np.empty((200,360,4),np.uint8)
 tint[:,:,0]=11+32*p+31*v;tint[:,:,1]=32+105*p+86*v;tint[:,:,2]=49+88*p+73*v;tint[:,:,3]=255
 im=sk.Image.fromarray(tint,colorType=sk.ColorType.kRGBA_8888_ColorType)
 C.save();C.clipRect(sk.Rect.MakeXYWH(498,254,1008,560))
 C.drawImageRect(im,sk.Rect.MakeXYWH(498,254,1008,560),sk.SamplingOptions(sk.FilterMode.kLinear))
 for k in range(9):line(498+k*126,254,498+k*126,814,W,1,.1)
 for k in range(5):line(498,254+k*140,1506,254+k*140,W,1,.1)
 dash(498,534,1506,534,W,1.3,.48,10)
 if j>9:dash(498,534,1440,534-942*tan(radians(deg)),Y,2,.9,11)
 C.restore()
 for m in range(8):
  y=534+(m-3.5)*36.4
  ang=-(m-3.5)*pi*sin(radians(deg))-phase
  line(380,y,487,y,G,1,.5);rect(483,y-13,12,26,Y,2)
  path([(382+k,y-10*cos(k*pi/43+ang)) for k in range(96)],Y,2)
 if j==11:
  x=1144;y=534-(x-498)*tan(radians(21));circ(x,y,12,Y);circ(x,y,19,Y,2);mono(x+36,y+7,'CRANE',20,Y)
 mono(74,330,'BEAM ANGLE',19,G)
 txt(68,433,f'{deg:g}°',86,Y,'bold',mw=275)
 mono(74,538,'PHASE STEP',19,G);txt(68,613,f'{round(180*sin(radians(deg)))}°',61,W,'bold')
 mono(74,728,'ELEMENT SPACING',18,G);txt(74,773,'Half a wavelength',28,W,'reg')
 foot('Simulated field   /   Uniform linear array   ·   Equal amplitudes   ·   Spreading loss omitted   ·   Motion slowed',True)
def mast(x,y,c):
 for d in [-1,1]:line(x,y-148,x+d*35,y,c,6)
 for i in range(4):
  for d in [-1,1]:line(x+d*(i*8+1),y-148+i*37,x-d*((i+1)*8+1),y-111+i*37,c,2)
 rect(x-23,y-181,46,79,c,6)
 for h in range(4):line(x-13,y-167+14*h,x+13,y-167+14*h,W,3)
def post(x,y,h):
 rect(x-14,y-h,28,h,D,4);rect(x-9,y-h,6,h,L);rect(x-15,y-h+16,30,19,O)
 rect(x-23,y-9,46,9,D,2)
def measure(j,u,t):
 begin();head(3,'ECHO TIMING')
 title(['How far did the wave travel?','Divide the journey in two','One metre farther away'][j-15])
 x=176;X=1324;Y0=536
 for m in range(35):
  xx=x+m*(X-x)/30
  line(xx,Y0,xx,Y0+(19 if m%5==0 else 8),D,1.5)
  if m%5==0:mono(xx,Y0+49,str(m)+' m',17,M,.5)
 line(75,Y0,1526,Y0,D,2)
 mast(x,Y0,D);post(X,Y0,221)
 if j==17:
  post(X+(X-x)/30,Y0,249)
  mono(1422,269,'31 m',21,O,.5);line(1370,277,1422,277,O,2)
 for m in range(2):
  y=373+m*58;c=[O,T][m]
  x1,x2=(x+34,X-27) if m==0 else (X-27,x+34)
  arrow(x1,y,x2,y,c,3,18)
  prog=(u*(1 if j==15 else 2))%1
  if m*.5<=prog<(m+1)*.5:
   k=lerp(x1,x2,prog*2-m)
   for i in range(5):circ(k,y,10+6*i,c,1,.5-i*.1)
   circ(k,y,10,c)
  mono(748,y-17 if not m else y+36,['OUTBOUND','RETURN'][m],20,c,.5)
 if j!=17:dim(x,X,299,'30 m' if j==16 else 'Range  R',D)
 if j==15:
  txt(76,713,'200 ns',88,O,'bold');txt(468,710,'×  0.30 m/ns',65,D,'reg')
  txt(1026,713,'=  60 m',87,T,'bold',a=ease(.4,.6,u))
  foot('Light travels about 30 cm in one nanosecond.    /    1 ns = one billionth of a second')
 elif j==16:
  txt(74,708,'R  =  c × delay / 2',66,D,'reg')
  txt(1515,716,'60 m / 2  =  30 m',78,T,'bold',1,ease(.22,.45,u))
  foot('Same-site transmitter and receiver    /    Direct line of sight')
 else:
  txt(74,713,'2 × 1 m / 0.30 m/ns',61,D,'reg')
  txt(1515,715,'≈ 6.7 ns',90,O,'bold',1,ease(.35,.68,u))
  foot('The extra metre counts twice.    /    Delay difference between two direct echoes')
def resolution(j,u,t):
 begin(True);head(4,'RANGE RESOLUTION',True)
 if j<=21:
  title(['Can the receiver tell them apart?','Bandwidth sets the peak width','From bandwidth to delay','From delay to distance'][j-18],True)
  B=100 if j==18 else 100+300*ease(.33,.9,u) if j==19 else 400
  for x,label in [(76,'FREQUENCY'),(770,'ECHO DELAY')]:mono(x,293,label,21,G)
  xx=350;yy=626
  for x,w in [(78,540),(770,750)]:
   for m in range(5):line(x,yy-67*m,x+w,yy-67*m,W,1,.13)
   line(x,yy,x+w,yy,W,1.5,.7)
  a=B*.57
  rect(xx-a,356,a*2,270,A,0,.19)
  for m in range(-int(a/10),int(a/10)+1):line(xx+m*10,yy,xx+m*10,356,A,2,.85)
  path([(xx-a,yy),(xx-a,356),(xx+a,356),(xx+a,yy)],A,3)
  dim(xx-a,xx+a,674,f'{round(B)} MHz',A)
  arrow(650,485,732,485,W,3,16)
  x=1145;dx=270*100/B
  def sinc(q):return sin(pi*q)/(pi*q) if q else 1
  pts=[(x+k,yy-270*sinc(k/dx)**2) for k in range(-375,376)]
  poly(pts+[(1520,yy),(770,yy)],Y,0,.14);path(pts,Y,4)
  dash(x,356,x,645,W,1.6,.68)
  if j in [18,20,21]:
   q=dx*ease(.08,.65,u) if j==20 else dx*2.9*(u-.5)
   m=yy-270*sinc(q/dx)**2
   line(x+q,m,x+q,yy,W,1.5,.75);circ(x+q,m,7,W)
  if j>=20:
   circ(x+dx,yy,7,Y);line(x+dx,yy,x+dx,354,Y,1.5,.9)
   mono(x+dx+15,348,'First zero',19,Y)
   dim(x,x+dx,677,'',Y)
   mono(x+dx*.5,718,'1/B = 2.5 ns',22,Y,.5)
  else:mono(1145,680,'Correlation power',22,Y,.5)
  txt(800,776,['What sets the width of an echo?','Wider spectrum, narrower peak','Delay to the first zero   ≈   1 / B','Range resolution   ≈   c / (2B)'][j-18],48,W,'bold',.5)
  foot('Ideal flat spectrum   /   Isolated reflector   ·   Normalized power   ·   Same time scale throughout',True)
 else:
  title('Two reflectors, one metre apart',True)
  B=100 if j==22 else 100+300*ease(.03,.41,u)
  delta=150/B
  base=674;x=874
  mono(74,328,'BANDWIDTH',20,G)
  txt(68,404,f'{B:.0f} MHz',62,A,'bold')
  mono(74,535,'RANGE RESOLUTION',20,G)
  txt(68,614,('1.50 m' if B==100 else '0.375 m' if B==400 else f'{delta:.2f} m'),65,Y,'bold')
  for m in range(5):
   y=base-m*91;line(511,y,1512,y,W,1,.18)
  sx=235
  for n in range(-1,3):
   xx=x+sx*n;line(xx,302,xx,base,G,1,.33);mono(xx,718,str(n+30)+' m',21,W,.5)
   if n in [0,1]:dash(xx,302,xx,base,Y,2);mono(xx,281,'POST '+('A' if n==0 else 'B'),21,Y,.5)
  X=np.arange(511,1513,2);a=np.sinc((X-x)/(delta*sx))**2;b=np.sinc((X-x-sx)/(delta*sx))**2
  for c,v in [(A,a),(R,b)]:
   pts=list(zip(X.tolist(),(base-270*v).tolist()));poly(pts+[(1512,base),(511,base)],c,0,.18);path(pts,c,2,.85)
  path(list(zip(X.tolist(),(base-270*(a+b)).tolist())),W,4)
  pos=ease(.03,.94,u)
  scan=511+998*pos
  v=base-270*(a+b)[min(len(a)-1,int((scan-511)/2))]
  if .03<u<.94:
   line(scan,v,scan,base,W,1.5,.53);circ(scan,v,7,W)
  mono(1010,779,'WHITE TRACE    /    MEAN RECEIVED POWER',18,W,.5)
  foot('Illustration   /   Equal-power returns, averaged over random relative phases   ·   No clutter or noise',True)
def capacity(j,u,t):
 begin();head(5,'CHANNEL CAPACITY')
 title(['Why not use a wider band?','More bandwidth admits more noise','A ceiling on the data rate','Four times the bandwidth'][j-24])
 if j<26:
  b=ease(.13,.74,u) if j==25 else 0
  bw=100+300*b
  S=15;N=bw/100
  for i,(tag,value,c,level) in enumerate([('RECEIVED SIGNAL',S,T,15),('NOISE POWER',N,O,N)]):
   y=352+i*214
   mono(78,y-38,tag,20,c)
   txt(72,y+42,f'{value:g}' if i==0 else f'{value:.2f}'.rstrip('0').rstrip('.'),75,c,'bold')
   for k in range(15):
    x=427+k*70
    rect(x,y-48,60,101,c,3,.1)
    if level>k:rect(x,y-48,60*min(level-k,1),101,c,3)
  line(76,692,1527,692,M,1)
  mono(76,760,'BANDWIDTH',20,M);txt(274,765,f'{bw:.0f} MHz',43,D,'bold')
  mono(774,760,'SIGNAL / NOISE',20,M);txt(1055,765,('%.2f'%(15/N)).rstrip('0').rstrip('.')+'  to  1',43,D,'bold')
  foot('Power in relative units    /    The signal stays fixed. White noise power is proportional to bandwidth.')
 else:
  b=ease(.04,.69,u) if j==27 else 0
  bw=100+300*b;sn=1500/bw;rate=bw*log2(1+sn)
  mono(76,307,'SHANNON CAPACITY',20,M)
  txt(72,386,'C = B log₂(1 + S/N)',58,D,'bold')
  mono(76,496,'BANDWIDTH  B',19,M);txt(563,500,f'{bw:.0f} MHz',37,T,'bold',1)
  mono(76,559,'POWER RATIO  S/N',19,M);txt(563,564,('%.2f'%sn).rstrip('0').rstrip('.'),37,O,'bold',1)
  txt(66,720,f'{rate:.0f}',122,D,'bold');txt(325,717,'Mb/s',51,M,'reg')
  x=736;y=697
  mono(737,273,'CAPACITY  /  Mb/s',20,M)
  for m in range(6):
   y1=y-74*m;line(x,y1,1498,y1,M,1,.25);mono(x-21,y1+6,str(m*200),16,M,1)
  for m in range(5):mono(x+m*185,735,str(m*100),18,M,.5)
  mono(1498,780,'BANDWIDTH   /   MHz',18,M,1)
  pts=[(x+q*1.85,y-.37*q*log2(1+1500/q) if q else y) for q in range(401)]
  path(pts,M,3,.44);path(pts[:int(bw)+1],T,6)
  xx=x+1.85*bw;yy=y-.37*rate
  line(xx,y,xx,yy,O,2);circ(xx,yy,10,O);circ(xx,yy,18+6*sin(3*t),O,2,.75)
  if j==27 and u>.58:txt(1268,593,'2.25×',61,D,'bold',.5,ease(.58,.82,u))
  foot('Ideal single spatial channel    /    Additive white Gaussian noise    /    S/N is a linear ratio, not dB')
def interference(j,u,t):
 begin(True);head(6,'RECEIVER DESIGN',True)
 title('Hearing past the transmitter' if j==28 else 'Removing the leakage',True)
 # Synthetic scope, residual = leakage - estimated leakage + desired echo.
 def sample(x):return .62*sin(x*.13)+.27*sin(x*.043+.91)+.11*sin(x*.264)
 r1=ease(.03,.38,u) if j==29 else 0;r2=ease(.4,.79,u) if j==29 else 0
 gain=1-.7*r1
 mono(82,286,'RADIO FRONT END',21,G);mono(814,286,'RECEIVER OUTPUT    /    FIXED SCALE',21,G)
 for x,y,name,c in [(173,404,'TX',Y),(173,663,'RX',A)]:
  rect(x-89,y-48,178,96,c,7,.13);rect(x-89,y-48,178,96,c,7,1,2)
  txt(x,y+15,name,45,c,'bold',.5)
  line(x+90,y,465,y,c,3)
  path([(435,y-44),(465,y),(495,y-44),(435,y-44)],c,3)
 arrow(498,359,669,359,Y)
 arrow(669,619,498,619,A)
 mono(543,343,'OUT',18,Y);mono(543,601,'ECHO',18,A)
 trace((465,414),(465,595),u*2,R)
 rect(442,452,46,87,K,0,r1)
 if r1:
  line(411,496,518,496,W,9,r1)
  mono(544,502,'ISOLATION',18,W,0,r1)
 if r2:
  line(317,404,317,663,Y,3,r2)
  circ(317,663,22,Y,0,r2);line(309,663,325,663,D,3,r2)
  mono(314,732,'SUBTRACT COPY',19,Y,.5,r2)
 x=811;y=511
 for k in range(7):line(x,y+60*(k-3),1516,y+60*(k-3),G,1,.2)
 for k in range(12):line(x+k*64,331,x+k*64,691,G,1,.15)
 points=[]
 for k in range(705):
  z=k-30*t
  val=sample(z)*gain*(1-.996*r2)+.18*sample(z-68)
  points.append((x+k,y-160*val))
 path(points,A if r2>.93 else R,3.8)
 mono(813,744,'ECHO VISIBLE' if r2>.93 else 'LEAKAGE + ECHO',21,A if r2>.93 else R)
 foot('Conceptual signals    /    TX = transmit    ·    RX = receive    ·    Real cancellation leaves residual interference',True)
def credits(u):
 begin();mono(75,81,'FIELD NOTES    /    RADIO ENGINEERING',21,D)
 line(75,116,1526,116,D,2)
 txt(67,265,'6G',146,O,'black');txt(318,264,'What a radio can see',82,D,'bold')
 for i,(l,v) in enumerate([('FRAMEWORK','ITU–R M.2160–0   /   IMT–2030'),('ANTENNAS','Analog Devices   /   Phased Array Antenna Patterns, Part 1'),('SENSING','MathWorks   /   Joint Radar-Communication Using PMCW and OFDM Waveforms'),('CAPACITY','C. E. Shannon   /   A Mathematical Theory of Communication, 1948')]):
  y=386+84*i
  mono(78,y,l,19,T);txt(327,y,v,30,D,'reg',mw=1180);line(78,y+24,1520,y+24,M,1,.28)
 mono(76,806,'DECEMBER 2026    /    Engineering illustration    ·    Synthetic narration    ·    Sources and calculations in the viewing guide',17,M)
 rect(0,875,1600*u,25,O)
def takeaway(u):
 begin();head(1,'IMT–2030')
 title('What changes with 6G?')
 for i,(l,v,n) in enumerate([('COMMUNICATION','Deliver the video','Link capacity'),('SENSING','Distinguish the posts','Range resolution')]):
  q=ease(.03+.41*i,.22+.41*i,u)
  C.save();C.translate(72+i*752,260+(1-q)*60);C.clipRect(sk.Rect.MakeXYWH(0,0,702,423*q))
  c=[A,Y][i]
  rect(0,0,702,423,D);mono(43,54,l,22,c)
  line(45,241,655,241,G,1,.6)
  if i==0:
   for m in range(24):
    h=28+84*(.5+.25*sin(m*.3+u*20)+.25*cos(m*.63-u*13))
    rect(45+m*25,240-h,18,h,A,2)
  else:
   x=np.linspace(45,653,480);w=160-110*ease(.62,.85,u)
   y=241-116*(np.sinc((x-258)/w)**2+np.sinc((x-440)/w)**2)
   for xx in [258,440]:dash(xx,95,xx,238,G,1.8)
   path(list(zip(x.tolist(),y.tolist())),Y,4)
  txt(40,327,v,48,W,'bold');txt(41,383,n,32,c)
  C.restore()
 txt(800,766,'One network, evaluated for both jobs.',41,D,'book',.5,ease(.61,.85,u))
 foot('ITU–R M.2160 and M.2576    /    These port calculations are illustrative, not 6G performance requirements.')
