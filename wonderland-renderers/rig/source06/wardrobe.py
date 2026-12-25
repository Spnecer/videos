"""Clothes cut from shared rest profiles. Garment ease is added along body sections."""
from forms import *
from linen import material
from brocade import surface as suiting

def stud(part,p,w,gold,shadow,thread,normal=(0,1,0)):
    n=unit(normal)
    axis=unit(np.cross(n,[0,0,1]))
    v=np.cross(axis,n)
    frame=np.array([axis,n,v])
    part.ball(p,[w,w*.46,w],shadow,n=20,k=9,basis=frame)
    part.ball(p+n*w*.28,[.89*w,.47*w,.89*w],gold,n=22,k=9,basis=frame)
    part.wire([p+n*.49*w+(axis*cos(t)+v*sin(t))*.853*w for t in cycles(26)],.088*w,thread,n=6,axis=n)

def table(seq,n,fn):return [[fn(r,t) for t in cycles(n)] for r in seq]
def trim(part,fn,r,m,count=80):
    part.wire([fn(t) for t in cycles(count)],r,m,n=6,axis=(0,0,1))
def stitches(part,fn,m,count=72,r=.213):
    for i in range(count):
        t=tau*(i+.5)/count;dt=tau*.27/count
        part.tube([fn(t-dt),fn(t+dt)],r,m,n=4,axis=(0,0,1))

