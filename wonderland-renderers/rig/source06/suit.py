"""A cutaway coat split at the back. Independent skirt bones control each tail."""
from forms import *
from brocade import surface as finish
from wardrobe import stud,table,trim,stitches

def build(a):
    p=a.pattern
    tweed=finish('Merlot hopsack',(.071,.023,.032),rough=.82,weave=1,sheen=.26)
    face=finish('Pressed merlot',(.081,.022,.035),rough=.78,weave=1,sheen=.23)
    pipe=finish('Bias piping',(.102,.029,.032),rough=.74,weave=3)
    border=finish('Damask trim',(.33,.171,.071),rough=.59,weave=3)
    garnet=finish('Silk cravat',(.052,.012,.018),rough=.67,weave=3,sheen=.28)
    vest=finish('Honey brocade',(.268,.193,.099),rough=.84,weave=2,sheen=.15)
    silk=finish('Linen',(.778,.619,.438),rough=.75,weave=3,sheen=.19)
    gold=finish('Old gold',(.462,.236,.065),.818,.348)
    gilt=finish('Gilded edge',(.857,.527,.234),.82,.31)
    patina=finish('Patina',(.228,.134,.061),.74,.35)
    thread=finish('Fawn thread',(.721,.522,.257),.29,.53)
    seam=('spine',0)
    def clothing(name,part='Waistcoat',binding=seam,category=None):
        return a.piece(name,part,binding,category or part)
    shirt=clothing('Shirt','Shirt')
    shirt.surface(table(np.linspace(265,407,42),80,lambda z,t:p.trunk_pt(z,t,2.4+.42*cos(18*t))),silk)
    collar=clothing('Collar','Shirt')
    collar.surface(table(np.linspace(394,422,21),84,lambda z,t:p.trunk_pt(z,t,4.3+.38*cos(21*t))),silk)
    trim(collar,lambda t:p.trunk_pt(420,t,5.54),.77,silk)
    for s in (-1,1):
        block=spline([(419,.497,1.28,13),(415,.345,1.16,15.2),(405,.085,.873,17.4),(397,.061,.718,14),(390,.158,.39,11)],5)
        collar.surface([[p.trunk_pt(z,t*s,off+1.84*sin(pi*i)) for i,t in zip(np.linspace(0,1,16),np.linspace(lo,hi,16))]
                        for z,lo,hi,off in block],silk,around=False)
    waist=clothing('Waistcoat')
    def brocade(z,t,h=0):
        k=abs(atan2(sin(t),cos(t)))
        hem=max(0,(283-z)/35)**1.37
        dip=max(0,(z-339)/61)
        off=7.6+.56*cos(t*16)*sin(z*.054)+h
        x,y,v=p.trunk_pt(z,t,off)
        v-=hem*21*max(0,1-abs(k-.296)/.336)+dip*38*max(0,1-k/.637)
        return np.array([x,y,v])
    waist.surface(table(np.linspace(248,399,48),128,brocade),vest)
    for z in [248,399]:trim(waist,lambda t:brocade(z,t,.46),1.27,border,140)
    waist.tube([brocade(z,0,.7) for z in range(248,400,3)],1.03,border)
    waist.tube([brocade(z,.044,.77) for z in range(248,400,3)],.55,thread)
    waist.tube([brocade(z,-.044,.77) for z in range(248,400,3)],.55,thread)
    for s in (-1,1):
        for j in range(7):
            for i in range(2):
                z=262+j*14
                t=s*(.166+.247*i+(j%2)*.0785)
                waist.wire([brocade(z+4.92*sin(k)*(.707+.29*cos(4*k)),t+.059*cos(k)*(.71+.291*cos(4*k)),1.02) for k in cycles(24)],.365,thread,n=5)
    buttons=clothing('Waistcoat buttons')
    for z in [260,284,308,332,349]:stud(buttons,brocade(z,0,2.5),3.7,gold,patina,gilt)
    wrap=clothing('Neck ribbon','Shirt')
    wrap.surface(table(np.linspace(390,404,13),96,lambda z,t:p.trunk_pt(z,t,11.3+.64*cos(t*5+z*.87))),garnet)
    bow=clothing('Cravat','Shirt')
    bow.ball([0,57.5,399],[8.73,7.32,11.1],garnet,n=32)
    for s in (-1,1):
        pts=spline([(5,57,401,4),(12,59,400,6.93),(19,57.3,394,7.27),(21,54,387,7.23),(16,54,382,5.67),(11,54,390,3.36),(6,56,399,2.1)],4)
        bow.tube([(s*x,y,z) for x,y,z,r in pts],[r for x,y,z,r in pts],garnet,n=20,aspect=.79)
        ends=spline([(4,57,398,3),(8,58,389,4.6),(12,62,382,4.85),(14,65,371,4.23),(13,67,363,.53)],4)
        bow.tube([(s*x,y,z) for x,y,z,r in ends],[r for x,y,z,r in ends],garnet,n=16,aspect=.67)
    # The panels separate gradually below the waist. The back vent opens at the tail.
    zone=('tailcoat',0)
    jacket=clothing('Tailcoat','Coat',zone)
    blocks=np.array(spline([
        (412,.29,10.8,0),(401,.39,12.7,0),(391,.495,12.3,0),(377,.532,14.1,0),
        (360,.449,14.4,0),(335,.257,13,0),(313,.188,12.6,0),(286,.276,12.4,0),
        (264,.389,13.2,0),(242,.553,19.5,0),(224,.698,30.34,0),
        (201,.917,35.9,0),(172,1.029,38.42,0),(145,1.173,41.2,0),(128,1.363,43,0),(112,1.606,43.7,0)
    ],4))
    def calc(z,t,h=0):
        t0,off=np.interp(z,blocks[::-1,0],blocks[::-1,1]),np.interp(z,blocks[::-1,0],blocks[::-1,2])
        w,d,f=p.profile(p.trunk,max(z,232))
        dr=(.39+.015*max(247-z,0))*(cos(8*t)*sin(z*.017)+.49*cos(12*t))
        amount=float(smooth((239-z)/126))
        return np.array([(w+off+dr+h)*sin(t),f+(d+off+dr+h)*cos(t)-amount*10.4,
                         z-amount**2*24*sin(abs(t)-1.76)+amount**4*9.2*cos(2*t-3.4*np.sign(t))])
    def interval(z):
        edge=np.interp(z,blocks[::-1,0],blocks[::-1,1])
        vent=.002*float(smooth((274-z)/15))+.256*exp(-((z-231)/22)**2)-.026*float(smooth((204-z)/72))
        return edge,pi-vent
    for s in (-1,1):
        rows=[]
        for z,*_ in blocks:
            lo,hi=interval(z)
            rows.append([calc(z,t*s) for t in np.linspace(lo,hi,72)])
        jacket.surface(rows,tweed,around=False)
        for k in (0,-1):jacket.tube([r[k] for r in rows],1.29,pipe,n=7)
        jacket.tube(rows[-1],1.13,pipe,n=7)
        jacket.tube([calc(z,2.352*s,.63) for z,*_ in blocks],.73,pipe,n=6)
        jacket.tube([calc(z,2.368*s,.31) for z,*_ in blocks],.29,face,n=5)
        buttons=clothing(pair('Coat buttons',s),'Coat',zone)
        for z in (311,280,244):
            t=(interval(z)[0]+.249)*s
            stud(buttons,calc(z,t,2.15),6.47,gold,patina,gilt,[sin(t),cos(t),.086])
        lapel=clothing(pair('Lapel',s),'Coat',zone)
        for strip in [
            [(409,.57,.621,1),(402,.537,1.265,2.18),(393,.443,1.136,3.54),(381,.453,1.05,4.55),
             (374,.466,1.049,5.13),(370,.66,.852,4.21)],
            [(376,.56,.63,4.81),(363,.437,.953,3.3),(355,.41,.82,4.4),
             (338,.32,.563,3.43),(321,.312,.387,1.91),(311,.345,.359,1.08)]
        ]:
            rows=[]
            for z,lo,hi,lift in spline(strip,4):
                rows.append([calc(z,(lo*(1-t)+hi*t)*s,lift+2.55*sin(t*pi)) for t in np.linspace(0,1,14)])
            lapel.surface(rows,face,around=False)
            for k in (0,-1):lapel.tube([row[k] for row in rows],.917,pipe,n=7)
        arm=('arm',s)
        sleeve=clothing(pair('Sleeve',s),'Coat',arm)
        sleeve_rows=np.array(spline([(-17,5),(-12,14),(-6,20.86),(4,24),(26,23.1),(54,22),(69,21.5),
                                     (84,21.84),(107,21.1),(128,18.91),(134,17.63)],3))
        def arm_pt(t,g,off=0):
            r=np.interp(t,sleeve_rows[:,0],sleeve_rows[:,1])
            fold=(.35+.61*exp(-((t-72)/23)**2))*(1.1*cos(7*g+t*.15)+.87*sin(11*g+t*.026)+.63*cos(4*g+t*.3))
            return p.arm_pt(s,t,g,r-p.profile(p.arm,t)[0]+fold+off)
        sleeve.surface(table(sleeve_rows[:,0],60,arm_pt),tweed,cap=True)
        for t in [1,130]:trim(sleeve,lambda g:arm_pt(t,g,.5),.69,pipe)
        sleeve.tube([arm_pt(t,-1.7,.26) for t in range(4,132,2)],.56,pipe)
        cuff=clothing(pair('Cuff',s),'Coat',arm)
        cuff.surface(table(np.linspace(111,135,13),60,lambda t,g:arm_pt(t,g,1.45)),face)
        for t in (111,134):trim(cuff,lambda g:arm_pt(t,g,1.57),.738,pipe)
        for t in (115,124,133):
            stud(cuff,arm_pt(t,.562,2.87),2.72,gold,patina,gilt)
        inner=clothing(pair('Shirt cuff',s),'Shirt',arm)
        inner.surface(table(np.linspace(114,143,12),50,lambda t,g:p.arm_pt(s,t,g,3.58+.39*cos(17*g))),silk)
        trim(inner,lambda g:p.arm_pt(s,142,g,3.6),.72,silk)
