"""Neutral faces. Curve profiles, gaze centres and fitting axes are all in bind space."""
from forms import *
from fibre import _paint as paint,_merge as merge,_ell as egg,coat_fur
from linen import material
import random

def eye(a,s,rabbit=False):
    key=pair('Eye',s)
    ctr=np.array(a.spec[key][1])
    white=paint('Shell white',(.774,.677,.521),.29,coat=.19)
    rim=paint('Hazel rim',(.045,.013,.004),.29,coat=.23)
    iris=paint('Amber iris',(.253,.087,.019),.245,coat=.42)
    pupil=paint('Pupil',(.008,.003,.0019),.164,coat=.39)
    glow=paint('Window light',(1,.969,.902),.195)
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.84
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.954,.868,1)
    ob=a.piece(key,'Body',key,'Eyes')
    radius=11.14 if rabbit else 14.27
    ob.ball(ctr,(radius,)*3,white,n=48,k=28)
    front=unit((.294*s if rabbit else -.017*s,1,.057))
    across=unit(np.cross(front,[0,0,1]))
    above=np.cross(across,front)
    size=8.09 if rabbit else 6.66
    def where(u,v,off):
        return ctr+front*(sqrt(max(.001,radius*radius-u*u-v*v))+off)+across*u+above*v
    for fac,lift,m in [(1,.11,rim),(.848,.185,iris),(.612,.261,pupil)]:
        ob.surface([[where(size*k*fac*cos(t),size*k*fac*sin(t),lift) for t in cycles(44)]
                     for k in (.001,.16,.34,.5,.65,.82,.92,1)],m)
    for i in range(32):
        th=i*tau/32
        ob.tube([where(size*b*cos(th),size*b*sin(th),.21) for b in [.62,.75,.80+.026*cos(i*24)]],
                [.023,.093,.017],rim,n=4)
    for x,z,w in [(.354,.443,.94),(-.37,.21,.36),(.192,.66,.42)]:
        ob.ball(where(s*size*x,z*size,.386),(w,.38,w),glow,n=12)
    return ob

