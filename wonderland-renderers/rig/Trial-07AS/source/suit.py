"""A cutaway coat split at the back. Independent skirt bones control each tail."""
from forms import *
from brocade import surface as finish
from wardrobe import stud,table,trim,stitches

def build(a):
    p=a.pattern
    tweed=finish('Merlot hopsack',(.0453,.0181,.0238),rough=.873,weave=1,sheen=.208)
    face=finish('Pressed merlot',(.0312,.0123,.0176),rough=.873,weave=1,sheen=.145)
    facing=finish('Pressed merlot • Cuff',(.0417,.0163,.0214),rough=.857,weave=1,sheen=.148)
    pipe=finish('Bias piping',(.064,.021,.024),rough=.802,weave=3)
    border=finish('Damask trim',(.181,.089,.035),rough=.672,weave=3)
    garnet=finish('Silk cravat',(.045,.015,.021),rough=.76,weave=3,sheen=.23)
    vest=finish('Honey brocade',(.149,.111,.0686),rough=.848,weave=2,sheen=.114)
    silk=finish('Linen',(.459,.341,.235),rough=.782,weave=3,sheen=.154)
    gold=finish('Old gold',(.238,.151,.068),.877,.402)
    gilt=finish('Gilded edge',(.458,.295,.118),.903,.32)
    patina=finish('Patina',(.113,.066,.029),.749,.338)
    thread=finish('Fawn thread',(.485,.319,.157),.41,.627)
    lining_silk=finish('Merlot lining',(.033,.014,.017),rough=.796,weave=1,sheen=.221)
    soutache=finish('Soutache',(.092,.04,.012),rough=.682,weave=3,sheen=.149)
    seam=('spine',0)
    def clothing(name,part='Waistcoat',binding=seam,category=None):
        return a.piece(name,part,binding,category or part)
    shirt=clothing('Shirt','Shirt')
    from armscye import fit
    panel=table(np.linspace(265,407,42),80,lambda z,t:p.trunk_pt(z,t,2.4+.42*cos(18*t)))
    fit(shirt,panel,grid((42,80)),silk,silk)
    from neckwear import neckwear
    neckwear(p,clothing,silk,garnet,border)
    waist=clothing('Waistcoat')
    def brocade(z,t,h=0):
        k=abs(atan2(sin(t),cos(t)))
        hem=max(0,(283-z)/35)**1.37
        dip=max(0,(z-339)/61)
        off=7.6+.56*cos(t*16)*sin(z*.054)+h
        x,y,v=p.trunk_pt(z,t,off)
        v-=hem*21*max(0,1-abs(k-.296)/.336)+dip*38*max(0,1-k/.637)
        # Support the turned V at the height it actually reaches on the chest.
        # Move the trim and couching with the fabric, leaving the button seats.
        if z>360. and k<.637:
            rx,rf,fc=p.profile(p.trunk,v)
            u=(x-h*sin(t))/(rx+5.1)
            front=fc+(rf+5.1)*sqrt(max(0.,1.-u*u))-8.42*smooth((402.-v)/26.)
            rise=front-y+h*cos(t)
            if rise>-.5:
                lift=rise if rise>.5 else .5*(rise+.5)**2
                y+=lift*smooth((0.531-k)/0.082)
        return np.array([x,y,v])
    import pocket
    pocket.panel(waist,table(np.linspace(248,399,48),128,brocade),brocade,vest,thread,border)
    for z in [248,399]:trim(waist,lambda t:brocade(z,t,.46),1.27,border,140)
    waist.tube([brocade(z,0,.7) for z in range(248,400,3)],1.03,border)
    # Ease both placket rows towards the centre piping where the fixed
    # ring passes the moving panel. Keep the same stations for the skin.
    def placket(z):
        u=max(0.,min(1.,(14.-abs(z-278.))/9.))
        return .044-.013*u*u*(3.-2.*u)
    for side in (1,-1):
        waist.tube([brocade(z,side*placket(z),.77) for z in range(248,400,3)],.36,thread)
    for s in (-1,1):
        # Fold the brocade under the standing collar. Both rows of couching
        # and the velvet edge follow the same V as the vest.
        cut=np.linspace(.0,.691,46)
        waist.surface([[brocade(399-6.64*q,t*s,.46+1.04*sin(pi*q)) for t in cut]
                       for q in np.linspace(0,1,7)],soutache,around=False)
        waist.tube([brocade(398.1,t*s,1.66) for t in cut],.71,thread,n=7)
        waist.tube([brocade(393.9,t*s,1.47) for t in cut],.53,border,n=6)
        for j in range(7):
            for i in range(2):
                if s==1 and (j,i) in ((1,0),(2,0),(2,1),(3,0)):continue
                z=262+j*14
                t=s*(.166+.247*i+(j%2)*.0785)
                waist.wire([brocade(z+4.92*sin(k)*(.707+.29*cos(4*k)),t+.059*cos(k)*(.71+.291*cos(4*k)),1.02) for k in cycles(24)],.267,thread,n=5)
    for i,(z,joint) in enumerate([(260,'Pelvis'),(284,'Spine'),(308,'Spine'),(332,'Chest'),(373,'Chest')]):
        # The stay spans the sternum seam where the vest folds during the bow.
        p.stay(seam,joint,brocade(z,0),7.1 if i==3 else 4.77,11.4 if i==3 else 8.64)
        button=clothing('Waistcoat button %02d'%(i+1),'Waistcoat',joint,'Fasteners')
        stud(button,brocade(z,0,3.2 if i==4 else 3.15 if i==3 else 2.5),3.78,gold,patina,gilt,
             normal=(0.,1.,.42 if i==4 else 0.))
    # The panels separate gradually below the waist. The back vent opens at the tail.
    zone=('tailcoat',0)
    jacket=clothing('Tailcoat','Coat',zone)
    lining=clothing('Coat lining','Coat',zone)
    blocks=np.array(spline([
        (412,.29,10.8,0),(401,.39,12.7,0),(391,.495,12.3,0),(377,.532,14.1,0),
        (360,.477,14.4,0),(335,.361,13,0),(313,.344,12.6,0),(286,.469,12.4,0),
        (264,.598,15.4,0),(242,.711,20.76,0),(224,.824,28.98,0),
        (201,.947,36.2,0),(172,1.151,42.91,0),(145,1.426,45.76,0),(128,1.6,46.21,0),(114,1.731,45.75,0)
    ],4))
    def calc(z,t,h=0,lapel=False):
        t0,off=np.interp(z,blocks[::-1,0],blocks[::-1,1]),np.interp(z,blocks[::-1,0],blocks[::-1,2])
        w,d,f=p.profile(p.trunk,max(z,232))
        off+=9.83*exp(-((z-195)/40.1)**2-((abs(t)-.783)/.738)**2)
        dr=(.58+.021*max(247-z,0))*(cos(8*t)*sin(z*.017)+.49*cos(12*t))
        amount=float(smooth((239-z)/126))
        # Recut the skirts on the same pattern for each side. The front
        # edge hangs lower while the vent returns gently behind the legs.
        X = (w+off+dr+h)*sin(t)
        F = f+(d+off+dr+h)*cos(t)-amount*10.4
        H = z-amount**2*33.8*sin(abs(t)-1.74)+amount**4*17.82*cos(2*t-3.74*np.sign(t))
        # Roll the lapel in over the breast. The facing floats just
        # above the wool. The shaping fades before the collar and studs.
        if F > 0 and 329. < H < 389.:
            wrap = float(smooth((.79 - abs(X)/np.hypot(X,F))/.24))
            roll = float(smooth((H-329.)/24.) * smooth((389.-H)/10.)) * wrap
            ease = (4.65 if lapel else 2.75) * roll
            X -= .62*np.sign(X)*ease
            F -= .78*ease
        if H >= 230:
            return np.array([X,F,H])
        S = lambda q: float(smooth(q))
        front = S((F+66)/41)
        sweep = S((218-H)/26)*S((F-5)/28)
        rear = S((-F-24)/43)*S((181-H)/68)
        tuck = S((7-F)/34)*front*S((181-H)/39)
        x1 = X*(1-.136*sweep-.075*rear-.14*tuck)
        f1 = F+22*S((-F-65)/51)*S((137-H)/59)+9*tuck
        h1 = H-30*S((203-H)/47)*front+rear*(4+8*S((F+116)/29))
        # Sweep the front edge away from each thigh. Hold the lowest button
        # and both lower corners fixed. The lining uses the same expression.
        part = S((f1-28.)/27.)*S((230.-h1)/34.)*S((h1-151.)/28.)
        return np.array([x1*(1.+.043*part),f1-10.*part,h1])
    def interval(z):
        edge=np.interp(z,blocks[::-1,0],blocks[::-1,1])
        vent=.002*float(smooth((274-z)/15))+.256*exp(-((z-231)/22)**2)-.026*float(smooth((204-z)/72))
        return edge,pi-vent
    for s in (-1,1):
        wool_start,silk_start=len(jacket.v),len(lining.v)
        rows=[];inner=[]
        for z,*_ in blocks:
            lo,hi=interval(z)
            # Fit around the solid tail. Ease the new boundary into the back
            # panel without moving the front edge or changing the lapel.
            relief=np.interp(z,[196.,201.,207.,213.,219.,225.,232.,242.,251.,260.,269.,277.,282.],
                               [0.,.132,.277,.342,.385,.418,.439,.435,.404,.354,.248,.085,0.])
            edge=np.linspace(lo,hi,72)
            arc=max(0.,hi-pi+relief)
            theta=s*(edge-arc*smooth((edge-2.28)/(hi-2.28)))
            rows.append([calc(z,t) for t in theta])
            inner.append([calc(z,t,-.914) for t in theta])
        jacket.surface(rows,tweed,around=False)
        # Bind the mating edges at exactly the same coordinates on both
        # layers. Each independently removable panel shares the tail hinges.
        lining.surface(inner,lining_silk,around=False,reverse=True)
        for edge in (0,-1):
            lining.surface([[r[edge],h[edge]] for r,h in zip(rows,inner)],pipe,around=False)
            lining.surface([inner[edge],rows[edge]],pipe,around=False)
        for col in (3,-4):
            lining.tube([(r[col]+1.32*(h[col]-r[col])) for r,h in zip(rows,inner)],.272,pipe,n=6)
        lining.tube([calc(z,2.52*s,-1.23) for z,*_ in blocks],.398,pipe,n=7)
        for k in (0,-1):jacket.tube([r[k] for r in rows],1.29,pipe,n=7)
        jacket.tube(rows[-1],1.13,pipe,n=7)
        jacket.tube([calc(z,2.352*s,.63) for z,*_ in blocks],.73,pipe,n=6)
        jacket.tube([calc(z,2.368*s,.31) for z,*_ in blocks],.29,face,n=5)
        # Both bindings must follow the rear split through the hem. Keep
        # the upper opening for the cotton tail and the front pattern.
        for panel,begin in ((jacket,wool_start),(lining,silk_start)):
            section=np.array(panel.v[begin:])
            x,f,h=section.T
            margin=smooth((197.-h)/7.)*(1.72+.130*np.maximum(0.,196.-h))
            band=smooth((-f-65.)/24.)*smooth((57.-np.abs(x))/43.)
            x+=s*band*margin
            # Ease the split hems towards the backs of the calves over a
            # wider arc. Shorten that arc where it meets the bottom binding.
            ax=np.abs(x)
            span=73.-16.*smooth((149.-h)/52.)
            roll=smooth((span-ax)/(span-13.))*smooth((199.-h)/62.)
            # Round the apex below the cotton tail. Carry both edges of
            # each bound hem together as the independent hinges swing.
            ease=smooth((199.-h)/7.)*smooth((h-175.)/16.)
            corner=smooth((120.-h)/38.)
            x+=s*8.5*(ease*smooth((44.-ax)/30.)+
                      corner*smooth((ax-14.)/25.)*smooth((77.-ax)/32.))
            f+=56.*roll+3.*ease*smooth((45.-ax)/29.)
            h+=7.*smooth((46.-ax)/19.)*smooth((152.-h)/39.)
            h+=3.*smooth((60.-ax)/20.)*smooth((ax-19.)/17.)*smooth((121.-h)/37.)
            panel.v[begin:]=section.tolist()
        for i,(z,joint) in enumerate([(311,'Spine'),(280,'Pelvis'),(241,'Pelvis')]):
            t=(interval(z)[0]+(.208 if z<250 else .238))*s
            p.stay(zone,joint,calc(z,t),10.19,31.16)
            button=clothing(pair('Coat button %02d'%(i+1),s),'Coat',joint,'Fasteners')
            stud(button,calc(z,t,1.86),6.57,gold,patina,gilt,[sin(t),cos(t),.07],.678)
        lapel=clothing(pair('Lapel',s),'Coat',('revers',s))
        for strip in [
            [(410,0.39,0.514,10.46),(405.05,0.48,0.98788,13.3486),(394.75,0.484,0.96536,12.4035),
             (382,0.53,0.99148,7.233),(378,0.494,0.92614,6.12),(375,0.543234,0.70344,5.54)],
            [(380,0.56346,0.70214,4.89),(367.8,0.461,0.775,6.09),(356,0.392,0.629768,6.68),
             (338,0.328,0.473882,4.37),(321,0.315,0.392,2.06),(311,0.345,0.359,1.08)]
        ]:
            rows=[]
            for z,lo,hi,lift in spline(strip,4):
                # Build a rounded roll on each facing, keeping the outer
                # corners and lower seam fitted to the jacket.
                curl=2.55+1.33*smooth((z-316.)/26.)*smooth((404.-z)/19.)
                rows.append([calc(z,(lo*(1-t)+hi*t)*s,lift+curl*sin(t*pi),lapel=True)
                             for t in np.linspace(0,1,14)])
            lapel.surface(rows,face,around=False)
            for k in (0,-1):lapel.tube([row[k] for row in rows],.942,pipe,n=7)
        arm=('arm',s)
        sleeve=clothing(pair('Sleeve',s),'Coat',arm)
        sleeve_rows=np.array(spline([(-17,5),(-12,14),(-6,20.86),(4,24),(26,23.1),(54,22),(69,21.5),
                                     (84,21.84),(107,21.1),(129,19.1),(138.19,17.89)],3))
        def arm_pt(t,g,off=0):
            r=np.interp(t,sleeve_rows[:,0],sleeve_rows[:,1])
            fold=(.41+.92*exp(-((t-72)/23)**2))*(1.1*cos(7*g+t*.15)+.87*sin(11*g+t*.026)+.63*cos(4*g+t*.3))
            # A little ease over the shoulder, fading before the first welt.
            loft=1.55+.38*smooth((-11.-t)/3.)
            r+=loft*smooth((t+16.)/2.)*smooth(-t/7.)*smooth((sin(g)-.4)/.55)
            return p.arm_pt(s,t,g,r-p.profile(p.arm,t)[0]+fold+off)
        sleeve.surface(table(sleeve_rows[:,0],60,arm_pt),tweed,cap=True)
        for t in [1,138]:trim(sleeve,lambda g:arm_pt(t,g,.5),.69,pipe)
        sleeve.tube([arm_pt(t,-1.7,.26) for t in range(4,139,2)],.56,pipe)
        cuff=clothing(pair('Cuff',s),'Coat',arm)
        cuff.surface(table(np.linspace(114,138,13),60,lambda t,g:arm_pt(t,g,1.45)),facing)
        trim(cuff,lambda g:arm_pt(114,g,1.57),.44,pipe)
        trim(cuff,lambda g:arm_pt(138,g,1.57),.738,pipe)
        # Move the stud row along the cuff away from the back fold.
        stud_angle=.18
        for i,t in enumerate((118,126,134)):
            joint=pair('Radius',s)
            pt=arm_pt(t,stud_angle,1.45)
            p.stay(arm,joint,pt,4.25,8.13)
            button=clothing(pair('Sleeve stud %02d'%(i+1),s),'Coat',joint,'Fasteners')
            stud(button,arm_pt(t,stud_angle,2.87),2.72,gold,patina,gilt,[sin(stud_angle)*s,cos(stud_angle),.16])
        inner=clothing(pair('Shirt cuff',s),'Shirt',arm)
        inner.surface(table(np.linspace(114,126.78,12),50,lambda t,g:p.arm_pt(s,t,g,3.58+.39*cos(17*g))),silk)
        trim(inner,lambda g:p.arm_pt(s,126.68,g,3.6),.72,silk)
