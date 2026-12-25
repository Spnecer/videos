"""A mirrorable coiffure with loose curls, a separate barrette and a native strand groom."""
from forms import *
from fibre import _paint as paint,_fibres
from math import acos

def build(a):
    spec=a.spec
    spec['Hair']=('Head',np.array([0.,-37,788]),np.array([0.,-43,818.]))
    locks=a.piece('Hair','Hair','Hair','Hairstyle')
    core=[paint('Coffee undercoat',(.082,.019,.005),.69,sheen=.22,texture=.5),
          paint('Auburn curls',(.214,.061,.013),.632,sheen=.24,texture=.52),
          paint('Walnut curl',(.284,.098,.021),.651,sheen=.22,texture=.47)]
    colors=[(.049,.011,.002),(.11,.026,.008),(.168,.046,.013),(.234,.076,.022),
            (.303,.106,.034),(.438,.186,.059),(.64,.322,.127)]
    hues=[paint('Copper filament '+str(j),c,.55,sheen=.21) for j,c in enumerate(colors)]
    rng=np.random.default_rng(81425)
    buckets={}
    def add_lock(p,kind,count=136,volume=.83,frizz=1,clump=locks):
        cp=np.asarray(spline(p,4))
        path=cp[:,:3].copy()
        # Sweep the front locks away from the pinna on each side.
        tuck=np.exp(-((path[:,2]-724)/22.6)**2)*smooth((path[:,1]+38)/46)
        path[:,1]-=17.71*tuck
        path[:,0]-=1.94*tuck
        lower=smooth((704-path[:,2])/103)
        path[:,1]-=lower*(11+smooth((path[:,1]+75)/40)*27)
        path[:,0]*=1+.12*lower
        bend=(path[:,2]-680.)*.064+kind*.39+path[0,0]*.064
        cascade=smooth((727.-path[:,2])/80)
        path[:,0]+=cascade*(8.69*np.sin(bend)+3.36*np.sin(1.88*bend))
        path[:,1]+=cascade*(6.4*np.cos(bend)-3.4*np.sin(2.42*bend))
        # Keep a fall of curls down the back, even with the neck turned.
        path[:,1]+=smooth((636.-path[:,2])/85)*25.0
        # The crown parts in small bundles with alternating curvature.
        u=np.linspace(0,1,len(path))
        away=smooth((path[:,2]-746)/38)*np.sin(pi*u)
        path[:,0]+=4.25*away*np.sin(21*u+kind)
        path[:,2]+=3.45*away*np.cos(18*u+kind*1.9)
        if path[-1,2]<626:
            fall=np.linspace(0,1,len(path))
            u=smooth((fall-.87)/.13)
            phase=4.25*u+.096*path[-1,0]
            path[:,0]+=8.5*u*np.sin(phase)
            path[:,1]+=8.8*u*np.cos(phase)
            path[:,2]+=8.7*u*u
            cp[:,3]*=(1-.819*u*u)
        tangent=unit(np.gradient(path,axis=0))
        v=[unit(np.cross(tangent[0],(0,1,0)))]
        for t in tangent[1:]:v.append(unit(v[-1]-t*np.dot(t,v[-1])))
        v=np.asarray(v);w=np.cross(tangent,v)
        t=np.linspace(0,1,len(path))
        a=np.arange(18)[:,None]*tau/18
        # Irregular longitudinal furrows create a strand pattern at browser resolution.
        size=np.maximum(cp[:,3],.09)
        groove=(.77+.06*np.sin(7*a+.9*t)+.073*np.cos(5*a-1.6*t))*size
        ang=a+.48*np.sin(t*3.28)
        shell=path[None]+(np.cos(ang)[:,:,None]*v+volume*np.sin(ang)[:,:,None]*w)*groove[:,:,None]
        for s in (-1,1):
            reflect=np.array([s,1,1])
            clump.surface(shell.transpose(1,0,2)*reflect,core[kind],cap=True)
            for j in (0,4,8,12,16):
                q=shell[j,::2]*reflect
                if len(q)>3:
                    clump.tube(q,np.maximum(.05,np.minimum(.38,size[::2]*.08)),hues[2+(j//4+kind)%4],n=4)
        g=lambda:rng.uniform(size=(count,1))
        phase=t[None,:]
        wild=(g()<.117)
        a0=tau*g();n=tau*g()
        span=(.779+g()*.443)*size
        freq=g()*8.9+4
        amplitude=(g()*3.43+1.12+wild*7.82)*frizz
        curl=a0+(g()-.49)*1.31*phase+.231*np.sin(freq*phase+n)+.042*np.sin(40*phase+a0)
        ripple=(np.sin(n+phase*freq)+.097*np.cos(33*phase+a0)+.084*np.sin(16*phase+n))
        d=span+amplitude*(.22+.78*np.sin(pi*phase)**.78)*ripple+wild*frizz*5.*np.sin(pi*phase)
        d+=rng.normal(0,.134,size=d.shape)
        curves=path+(np.cos(curl)[:,:,None]*v+volume*np.sin(curl)[:,:,None]*w)*d[:,:,None]
        radii=(.057+.109*g())*np.minimum(1,np.minimum(.38+9*t,.065+(1-t)*7))
        tones=np.clip(np.round(rng.normal([2.24,3.2,3.78][kind],1.45,count)),0,6)
        for tone in range(7):
            mask=tones==tone
            if not np.any(mask):continue
            bits=buckets.setdefault((clump,len(path),tone),[[],[]])
            for s in (-1,1):
                bits[0].append(curves[mask]*[s,-1,1]*U)
                bits[1].append(radii[mask]*U)
    def scalp(t,x):
        theta=t*min(2.35,.728+.593*acos(max(-1,min(1,cos(x)))))
        return (66.1*sin(x)*sin(theta),-3+68.2*cos(x)*sin(theta),751.5+70.8*cos(theta))
    locks.surface([[scalp(t,x) for x in cycles(104)] for t in np.linspace(.005,1,36)],core[0])
    # Back of the head, underneath tier, waterfall, and loose flyaway coils.
    for j in range(13):
        b=(j+.37)/13*1.46
        x=sin(b)*66;d=-5-cos(b)*65
        length=551+23*cos(3.75*b+.9)+rng.uniform(-12,10)
        end=13+j*6.92
        phase=j*1.615
        knots=[(3+17*sin(b),-22,814,11),(x*.72,-9+d*.74,793,15.2),
               (x,d,754,15.9),(x+3.46*sin(phase),d-4,709,16)]
        for k in range(9):
            t=(k+1)/9
            knots.append((x*(1-t)+end*t+(7.6+3*t)*sin(phase+k*1.427),
                d*(1-t)+(-65-16.5*cos(b))*t+7.61*cos(phase+1.55*k),
                709-t*(709-length),15.8-14.4*t**3))
        add_lock(knots,j%3,134,.94)
    # Parting, crown and side sweeps are made on one half of the head only.
    for j in range(9):
        t=j/8
        phase=t*3.4
        x=63+5*t
        zf=720-28*t
        knots=[(.58,43-76*t,814+6.6*sin(t*pi),4.35+3*t),
            (16+4*t,53-75*t,806+11.3*sin(t*pi),8.7+1.9*t),
            (36.67+2*t,49-67*t,795+11.5*sin(t*pi),10.84),
            (52+6*sin(phase*.91),37-68*t,778+10.9*sin(phase),12.86),
            (x+2.55*sin(t*9),26-52*t,765+6.6*sin(t*7),10.81),
            (66+3.72*cos(t*7),10-54*t,748+6*sin(phase),10.56),
            (66.1+4*sin(phase*3.5),-11-34*t,725+6*sin(t*7),9.8),
            (63+8.8*sin(phase),-28-25*t,zf,8.52)]
        if j<3:knots+=[(68+4*t,-31,674,5.3),(78,-36,661,1.77)]
        else:
            for k in range(7):
                u=(k+1)/7
                knots.append((66+11.7*sin(k*1.57+j)+u*11,-41-22*u+9.1*sin(j+k*1.43),zf-u*(148+24*cos(j)),10*(1-u*u)+.37))
        add_lock(knots,2 if j in [0,5] else j%2,241,.87,1.04)
    for j in range(11):
        z=758-(j%4)*14
        x=60+4*cos(j);w=rng.uniform(3.2,6.5)
        knots=[(x,16-3*j,z,w),(65+6*sin(j),5-4*j,z-19,w*1.18),(69+5*cos(2*j),-6-4*j,z-39,w)]
        for k in range(8):
            t=k/7
            knots.append((71+11.5*cos(1.38*k+j*1.55)+t*18,-19-46*t+14.2*cos(1.4*k+j),
                          z-51-t*(146+16*sin(1.5*j)),w*(1-t)**.38+.17))
        add_lock(knots,1+j%2,63,.93,1.39)
    # Shorter swept locks wrap from the centre part towards the clip.
    for j in range(5):
        d=j/4
        knots=[(.95,43-10*d,812.9+1.45*j,1.8),
               (12+2*j,51.57-7*d,812.4-1.6*j,4.23),
               (24+2.6*j,55.3-9*d,794.7+3.46*j,4.78),
               (39+3*j,50-8*d,785.7+3.19*j,5.25),
               (53+3.1*j,43-8*d,776.5+1.68*j,5.8),
               (64+2*j,35-7*d,769.5-j,5.96),
               (67.4+1.67*j,25-7*d,758-4*j,6.71),
               (66+2.7*j,14-6*d,750-3*j,4.98),
               (62+1.6*j,11-7*d,746-3*j,.21)]
        add_lock(knots,[1,1,0,2,1][j],75,.915,.64)
    for j in range(3):
        knots=[(59,32-8*j,777+4*j,1.68),(71,21-5*j,761+2*j,4.1),(74,10-5*j,747-3*j,3.8),
               (69,-6-4*j,735-2*j,3.3),(62,-12-6*j,728-2*j,1.37)]
        add_lock(knots,2-j%2,47,.88,.86)
    # Wisps travel in loose, coherent groups instead of tracing the heavy locks.
    for j in range(11):
        x=63+j*.81
        d=23.52-j*6.92
        z=763-3*j
        knots=[(x-12,d+5,z+13,1.4),(x,d,z,1.34)]
        for k in range(11):
            t=(k+1)/11
            knots.append((x+t*26+13.8*sin(1.37*k+.97*j),d-48*t+8.8*sin(k*1.72+j),
                          z-t*(210+19*cos(2.27*j)),1.19*(1-t*t)+.18))
        add_lock(knots,j%3,17,.9,1.16)
    for (clump,k,tone),(xyz,radii) in buckets.items():
        clump.link(_fibres('Sienna strands '+str(tone),np.concatenate(xyz),np.concatenate(radii),hues[tone]))
    # Ornamental asymmetry belongs to the removable prop layer.
    clip=a.piece('Hair clip','Props','Hair','Hairstyle')
    gold=paint('Gilt',(.703,.361,.056),.206,.91)
    bronze=paint('Burnished',(.415,.155,.037),.33,.79)
    shine=paint('Gilt pearls',(.956,.624,.214),.217,.935)
    def pin(u,z,h=0):return np.array([-67.8+.645*u-.746*h,50.39+.72*u+.697*h,771.27+z])
    clip.tube([pin(x,z,-2.36) for x,z in [(-14,12),(-11,1),(3,-7),(12,-7)]],1.14,bronze,k=5)
    clip.tube([pin(-12,10),pin(-7,8,-9),pin(6,-6,-12),pin(12,-10)],1.26,bronze,k=4)
    for pts,r,m in [
        ([(-13,11),(-7,15),(-3,12),(-2,7),(4,5),(5,1),(12,-4),(14,-10),(8,-13),(3,-10),(-1,-10),(-6,-6),(-12,-5),(-12,1),(-16,4)],1,gold),
        ([(-12,1),(-11,7),(-7,7),(-5,12),(-3,9),(-6,4),(-9,-2),(-7,-3),(-4,1),(1,5),(3,2),(-1,1),(-6,-4),(-10,-5)],.8,shine),
        ([(-6,-6),(-2,-4),(1,-7),(5,-7),(5,-3),(3,0),(7,-2),(11,-6),(11,-9),(8,-9),(5,-4),(1,0),(-2,-3)],.82,shine)]:
        clip.wire([pin(x,z,.51) for x,z in pts],r,m,n=8,k=4)
    for x,z in [(-12,5),(-9,2),(-5,3),(-1,-1),(4,-4),(10,-8)]:
        clip.ball(pin(x,z,1.1),(1.24,1.24,1.24),shine,n=10)