def alice(a):
    front_skin=material('Peaches and cream',(.632,.371,.244),.713,grain=.64)
    lid=material('Eyelids',(.649,.326,.219),.6,grain=.22)
    rose=material('Ear folds',(.552,.241,.135),.66)
    shadow=material('Contour',(.34,.115,.049),.69)
    lip=material('Rose lip',(.529,.128,.057),.491)
    lower=material('Apricot lip',(.814,.318,.188),.457)
    lash=material('Lashes',(.102,.025,.007),.51)
    brow=material('Copper brow',(.219,.071,.02),.58)
    warm=material('Umber recess',(.115,.023,.01),.68)
    mouth=material('Parted lips',(.066,.012,.003),.64)
    freckle=material('Speckles',(.384,.132,.047),.57)
    m=np.asarray(spline([
        (687,.72,.72,32),(688,7,9,31.7),(691,16.3,20,28.7),(697,28.4,32.7,21),
        (704,39.6,43.6,14.2),(711,48.5,50.2,8.43),(723,55,57.26,3.8),
        (737,58.4,61.61,1.14),(751,59.7,62.76,.1),(767,59,61.3,-1.15),
        (782,55,55.78,-1.62),(795,47.48,48.54,-2.36),(805,36.73,38.4,-3.3),
        (812,24.1,25.9,-4),(816,11,12,-4.5),(817,.69,.79,-4.53)
    ],7))
    def section(z):
        return tuple(np.interp(z,m[:,0],col) for col in m.T[1:])
    def exp2(u,v):return exp(-u*u-v*v)
    def sculpt(x,z,f):
        x=abs(x)
        f+=2.9*exp2((x-30)/14,(z-734)/12)
        f+=1.75*exp2((x-25)/18,(z-772)/8.45)
        f-=2.94*exp2((x-23)/14.7,(z-755)/11.5)
        f+=4.5*exp2(x/5.07,(z-746.8)/16.04)+9.48*exp2(x/6.78,(z-737.6)/5.28)
        f+=3.44*exp2((x-5.7)/3.08,(z-735.04)/2.54)
        f+=1.43*exp2(x/1.82,(z-733.5)/3.07)+.72*exp2((x-2.0)/1.44,(z-727.95)/4.3)
        f+=1.59*exp2(x/14.13,(z-719.2)/6.7)-1.44*exp2(x/7,(z-711.7)/2.7)+2.57*exp2(x/13.9,(z-704)/7.39)
        dx=x-24;dz=z-752
        rho=sqrt((dx/11.38)**2+((dz+1.97*(dx/11.38)**2)/(8.15 if dz>=-.2 else 7.24))**2)
        if rho<1.53:
            ed=45+sqrt(max(1,14.27**2-dx**2-dz**2))
            u=float(smooth((rho-.91)/.19))
            v=float(smooth((rho-1.11)/.42))
            f=(1-v)*(ed-.84+1.86*u)+v*f
        dist=dx*dx+dz*dz
        if rho>1.08 and dist<14.56**2:
            cut=45+sqrt(max(.02,14.54**2-dist))+.46
            f=max(f,cut)
        return f
    def front(x,z):
        w,d,f=section(z)
        return sculpt(x,z,f+d*sqrt(max(0,1-(x/w)**2)))
    def point(x,z,lift=0):return [x,front(x,z)+lift,z]
    head=a.piece('Face','Body','Head','Head')
    rows=[];colors=[]
    for z,w,d,f in m:
        row=[]
        for t in cycles(240):
            x=w*sin(t);depth=f+d*cos(t)
            v=float(smooth(cos(t)*3.2))
            depth+=v*(sculpt(x,z,depth)-depth)
            row.append([x,depth,z])
            bl=v*(.765*exp2((abs(x)-32)/16,(z-732)/11)+.771*exp2(x/11,(z-737)/6))
            shade=v*exp2((abs(x)-24)/14,(z-756)/9)
            colors.append([.627+.023*bl-.155*shade,.367-.112*bl-.156*shade,.236-.069*bl-.107*shade,1])
        rows.append(row)
    head.surface(rows,front_skin,cap=True)
    head.colors=colors
    nt=front_skin.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value=.208
    attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Blush';attr.location=(-519,425)
    nt.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
    head.finish()
    def disk(ob,x,z,rx,rz,mat):
        v=[point(x,z,.112)]+[point(x+rx*cos(t),z+rz*sin(t),.082) for t in cycles(8)]
        ob.add(v,[(0,i+1,(i+1)%8+1) for i in range(8)],mat)
    dots=a.piece('Freckles','Body','Head','Head')
    for s in (-1,1):
        rng=random.Random(38491)
        for cx,z,w,d,n in [(30,732,10.4,8.5,174),(11,738,5,3.12,39),(24,790,12,7,50)]:
            for i in range(n):
                xx=abs(rng.gauss(cx,w));zz=rng.gauss(z,d)
                radius=rng.uniform(.183,.548)
                if xx>49 or (742<zz<778) or zz<721 or zz>800:continue
                disk(dots,s*xx,zz,radius*.98,radius,freckle)
        eye(a,s)
        e=a.piece(pair('Eyelids',s),'Body','Head','Eyes')
        for upper in (True,False):
            seq=[]
            for j in range(41):
                t=pi*j/40
                u=cos(t)*11.34
                z=752+sin(t)*(8.15 if upper else -7.24)-1.97*cos(t)**2
                seq.append((s*(24+u),z,.46+.61*sin(t)**.54))
            e.tube([point(x,z,.47) for x,z,k in seq],[k*(1.17 if upper else .807) for x,z,k in seq],lid,n=10)
            if upper:
                e.tube([point(x,z-.37,1.31) for x,z,k in seq],[k*.622 for x,z,k in seq],lash)
                e.tube([point(x,z+3.16*k,.66) for x,z,k in seq],[k*.254 for x,z,k in seq],shadow)
                for x,z,k in seq[1:-1:2]:
                    base=point(x,z-.37,1.31)
                    w=(x-s*24)*.124
                    e.tube([base,np.array(base)+[w,1.62,.26],np.array(base)+[1.36*w,2.4,1.39*k]],[.17,.142,.019],lash,n=5)
        b=a.piece(pair('Brow',s),'Body','Head','Eyes')
        points=spline([(12,776,.54),(15,778,1.66),(22,778.9,1.72),(28,777.69,1.54),(34,774,1.14),(39,768,.18)],6)
        b.tube([point(s*x,z,.53) for x,z,_ in points],[r for x,z,r in points],brow,n=11)
        for x,z,r in points:
            q=r*rng.uniform(-.84,.9)
            b.tube([point(s*x,z+q-.61,.5),point(s*(x+1),z+q+.43,1.67),point(s*(x+2.7),z+q+.65,1.35)],[.15,.22,.031],brow,n=5)
        ear=a.piece(pair('Ear',s),'Body','Head','Head')
        ear.ball([s*56.1,1,730],[11.3,7.44,15.57],rose,n=32)
        ear.ball([s*60,7.23,731],[5.98,1.21,8.43],shadow,n=24)
        ear.tube([(s*x,7.6,z) for x,z in [(52,739),(57,744),(64,741),(67,735),(66,727),(62,719),(55,718)]],[.38,1.98,2.27,2.17,1.97,1.77,.35],rose,n=10,k=5)
        ear.tube([(s*x,8.7,z) for x,z in [(58,724),(59,733),(63,736)]],[.4,1.64,.35],rose,k=5)
        disk(dots,s*4.68,734.2,1.47,.951,warm)
    lips=a.piece('Mouth','Body','Head','Head')
    rows=spline([(0,720.43,718.2,715.27,713.1),(2.6,721.15,718.92,715.43,713.39),
        (5.46,720.9,718.93,715.61,713.92),(8.3,719.15,717.95,715.82,714.83),
        (10.66,717.61,717.28,716.5,716.15),(12,716.69,716.65,716.54,716.5)],6)
    points=[(-x,*v) for x,*v in rows[:0:-1]]+rows
    for i,mat,amount in [(1,lip,2.12),(2,mouth,.42),(3,lower,1.91)]:
        lips.surface([[point(k[0],k[i]*(1-v)+k[i+1]*v,.23+(1-abs(k[0]/12)**2)*amount*(.54+.46*sin(pi*v))) for v in np.linspace(0,1,10)] for k in points],mat,around=False)