def alice(a):
    p=a.pattern
    linen=material('Ivory linen',(.598,.448,.303),.78,weave=(2.96,(.879,.699,.504)),grain=.69)
    cotton=material('Dove cotton',(.834,.664,.458),.76,weave=(2.44,(.984,.843,.67)),grain=.59)
    ecru=material('Ecru embroidery',(.82,.683,.499),.62,grain=.2)
    thread=material('Biscuit thread',(.43,.29,.166),.76)
    piping=material('Milk piping',(.93,.794,.61),.65)
    wool=material('Petrol Donegal tweed',(.026,.056,.068),.81,weave=(4.97,(.196,.246,.197)),grain=.83)
    edge=material('Folded selvedge',(.023,.046,.054),.78,weave=(3.96,(.164,.202,.156)),grain=.73)
    flax=material('Dry flax stitch',(.117,.134,.099),.85)
    gold=material('Warm vermeil',(.816,.463,.119),.274,.788,coat=.14)
    patina=material('Bronze',(.223,.104,.032),.498,.54)
    seam=('spine',0)
    def shirt(name,binding=seam):return a.piece(name,'Blouse',binding,'Shirt')
    bodice=shirt('Shirt')
    def fn(z,t,lift=0):
        k=abs(atan2(sin(t),cos(t)))
        extra=np.interp(z,[527,540,556,597,630,647,654],[.55,.91,4.2,5.94,6.34,4.06,3.45])
        folds=(.81*cos(t*18+.29*sin(t*3)*cos(z*.057))+.42*cos(t*31)*sin(.074*z))*(.36+.64*min(1,k))
        gather=sum(1.94*exp(-((k-u)/.042)**2) for u in [.235,.366,.518])
        tuck=.23+.77*float(smooth((z-532)/22))
        v=p.trunk_pt(z,t,extra+tuck*(folds+gather+lift))
        v[2]+=float(smooth((523-z)/15))*(7.3*(1-cos(t)**2)+1.04*cos(12*t))
        return v
    levels=np.linspace(508,653,68)
    bodice.surface(table(levels,156,fn),linen)
    # Placket and pin tucks follow the very same profile as the shirt beneath.
    bodice.surface([[fn(z,t,1.14) for t in np.linspace(-.11,.11,11)] for z in levels],cotton,around=False)
    for s in (-1,1):
        for t,rad,m in [(.109,.54,thread),(.214,.77,ecru),(.366,.85,cotton),(.52,.61,ecru),(.96,.43,thread),(2.34,.59,thread)]:
            bodice.tube([fn(z,t*s,1.18 if t<.16 else .37) for z in levels],rad,m,n=7)
    trim(bodice,lambda t:fn(509,t,1.38),.88,cotton,148)
    stitches(bodice,lambda t:fn(512,t,1.86),ecru,108,.32)
    collar=shirt('High collar')
    def neck(z,t,h=0):
        w,f,_=p.profile(p.trunk,z)
        size=4.+.91*cos(24*t)+.47*sin(z*.58)*cos(3*t)
        return p.trunk_pt(z,t,size+h)
    collar.surface(table(np.linspace(648,667,14),104,neck),linen)
    # Turned collar with a scalloped border and hand-stitched eyelets.
    def scallop(t,u,h=0):
        k=cos(t*14)
        return neck(660.1+u*(8.1+2.35*k),t,1.31+u*(1.9+.74*k)+h)
    collar.surface([[scallop(t,u) for t in cycles(168)] for u in np.linspace(0,1,7)],cotton)
    trim(collar,lambda t:scallop(t,.99,.31),.72,ecru,196)
    for t in cycles(14):
        collar.wire([scallop(t+.119*cos(k),.55+.315*sin(k),.69) for k in cycles(22)],.39,ecru,n=5)
    for z in (649,654,665):trim(collar,lambda t:neck(z,t,.55),.92,ecru,108)
    for k in (-1,1):
        trim(collar,lambda t:neck(667.8+k*2.39*cos(17*t),t,1.07),.63,cotton,204)
    for i,z in enumerate([657,645,622,600,578]):
        button=shirt('Shirt stud %02d'%(i+1))
        stud(button,neck(z,0,2.65) if i==0 else fn(z,0,2.34),3.83,gold,patina,piping)
    for s in (-1,1):
        bind=('arm',s)
        part=shirt(pair('Gathered sleeve',s),('sleeve',s))
        # Sleeve crown and cuff path use the shoulder-to-wrist axis, then the
        # armature transfers the upper arm, elbow and forearm deformation.
        sleeve=np.asarray(spline([(-23,5.4),(-18,15.07),(-9,21.56),(6,24.54),(32,24.38),
                            (61,26.95),(78,29.78),(91,29.91),(102,27.42),(108,20.56),(112,14.4)],4))
        def puff(t,g,raise_by=0):
            r=np.interp(t,sleeve[:,0],sleeve[:,1])
            v=1.71*cos(11*g+t*.016+.595*sin(t*.096+g))+.81*sin(16*g-t*.063)+1.06*cos(7*g+.94*sin(t*.103+2*g))
            pinch=.72+1.02*exp(-((t-2)/18)**2)+1.15*exp(-((t-104)/15)**2)
            v=v*pinch+2.36*sin(.34*t+2*g)*exp(-((t-98)/26)**2)+1.18*sin(.26*t+3*g)*exp(-((t-31)/19)**2)
            return p.arm_pt(s,t,g,r-p.profile(p.arm,t)[0]+v+raise_by)
        part.surface(table(sleeve[:,0],84,puff),linen,cap=True)
        for t in (107,):trim(part,lambda g:puff(t,g),.57,ecru,112)
        for g in [-1.4,-1.27,1.33]:
            part.tube([puff(t,g,.41) for t in np.linspace(-2,107,42)],.55,ecru,n=5)
        under=shirt(pair('Undersleeve',s),bind)
        def under_pt(t,g,off=0):
            return p.arm_pt(s,t,g,2.31+.51*cos(21*g)+.61*cos(t*.27+3*g)+off)
        under.surface(table(np.linspace(85,217,40),60,under_pt),cotton)
        for t in [209,216]:
            trim(under,lambda g:under_pt(t,g,.66),.59,thread)
        cuff=shirt(pair('Cuff',s),bind)
        def band(t,g,h=0):
            ease=5.1+.62*cos((t-118)*.22)+.4*sin(5*g+.3*t)+h
            return p.arm_pt(s,t,g,ease)
        cuff.surface(table(np.linspace(105,128,18),60,band),linen)
        for t in [106,124,128]:
            trim(cuff,lambda g:band(t,g,.33),.62,ecru)
        trim(cuff,lambda g:band(129+1.5*cos(16*g),g,.36),.41,piping,144)
        cuff.tube([band(t,.63,.4) for t in range(106,128)],.55,thread)
        studs=shirt(pair('Cufflinks',s),bind)
        for t in (111,122):stud(studs,band(t,.18,.98),2.42,gold,patina,piping)
    belt=a.piece('Waistband','Skirt',seam,'Skirt')
    def belt_pt(z,t,h=0):
        offset=5.36+.57*cos(t*4)*cos(.77*z)+.56*sin(z*.69+1.3*cos(2*t))
        return p.trunk_pt(z,t,offset+h+2.35)
    belt.surface(table(np.linspace(526,555,23),104,belt_pt),wool)
    for z in (526,555):
        trim(belt,lambda t:belt_pt(z,t,.29),1.16,edge,112)
        stitches(belt,lambda t:belt_pt(z+(2 if z<530 else -2),t,.58),flax,94,.283)
    belt.tube([belt_pt(z,0,.49) for z in range(526,556)],.58,edge,n=7)
    skirt(a,wool,edge,flax,ecru,cotton)
    boots(a,thread,gold)

