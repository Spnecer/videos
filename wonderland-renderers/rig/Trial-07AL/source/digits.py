"""One local hand pattern, reflected exactly about the sagittal plane.

The u axis is dorsal, f traverses the palm and v follows its length.
Bone origins, fingertips, epidermis and attachment weights use the same
stations. In particular, the thumb field ends before the index fingertip.
"""
import numpy as np
from forms import unit,side,smooth,pair
from fibre import _merge as merge,_ell as egg
from math import sin,cos,pi,sqrt
FINGERS=('Little','Ring','Middle','Index')
def pattern(r):
    if r:return 13.,[-14.04,-4.73,4.73,14.04],[17.1,19.7,19.4,17.9],[4.01,4.11,4.12,3.97]
    return 25.,[-11.26,-3.79,3.79,11.26],[19.,26.,28.,24.],[2.67,2.88,2.94,2.88]
def thumb(r):
    return (np.array([-2.74,10.31,6.83]),np.array([-9.7,22.58,20.47]),4.41) if r else (
           np.array([-3.37,9.82,8.48]),np.array([-8.1,22.1,28.6]),3.83)
def xyz(p,s,a):
    u,f,v=a
    return (p.wrist+p.out*u+[0,f,0]+p.down*v)*[s,1,1]
def frame(p,s):
    root,levels,lengths,radii=pattern(p.rabbit)
    def segment(key,a,b):
        p.actor.spec[pair(key,s)]=(pair('Hand',s),xyz(p,s,a),xyz(p,s,b))
    for k,f,length in zip(FINGERS,levels,lengths):segment(k,(0,f,root),(0,f,root+length))
    # The diagonally mounted thumb has a separate hinge and opposition axis.
    first,last,_=thumb(p.rabbit)
    segment('Thumb',first,last)
def finger(r,i,v):
    root,levels,lengths,radii=pattern(r)
    length=lengths[i];depth=levels[i];w=radii[i]
    tip=root+length
    along=np.clip((v-root)/length,0.,1.)
    bend=along*(2.47 if r else 2.71)
    spread=depth*(1+(.136 if r else .098)*smooth(along/.68))
    crown=w*(1.058-.084*along+.057*np.exp(-((along-.43)/.105)**2)+.052*np.exp(-((along-.734)/.079)**2))
    h=v-np.clip(v,root-w*1.09,tip-w*.943)
    return bend,spread,crown,h
def shape(p,s,x,f,z):
    r=p.rabbit
    rel=(s*x-p.wrist[0],z-p.wrist[2])
    v=rel[0]*p.down[0]+rel[1]*p.down[2]
    u=rel[0]*p.out[0]+rel[1]*p.out[2]
    palm=egg((u,f,v),(0,0,5.82,11.04,17.1,10.43) if r else (0,0,11.8,8.2,14.53,16.48))
    palm=merge(palm,egg((u,f,v),(0,0,0,11.8,11.8,9) if r else (0,0,0,8.5,8.5,9)),3)
    for i in range(4):
        bend,spread,crown,h=finger(r,i,v)
        digit=np.sqrt(((u+bend)/(1.46 if r else 1.09))**2+(f-spread)**2+h*h)-crown
        palm=merge(palm,digit,.386)
    first,last,width=thumb(r)
    direction=unit(last-first);length=np.linalg.norm(last-first)
    along=(u-first[0])*direction[0]+(f-first[1])*direction[1]+(v-first[2])*direction[2]
    d=np.clip(along,0,length-width*.93)
    uc,fc,vc=[a+d*b for a,b in zip(first,direction)]
    diameter=width*(1.329-.386*d/length+.081*np.exp(-((d-length*.49)/1.99)**2))
    base=np.sqrt((u-uc)**2+(f-fc)**2+(v-vc)**2)-diameter
    ball=egg((u,f,v),(-4.38,8.18,7.36,6.87,8.23,9.5) if r else (-4.2,7.24,11.52,5.51,7.06,9.42))
    return merge(palm,merge(base,ball,1.9),2.72)