def build(a):
    if a.rabbit:rabbit(a)
    else:alice(a)


def rabbit(a):
    p=a.pattern
    c=p.crown
    ivory=paint('Ivory undercoat',(.92,.837,.681),.82,sheen=.16,texture=.68)
    wisp=paint('White silk',(.99,.967,.902),.53)
    rose=paint('Warm petal',(.761,.317,.194),.64,texture=.24)
    pink=paint('Deep pink',(.426,.179,.104),.76,sheen=.1,texture=.52)
    shadow=paint('Shadow',(.149,.061,.022),.67)
    nose=paint('Blossom',(.633,.247,.131),.56,texture=.27)
    brass=paint('Worn brass',(.398,.179,.05),.28,.841)
    gold=paint('Polished gold',(.455,.211,.044),.205,.935)
    edge=paint('Chased rim',(.817,.444,.133),.198,.871)
    def skull(x,f,z):
        x=np.abs(x);z=z-c
        q=(x,f,z)
        base=egg(q,(0,-1,0,56.5,59.7,54))
        for dims,k in [((0,-10,-20,61,51,31),9),((32,-1,-21,31,45,29),11),
                       ((38,-30,-21,18,29,12),10),((0,29,-24,46,36,26),8),((0,52,-7,22,22,22),10),
                       ((0,55,-38,19,17,14),5),((16,60,-24,20,20,16.3),5),((28,41,12,17,15,19),8)]:
            base=merge(base,egg(q,dims),k)
        return -merge(-base,egg(q,(29,57.4,13,11.3,9.5,11.9)),2.4)
    head=a.piece('Face','Body','Head','Head')
    face=head.solid(skull,(-77,-75,c-70),(77,95,c+69),1.52,ivory)
    def brush(q,n,span):
        x,f,z=(q*AXIS-[0,0,c]).T
        cheeks=np.clip((-z-3)/26,0,1)*np.clip((49-f)/39,0,1)
        puff=np.clip((f-28)/25,0,1)
        high=np.clip((z-13)/39,0,1)
        span[:,0]*=1+.68*cheeks-.45*puff-.07*high
        flow=np.column_stack([np.tanh(x/20)*(.83+.45*cheeks),.93+.7*cheeks,
                            -.4+.81*high-.48*cheeks-.09*np.sin(abs(x)*.43+f*.23)])
        return flow,span
    head.link(coat_fur([face],1.71,6.11,groom=brush,name='Face and cheek ruff',width=.21,color=(.779,.68,.542)))
    button=a.piece('Nose','Body','Head','Head')
    button.ball([0,77.1,c-11.8],[6.52,5.16,5.46],nose,n=26)
    mouth=a.piece('Mouth','Body','Head','Head')
    mouth.tube([(0,d,c+z) for d,z in [(81.5,-15),(78,-21),(76,-29),(75,-34)]],[.47,.94,1.12,1.03],shadow,n=9,k=4)
    specs=a.piece('Spectacles','Accessories','Head','Eyewear')
    specs.tube([(-9,69.5,c+13),(-5,72,c+16),(0,72.7,c+17.1),(5,72,c+16),(9,69.5,c+13)],1.48,gold,n=12,k=5)
    for s in (-1,1):
        sf=np.array([s,1,1])
        eye(a,s,True)
        button.ball([s*4.2,76.8,c-11.2],[7.38,4.92,4.7],rose,n=24)
        button.tube([(s*x,y,c+z) for x,y,z in [(10.5,78,-10.3),(8.6,80.8,-12.1),(6,81.4,-12.9),(.8,81.65,-14.5)]],
                    [.11,.75,.73,.11],shadow,n=7,k=4)
        mouth.tube([(s*x,d,c+z) for x,d,z in [(0,75,-32),(4,74,-36),(11,72,-39),(19,67,-40)]],
                   [1.1,1.17,.77,.09],shadow,n=8,k=4)
        whiskers=a.piece(pair('Whiskers',s),'Body','Head','Head')
        for i in range(5):
            d=i-2
            whiskers.tube([(s*x,y,c+z) for x,y,z in [(22,73,-22+d*2),(48,81,-18+d*6),(82-i*2.7,86,-16+d*11),
                      (109-3*i,82,-34+d*15)]],[.23,.48,.31,.033],wisp,n=6,k=7)
        lid=a.piece(pair('Eyelids',s),'Body','Head','Eyes')
        for h in (1,-1):
            t=np.linspace(0,pi,24)
            lid.tube([(s*(29+10.2*cos(x)),53.8-2.85*cos(x)+.82*sin(x),c+13+h*10.31*sin(x)) for x in t],
                     .21+np.sin(t)*(1.09 if h>0 else .7),shadow if h>0 else rose,n=9)
        for w,m,offset in [(1.73,gold,0),(.38,edge,1.33)]:
            specs.wire([(s*(28.7+20.4*cos(t)),65.53-5.67*cos(t)-3.36*sin(t)+offset,c+13.54+20.65*sin(t)) for t in cycles(72)],w,m,n=11)
        specs.tube([(s*x,d,c+z) for x,d,z in [(49,59,14),(54,57,14),(57,49,12),(58,29,12),(58,9,10),(56,-12,7),(54,-25,-2)]],
                    1.37,gold,n=11,k=4,axis=(0,0,1))
        specs.ball((s*51,58.4,c+14),(2.62,2.52,2.41),brass,n=16)
        specs.ball((s*51,60.3,c+14),(1.54,1.42,1.5),edge,n=12)
        ear=a.piece(pair('Ear',s),'Body',pair('Ear',s),'Ears')
        u=p.ear_axis
        sideway=unit([u[2],0,-u[0]])
        toward=unit(np.cross(u,sideway))
        knots=spline([(-10,6,6,.1),(6,12,9,3),(29,15.2,11,7),(54,21.5,14,13),
                     (88,26.6,16.7,19),(117,24.5,15,16.2),(143,15.6,10,8.9),(162,6.6,4.7,2.2),(169,.86,.61,.09)],6)
        rows=[]
        for t,w,d,depth in knots:
            center=p.ear_base+t*u+[2.19*sin(t*.029),3.7*sin(t*.034),0]
            row=[]
            for theta in cycles(60):
                b=cos(theta);f=sin(theta)
                v=d*f+max(0,f)*(.29*exp(-((abs(b)-.762)/.23)**2)*d)-depth*max(0,f)**3.65
                row.append((center+sideway*b*w+toward*v)*sf)
            rows.append(row)
        ear.surface(rows,ivory,cap=True)
        for j in range(len(rows)-1):
            t,w,d,depth=knots[j]
            if depth<2.8:continue
            for i,angle in enumerate(cycles(60)):
                if sin(angle+pi/60)>.73:
                    color=pink if sin(angle+pi/60)>.955 else rose
                    if color not in ear.slots:ear.slots.append(color)
                    ear.m[j*60+i]=ear.slots.index(color)
        pinna=ear.finish()
        fur=coat_fur([pinna],1.49,5.61,direction=sf*u*AXIS,name='Ear fringe '+str(s),width=.197,color=(.851,.749,.58))
        # Rose inner down stays on the concave side of the pinna.
        base=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)[:,0]/U*AXIS*sf
        r=base-p.ear_base
        ts=r@u
        w=np.interp(ts,np.array(knots)[:,0],np.array(knots)[:,1])
        z=r@toward-3.7*np.sin(ts*.034)
        v=np.abs(r@sideway-2.19*np.sin(ts*.029))/np.maximum(.05,w)
        inside=(ts>6)&(ts<150)&(v<.67)&(z>-7.3)
        radius=field(fur.data.attributes['radius'].data,'value',1).reshape(-1,4)
        pts=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)
        for idx,(mask,mat) in enumerate([(inside,rose),(~inside,fur.data.materials[0])]):
            ear.link(fibre._fibres('Ear lining '+str(idx),pts[mask],radius[mask],mat))
        bpy.data.objects.remove(fur,do_unlink=True)
    tail=a.parts['Cotton tail']
    tail.link(coat_fur(tail.obs,1.03,7,name='Tail fluff',width=.166))