def skirt(a,wool,edge,flax,ecru,cotton):
    p=a.pattern
    linen=material('Petticoat linen',(.64,.474,.30),.81,weave=(1.85,(.94,.76,.53)))
    knit=material('Unbleached stockings',(.68,.57,.45),.85,weave=(2.65,(.92,.78,.62)))
    def panel(name):return a.piece(name,'Skirt',('skirt',0),'Skirt')
    shell=panel('Skirt')
    skirt=spline([(531,36.4,29.3,1.8),(523,43.7,36,3.8),(512,57,51,6.6),
        (495,72.3,65,8.91),(469,90,81,10.38),(427,111,98,13.2),
        (379,131,116,16.3),(324,150,132,19.5),
        (269,170,150,28.2),(223,183,165,29.72),(212,190,171.4,31.4),(183.6,193.61,175,32.8)],3)
    def bell(r,t,lift=0,hem=0):
        z,w,d,amp=r
        h=max(0,(531-z)/354)
        ph=t-.015*sin(3*t)-.021*sin(5*t)-.009*sin(8*t)+.024*(1-h)*sin(4*t)*cos(3*h)
        q=18*ph+pi+.214*sin(6*t)*sin(h*5.2)+.174*sin(2*t)*sin(h*7.7)
        pin=(1.-abs(sin(q*.5)))**1.22
        pleat=-pin*(1.+.135*cos(3*t)*cos(5*h))+.05*cos(q)+.041*cos(2*q)+.033*cos(3*q)
        g=amp*pleat*(1.+.37*h)+1.14*cos(t*8)*cos(h)+.54*cos(31*t)*sin(6*h)+.6*max(0,1-h*5)*cos(32*t)
        fall=19.78*h**1.84*cos(t)+2.28*h**2.12*cos(3*t)+h*(1.74*cos(5*t)+1.59*cos(10*t))
        return [(w+g+lift)*sin(t),(d+g+lift)*cos(t),z-fall-hem]
    shell.surface(table(skirt,324,bell),wool)
    turn=panel('Skirt hem')
    turn.surface(table(skirt[-5:],324,lambda r,t:bell(r,t,1.37)),edge)
    turn.surface(table([1.37,0,-1.37,-2.61],280,lambda d,t:bell(skirt[-1],t,d,-.51*(d-1)**2)),edge)
    for r in [skirt[-1],skirt[-5]]:
        trim(turn,lambda t:bell(r,t,1.4),1.07,edge,280)
    for r,h in [(skirt[-5],2.42),(skirt[-1],-2.08)]:
        stitches(turn,lambda t:bell(r,t,1.91,h),flax,210,.336)
    lining=panel('Petticoat')
    def beneath(r,t,d=0,h=0):
        k=max(0,(531-r[0])/354)
        return bell(r,t,-5.7-6*k+k*(1.8*cos(22*t)+1.2*cos(52*t)+1.62*cos(78*t))+d,
                    12.96*k+k*(1.73*cos(16*t)+1.96*cos(28*t)+1.21*cos(44*t))+h)
    lining.surface(table(skirt,280,beneath),linen)
    lace=panel('Lace edging')
    for k in (-1,1):
        trim(lace,lambda t:beneath(skirt[-1],t,.28,2.1+2.25*k*cos(110*t)),.637,ecru,550)
    trim(lace,lambda t:beneath(skirt[-1],t,.18,4.52+1.49*cos(55*t)),.678,cotton,385)
    stitches(lace,lambda t:beneath(skirt[-1],t,.25,4.51+1.3*cos(t*110)),ecru,220,.546)
    for t in cycles(132):
        lace.wire([beneath(skirt[-1],t+.023*cos(v),.51+.7*cos(v),1.01+5.25*sin(v)) for v in cycles(14)],.564,ecru,n=5)
    for s in (-1,1):
        zone=('leg',s)
        bloom=a.piece(pair('Bloomers',s),'Foundations',zone,'Pantalettes')
        def pt(z,t):
            k=np.interp(z,[288,302,325,383,451,479],[3.3,9.12,12.3,8.1,4.2,3.67])
            return p.leg_pt(s,z,t,k+1.46*cos(16*t)*exp(-((z-307)/22)**2))
        bloom.surface(table(np.linspace(288,478,30),48,pt),linen)
        trim(bloom,lambda t:pt(290+1.03*cos(22*t),t),1.16,cotton,84)
        sock=a.piece(pair('Stocking',s),'Foundations',zone,'Stockings')
        sock.surface(table(np.linspace(50,331,33),72,
            lambda z,t:p.leg_pt(s,z,t,2.1+.31*cos(32*t))),knit)
        trim(sock,lambda t:p.leg_pt(s,323,t,2.48),1.4,cotton)