def bind(p,s,q,add):
    r=p.rabbit
    root,spread,lengths,radii=pattern(r)
    u,f,v=coordinates(p,s,q)
    base,tip,radius=thumb(r)
    axis=unit(tip-base)
    length=np.linalg.norm(tip-base)
    along=(u-base[0])*axis[0]+(f-base[1])*axis[1]+(v-base[2])*axis[2]
    # The opposing surface of the palm is separated by both planes, including
    # a finite boundary at the web. A side coordinate alone also catches the index.
    d=np.clip(along,0,length-radius*.93)
    uc,fc,vc=[a+d*b for a,b in zip(base,axis)]
    dt=np.sqrt((u-uc)**2+(f-fc)**2+(v-vc)**2)-radius
    bend,center,crown,h=finger(r,3,v)
    di=np.sqrt(((u+bend)/(1.46 if r else 1.09))**2+(f-center)**2+h*h)-crown
    influence=smooth(.5+(di-dt)/(7.19 if r else 7.94))*smooth((along+3.8)/13.1)
    influence*=smooth((f-6.2)/8.53)*smooth((8.8-u)/12.26)
    # Once the web separates, carry the distal skin on its own ray.
    influence=np.maximum(influence,smooth((f-(16.21 if r else 12.44))/4.72)*smooth((v-12.87)/8.14)*smooth(((24.14 if r else 33.35)-v)/4.92)*smooth((di-dt+1.6)/2.74))
    if r:
        bend=smooth(.5+(along-.5*length)/9.17)
        add(pair('Thumb',s),influence*(1-bend))
        add(pair('ThumbTip',s),influence*bend)
    else:
        flexion=smooth(.5+(along-.416*length)/7.47)
        distal=smooth(.5+(along-.746*length)/4.09)
        add(pair('ThumbBase',s),influence*(1-flexion))
        add(pair('Thumb',s),influence*flexion*(1-distal))
        add(pair('ThumbTip',s),influence*flexion*distal)
    flex=smooth(.5+(v-root)/(12.54 if r else 10.77))
    add(pair('Hand',s),(1-influence)*(1-flex))
    # Narrow the lateral blend outside the knuckle row. Once separated,
    # fingertips cannot drag vertices belonging to the neighbouring ray.
    scale=(5.33 if r else 4.77)*(1.-.721*smooth((v-root)/9.41))
    station=np.clip((v-root)/np.mean(lengths),0,1)
    center=np.array(spread)[None,:]*(1+(.136 if r else .098)*smooth(station[:,None]/.68))
    distance=((f[:,None]-center)/scale[:,None])**2
    influence4=np.exp(-(distance-distance.min(axis=1,keepdims=True)))
    influence4/=np.sum(influence4,axis=1,keepdims=True)
    for i,key in enumerate(FINGERS):
        weight=influence4[:,i]*flex*(1-influence)
        mid=smooth(.5+(v-root-lengths[i]*.45)/(6.34 if r else 6.43))
        end=smooth(.5+(v-root-lengths[i]*.775)/(4.38 if r else 4.33))
        add(pair(key,s),weight*(1-mid))
        add(pair(key+'Mid',s),weight*mid*(1-end))
        add(pair(key+'Tip',s),weight*mid*end)
def coordinates(p,s,q):
    diff=q*[s,1,1]-p.wrist
    return diff@p.out,diff[:,1],diff@p.down

def nails(p,s):
    # Each nail is a closed cap with a separate socket at the distal joint.
    # The boundary sinks just under the fingertip so it stays seated as it bends.
    from linen import material
    nail=material('Rose nail',(.677,.393,.267),.416,coat=.071)
    tipmat=material('Free edge',(.794,.598,.464),.545,coat=.04)
    root,levels,lengths,radii=pattern(False)
    start,tip,radius=thumb(False)
    axis=unit(tip-start)
    across=unit(np.cross(axis,[1.,.51,0.]))
    dorsal=unit(np.cross(across,axis))
    for j,key in enumerate((*FINGERS,'Thumb')):
        ob=p.actor.piece(pair(key+' nail',s),'Body',pair(key+'Tip',s),'Nails')
        w=radius if j==4 else radii[j]
        def at(a,b,lift):
            d=w*(.274+.996*(1-a)+.164*b*b)
            ang=.641*b*(.84+.16*sin(a*pi))
            if j<4:
                v=root+lengths[j]-d
                bend,fc,crown,h=finger(False,j,v)
                r=sqrt(max(.001,crown*crown-h*h))+lift
                return xyz(p,s,(-bend+1.09*r*cos(ang),fc+r*sin(ang),v))
            along=np.linalg.norm(tip-start)-d
            length=np.linalg.norm(tip-start)
            t=min(length-radius*.93,along)
            rad=radius*(1.329-.386*t/length+.081*np.exp(-((t-length*.49)/1.99)**2))
            r=sqrt(max(.001,rad**2-(along-t)**2))+lift
            return xyz(p,s,start+axis*along+r*(dorsal*cos(ang)+across*sin(ang)))
        rows=[]
        for a in np.linspace(0,1,15):
            rows.append([at(a,b,-.065+.254*(sin(a*pi)**.39)*(1.-b*b)**.52) for b in np.linspace(-1.,1.,16)])
        inner=[[at(a,b,-.234) for b in np.linspace(1.,-1.,16)] for a in np.linspace(0.,1.,15)]
        ob.surface([r+q for r,q in zip(rows,inner)],nail,cap=True)
        ob.tube([at(.899,b,.124) for b in np.linspace(-.794,.794,18)],.081,tipmat,n=6,axis=(0,0,1))