def boots(a,thread,gold):
    p=a.pattern
    hide=material('Waxed umber leather',(.128,.093,.069),.59,grain=.97,coat=.063)
    counter=material('Cordovan quarter',(.07,.046,.031),.50,grain=.49,coat=.053)
    welt=material('Sole leather',(.029,.016,.009),.66,grain=.44)
    lace=material('Waxed cord',(.125,.078,.042),.6,grain=.29)
    dark=material('Eyelet core',(.013,.006,.003),.64)
    def power(x,n):return (1 if x>=0 else -1)*abs(x)**n
    for s in (-1,1):
        def boot(name):return a.piece(pair(name,s),'Boots',('leg',s),'Boots')
        def pt(x,d,z):return np.array([s*(p.ankle[0]+x),d,z])
        def last(r,t,h=0):
            z,w,heel,tip,e=r
            q=power(cos(t),e)
            l=(tip+heel)*.5+q*((tip-heel)*.5+h)
            fold=1.09*exp(-((z-61)/18)**2)*sin(.49*(85-z)+4*t)
            fade=exp(-((z-88)/6)**2)
            w+=fold+.67*cos(4*t)*fade
            l+=fold*.69*cos(t)
            z+=fade*(1.34*cos(3*t+.51)+.55*sin(6*t))
            u=max(0,min(1,(40-z)/26))
            z+=u*(5.6*exp(-((l-17)/17)**2)+2.42*exp(-((l-80)/13)**2))
            w*=1+u*(.081*q-.076*exp(-((l-13)/14)**2))
            return pt(power(sin(t),e)*(w+h),l,z)
        shaft=spline([(90,19,-18,18,.95),(87,20,-20,20,.96),(75,18.3,-17,17,.94),
            (60,17.4,-16.5,17.3,.96),(48,19.5,-19,20,.95),(41,20,-21,25,.89),
            (31,21.5,-23,41,.85),(25,22.2,-23.8,65,.83),(21,23.41,-23,77,.81),
            (12,23.81,-22.3,83,.78),(7,23.41,-22,83.5,.76),(4,23.84,-22,83.6,.76)],3)
        upper=boot('Boot')
        upper.surface(table(shaft,60,last),hide)
        for r,lift,w,m in [(shaft[0],.25,1.34,counter),(shaft[3],.1,.61,counter),(shaft[0],-1.42,1.47,welt)]:
            trim(upper,lambda t:last(r,t,lift),w,m)
        sole=boot('Sole')
        base=spline([(5.6,24.33,-22,84,.76),(4.8,25,-22.8,85,.76),(1.8,25,-22.8,85,.76),(.05,24.3,-22,84,.76)],3)
        sole.surface(table(base,66,last),welt,cap=True)
        trim(sole,lambda t:last(base[1],t,.22),.9,lace,90)
        stitches(sole,lambda t:last(base[2],t,.91),thread,68,.29)
        heel=spline([(10,18,-22,8,.53),(5,18,-21.5,7,.54),(.02,17.3,-21,6,.56)],3)
        sole.surface(table(heel,44,lambda r,t:pt(power(sin(t),r[4])*r[1],(r[2]+r[3])/2+(r[3]-r[2])*.5*power(cos(t),r[4]),r[0])),welt,cap=True)
        quarters=boot('Leather panels')
        for side in (-1,1):
            for d,m,w in [(1.98,counter,.55),(1.91,thread,.193),(2.86,counter,.56),(2.91,thread,.21)]:
                quarters.tube([last(r,side*d,.43) for r in shaft],w,m,n=6,axis=(1,0,0))
            quarters.surface([[last(r,side*t,.86) for t in (.19,.24,.31,.38,.45,.51)] for r in shaft[:19]],counter,around=False)
        quarters.tube([last(shaft[int(21+10*t*t)],t,.43) for t in np.linspace(-.97,.97,37)],.54,counter)
        eye=boot('Boot eyelets')
        holes=[]
        for i in [5,8,11,14,16,18]:
            pair_pts=[]
            for q in (-1,1):
                center=last(shaft[i],q*.302,1.53)
                eye.wire(circle(center,1.53,1.45,14),.45,gold,n=6)
                eye.ball(center,(.93,.84,.92),dark,n=8)
                pair_pts.append(last(shaft[i],q*.303,2.4))
            holes.append(pair_pts)
        laces=boot('Bootlaces')
        for i in range(len(holes)-1):
            for j in (0,1):
                f,b=holes[i][j],holes[i+1][1-j]
                laces.tube([f,(f+b)/2+[0,1.61+1.12*j,0],b],1.03,lace,n=6,k=4)
        knot=pt(1,24,80)
        laces.ball(knot,(3.12,2.2,2.7),lace,n=12)
        for k in (-1,1):
            def loop(x,y,z):return knot+[s*k*x,y+.46*x*(k<0),z]
            laces.tube([loop(x,y,z) for x,y,z in [(0,0,0),(8,2,4.8),(15,2,2),(18.1,3,-7.8),(13,3,-8.6),(6,2,-2),(0,0,0)]],
                       1.28,lace,k=4)
            laces.tube([loop(x,y,z) for x,y,z in [(0,1.8,0),(4,2,-3),(7,2,-11),(6,3,-18),(7,4,k*3-21)]],.94,lace,k=4)
            laces.tube([knot,holes[0][int(k>0)]],.87,lace)

def build(a):
    if a.rabbit:
        import suit
        suit.build(a)
        import timepiece
        timepiece.build(a)
    else:alice(a)
