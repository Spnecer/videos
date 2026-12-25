"""Neutral faces. Curve profiles, gaze centres and fitting axes are all in bind space."""
from forms import *
from fibre import _paint as paint,_merge as merge,_ell as egg,coat_fur
from linen import material
import random

def eye(a,s,rabbit=False):
    key=pair('Eye',s)
    ctr=np.array(a.spec[key][1])
    white=paint('Shell white',(.791,.694,.544),.318,coat=.125)
    rim=paint('Hazel rim',(.045,.013,.004),.29,coat=.23)
    iris=paint('Amber iris',(.145,.055,.017),.28,coat=.36)
    pupil=paint('Pupil',(.0052,.0027,.0019),.193,coat=.168)
    for material in [iris,pupil,rim]:
        globe=material.node_tree.nodes['Principled BSDF']
        globe.inputs['Specular IOR Level'].default_value=.103
        globe.inputs['Coat Weight'].default_value=.048
        globe.inputs['Coat Roughness'].default_value=.216
    glow=paint('Window light',(1,.969,.902),.195)
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.84
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.954,.868,1)
    ob=a.piece(key,'Body',key,'Eyes')
    radius=11.14 if rabbit else 14.27
    ob.ball(ctr,(radius,)*3,white,n=48,k=28)
    front=unit((.236*s if rabbit else -.017*s,1,.037))
    across=unit(np.cross(front,[0,0,1]))
    above=np.cross(across,front)
    size=8.40 if rabbit else 6.85
    def where(u,v,off):
        return ctr+front*(sqrt(max(.001,radius*radius-u*u-v*v))+off)+across*u+above*v
    for fac,lift,m in [(1,.11,rim),(.884,.185,iris),(.674,.261,pupil)]:
        ob.surface([[where(size*k*fac*cos(t),size*k*fac*sin(t),lift) for t in cycles(44)]
                     for k in (.001,.16,.34,.5,.65,.82,.92,1)],m)
    for i in range(32):
        th=i*tau/32
        ob.tube([where(size*b*cos(th),size*b*sin(th),.21) for b in [.62,.75,.80+.026*cos(i*24)]],
                [.023,.093,.017],rim,n=4)
    for x,z,w in [(.324,.351,.812),(-.39,.14,.189),(.32,.54,.236)]:
        ob.ball(where(s*size*x,z*size,.374),(w,.211,w),glow,n=12)
    return ob

def alice(a):
    front_skin=material('Peaches and cream',(.632,.371,.244),.713,grain=.64)
    lid=material('Eyelids',(.649,.326,.219),.6,grain=.22)
    rose=material('Ear folds',(.552,.241,.135),.66)
    shadow=material('Contour',(.34,.115,.049),.69)
    lip=material('Rose lip',(.529,.128,.057),.491)
    lower=material('Apricot lip',(.725,.305,.178),.505)
    lash=material('Lashes',(.102,.025,.007),.51)
    brow=material('Copper brow',(.148,.054,.019),.65,grain=.41)
    warm=material('Umber recess',(.089,.019,.008),.68)
    mouth=material('Parted lips',(.066,.012,.003),.64)
    freckle=material('Speckles',(.384,.132,.047),.57)
    m=np.asarray(spline([
        (689.2,.72,.72,35),(690,7,9,34.8),(693,15.3,20,31.7),(698,25.9,31.4,24),
        (704,35.6,42,17.35),(711,41.98,49.8,11.02),(723,50.46,55.55,7.44),
        (737,55.5,60.9,1.87),(751,58,62.61,.14),(767,58.1,61.1,-.99),
        (782,55,55.78,-1.62),(795,47.48,48.54,-2.36),(805,36.73,38.4,-3.3),
        (812,24.1,25.9,-4),(816,11,12,-4.5),(817,.69,.79,-4.53)
    ],7))
    def section(z):
        return tuple(np.interp(z,m[:,0],col) for col in m.T[1:])
    def exp2(u,v):return exp(-u*u-v*v)
    def sculpt(x,z,f):
        x=abs(x)
        f+=4.76*exp2((x-30)/17,(z-734)/13)
        f+=1.75*exp2((x-25)/18,(z-772)/8.45)
        f-=2.94*exp2((x-23)/14.7,(z-755)/11.5)
        f+=3.71*exp2(x/5.58,(z-746.8)/16.04)+8.7*exp2(x/7.64,(z-736.56)/6.64)
        f+=3.56*exp2((x-5.04)/3.46,(z-733.75)/2.88)
        f+=1.43*exp2(x/1.82,(z-733.5)/3.07)+.72*exp2((x-2.0)/1.44,(z-727.95)/4.3)
        f+=3.03*exp2(x/13.63,(z-719.2)/6.73)-1.23*exp2(x/7,(z-711.7)/2.7)+2.91*exp2(x/13.9,(z-704)/7.39)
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
    head=a.piece('Face','Body',('face',0),'Head')
    rows=[];colors=[]
    for z,w,d,f in m:
        row=[]
        for t in cycles(240):
            x=w*sin(t);depth=f+d*cos(t)
            v=float(smooth(cos(t)*3.2))
            depth+=v*(sculpt(x,z,depth)-depth)
            row.append([x,depth,z])
            bl=v*(.88*exp2((abs(x)-32)/16,(z-732)/12)+.88*exp2(x/11,(z-737)/6))
            shade=v*exp2((abs(x)-24)/14,(z-756)/9)
            colors.append([.602+.027*bl-.13*shade,.355-.114*bl-.13*shade,.225-.062*bl-.089*shade,1])
        rows.append(row)
    head.surface(rows,front_skin,cap=True)
    head.colors=colors
    nt=front_skin.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value=.208
    attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Blush';attr.location=(-519,425)
    # A fine, spatially varied porcelain finish over the vertex complexion.
    # Object coordinates follow the rigid head throughout the action.
    noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
    noise.inputs['Scale'].default_value=467
    noise.inputs['Roughness'].default_value=.735
    dye=nt.nodes.new('ShaderNodeValToRGB')
    ramp=dye.color_ramp
    ramp.elements[0].position=.243
    ramp.elements[0].color=(.376,.301,.264,1)
    ramp.elements[1].position=.733
    ramp.elements[1].color=(1.74,1.64,1.54,1)
    ramp.elements.new(.494).color=(1.,.992,.985,1)
    nt.links.new(noise.outputs['Fac'],dye.inputs['Fac'])
    glaze=nt.nodes.new('ShaderNodeMixRGB')
    glaze.blend_type='MULTIPLY'
    glaze.inputs[0].default_value=.505
    nt.links.new(attr.outputs['Color'],glaze.inputs[1])
    nt.links.new(dye.outputs['Color'],glaze.inputs[2])
    nt.links.new(glaze.outputs['Color'],bs.inputs['Base Color'])
    dye.location=(-525,254);glaze.location=(-235,331)
    head.finish()
    def disk(ob,x,z,rx,rz,mat):
        v=[point(x,z,.112)]+[point(x+rx*cos(t),z+rz*sin(t),.082) for t in cycles(8)]
        ob.add(v,[(0,i+1,(i+1)%8+1) for i in range(8)],mat)
    dots=a.piece('Freckles','Body',('face',0),'Head')
    for s in (-1,1):
        rng=random.Random(38491)
        for cx,z,w,d,n in [(29,732,10.7,9.3,203),(11,738,5,3.12,48),(24,790,12,7,74)]:
            for i in range(n):
                xx=abs(rng.gauss(cx,w));zz=rng.gauss(z,d)
                radius=rng.uniform(.104,.571)
                if xx>49 or (742<zz<778) or zz<721 or zz>800:continue
                disk(dots,s*xx,zz,radius*.98,radius,freckle)
        eye(a,s)
        from expression import lids
        lids(a,s,lid,shadow,lash)
        e=a.piece(pair('Eye crease',s),'Body','Head','Eyes')
        seq=[]
        for j in range(41):
            t=pi*j/40
            u=cos(t)*11.34
            z=752+sin(t)*8.12-1.97*cos(t)**2
            seq.append((s*(24+u),z,.46+.61*sin(t)**.54))
        e.tube([point(x,z+3.19*k,.55) for x,z,k in seq],[k*.203 for x,z,k in seq],shadow)
        b=a.piece(pair('Brow',s),'Body',pair('Brow',s),'Eyes')
        points=spline([(12,776.4,.51),(15,778.9,1.62),(22,779.64,1.76),(28,777.19,1.47),(34,773.23,1.24),(39,768,.18)],6)
        b.tube([point(s*x,z,.77) for x,z,_ in points],[r for x,z,r in points],brow,n=11)
        for x,z,r in points:
            q=r*rng.uniform(-1.06,1.08)
            b.tube([point(s*x,z+q-.61,.5),point(s*(x+1),z+q+.43,1.67),point(s*(x+2.7),z+q+.65,1.35)],[.15,.22,.031],brow,n=5)
        ear=a.piece(pair('Ear',s),'Body','Head','Head')
        ear.ball([s*52.8,6.35,723],[11.56,7.1,15.21],rose,n=32)
        ear.ball([s*56.7,12.58,724],[5.98,1.21,8.43],shadow,n=24)
        ear.tube([(s*(x-3.3),12.95,z-7) for x,z in [(52,739),(57,744),(64,741),(67,735),(66,727),(62,719),(55,718)]],[.38,1.98,2.27,2.17,1.97,1.77,.35],rose,n=10,k=5)
        ear.tube([(s*(x-3.3),14.05,z-7) for x,z in [(58,724),(59,733),(63,736)]],[.4,1.64,.35],rose,k=5)
        # Recess the concha in a shell which faces out as well as forward.
        v=np.asarray(ear.v)
        x=s*v[:,0]-52.8
        f=v[:,1]-6.35
        angle=radians(44)
        v[:,0]=s*(52.53+1.12*x*cos(angle)+f*sin(angle))
        v[:,1]=1.36-x*sin(angle)+f*cos(angle)
        ear.v=v.tolist()
        disk(dots,s*4.29,733.06,1.35,1.13,warm)
    lips=a.piece('Mouth','Body',('face',0),'Head')
    rows=spline([(0,720.43,718.2,714.83,713.1),(2.6,721.15,718.92,715.43,713.39),
        (5.46,720.9,718.93,715.61,713.92),(8.3,719.15,717.95,715.82,714.83),
        (10.66,717.61,717.28,716.5,716.15),(12,716.69,716.65,716.54,716.5)],6)
    points=[(-x,*v) for x,*v in rows[:0:-1]]+rows
    points=[(1.02*x,*[y-.38*(abs(x)/12)**2 for y in heights]) for x,*heights in points]
    for i,mat,amount in [(1,lip,1.84),(2,mouth,.42),(3,lower,1.69)]:
        lips.surface([[point(k[0],k[i]*(1-v)+k[i+1]*v,.23+(1-abs(k[0]/12)**2)*amount*(.54+.46*sin(pi*v))) for v in np.linspace(0,1,10)] for k in points],mat,around=False)
    teeth=material('Porcelain edge',(.872,.714,.553),.47)
    front_teeth=a.piece('Front teeth','Body','Head','Head')
    front_teeth.surface([[point(x,718.43+v-.162*cos(x),.87) for v in (-.57,-.3,.15,.61)] for x in np.linspace(-4.3,4.3,20)],teeth,around=False)

def build(a):
    if a.rabbit:rabbit(a)
    else:alice(a)


def rabbit(a):
    p=a.pattern
    c=p.crown
    ivory=paint('Ivory undercoat',(.92,.837,.681),.82,sheen=.16,texture=.68)
    wisp=paint('White silk',(.99,.967,.902),.53)
    rose=paint('Warm petal',(.785,.408,.284),.675,texture=.43)
    pink=paint('Deep pink',(.581,.314,.222),.785,sheen=.105,texture=.52)
    shadow=paint('Shadow',(.236,.114,.057),.67)
    nose=paint('Blossom',(.611,.229,.127),.56,texture=.27)
    brass=paint('Worn brass',(.398,.179,.05),.28,.841)
    gold=paint('Polished gold',(.455,.211,.044),.205,.935)
    edge=paint('Chased rim',(.817,.444,.133),.198,.871)
    def skull(x,f,z):
        x=np.abs(x);z=z-c
        q=(x,f,z)
        base=egg(q,(0,-1,0,58.4,61.1,56.3))
        for dims,k in [((0,-10,-20,61,51,31),9),((32,-1,-21,31,45,29),11),
                       ((38,-30,-21,18,29,12),10),((0,29,-24,46,36,26),8),((0,52,-7,22,22,22),10),
                       ((0,55,-38,19,17,14),5),((16,60,-24,21.52,21.28,17.92),5),((28,41,12,17,15,19),8)]:
            base=merge(base,egg(q,dims),k)
        return -merge(-base,egg(q,(29,57.4,13,10.7,9.5,10.47)),2.56)
    head=a.piece('Face','Body','Head','Head')
    face=head.solid(skull,(-77,-75,c-70),(77,95,c+69),1.52,ivory)
    def brush(q,n,span):
        x,f,z=(q*AXIS-[0,0,c]).T
        cheeks=np.clip((-z-3)/26,0,1)*np.clip((49-f)/39,0,1)
        puff=np.clip((f-28)/25,0,1)
        high=np.clip((z-13)/39,0,1)
        span[:,0]*=1+.59*cheeks-.36*puff-.07*high
        flow=np.column_stack([np.tanh(x/20)*(.83+.45*cheeks),.93+.7*cheeks,
                            -.46+.81*high-.54*cheeks-.09*np.sin(abs(x)*.43+f*.23)])
        return flow,span
    head.link(coat_fur([face],2.08,6.64,groom=brush,name='Face and cheek ruff',width=.179,color=(.833,.739,.646)))
    button=a.piece('Nose','Body','Head','Head')
    button.ball([0,77.1,c-11.8],[7.06,5.79,6.11],nose,n=26)
    mouth=a.piece('Mouth','Body','Head','Head')
    mouth.tube([(0,d,c+z) for d,z in [(81.83,-15),(80.1,-21),(78.46,-29),(75.71,-34)]],[.47,.94,1.12,1.03],shadow,n=9,k=4)
    from optics import spectacle_lenses
    spectacle_lenses(a)
    specs=a.piece('Spectacle frame','Accessories','Head','Eyewear')
    specs.tube([(-9,69.5,c+13),(-5,72,c+16),(0,72.7,c+17.1),(5,72,c+16),(9,69.5,c+13)],1.48,gold,n=12,k=5)
    for s in (-1,1):
        sf=np.array([s,1,1])
        eye(a,s,True)
        button.ball([s*4.2,76.8,c-11.2],[7.38,4.92,4.7],rose,n=24)
        button.tube([(s*x,y,c+z) for x,y,z in [(10.5,78,-10.3),(8.6,80.8,-12.1),(6,81.4,-12.9),(.8,81.65,-14.5)]],
                    [.11,.75,.73,.11],shadow,n=7,k=4)
        mouth.tube([(s*x,d,c+z) for x,d,z in [(0,76.4,-32),(4,75.71,-36),(11,73.87,-39),(19,69,-40)]],
                   [1.1,1.17,.77,.09],shadow,n=8,k=4)
        whiskers=a.piece(pair('Whiskers',s),'Body','Head','Head')
        for i in range(4):
            d=i-1.6
            whiskers.tube([(s*x,y,c+z) for x,y,z in [(17,73,-22+d*1.4),(42,80,-20+d*4.43),(79-i*1.72,90,-26+d*11.37),
                      (134-4*i,82,-45+d*17.27)]],[.18,.338,.235,.026],wisp,n=6,k=7)
        from expression import lids
        lids(a,s,ivory,rose,shadow)
        for w,m,offset in [(1.73,gold,0),(.38,edge,1.33)]:
            specs.wire([(s*(31.1+20.6*cos(t)),63.262-5.67*cos(t)-3.25*sin(t)+offset,c+13.54+20.68*sin(t)) for t in cycles(72)],w,m,n=11)
        specs.tube([(s*x,d,c+z) for x,d,z in [(50,58,14),(54,57,14),(57,49,12),(58,29,12),(58,9,10),(56,-12,7),(54,-25,-2)]],
                    1.37,gold,n=11,k=4,axis=(0,0,1))
        specs.ball((s*51,58.4,c+14),(2.62,2.52,2.41),brass,n=16)
        specs.ball((s*51,60.3,c+14),(1.54,1.42,1.5),edge,n=12)
        ear=a.piece(pair('Ear',s),'Body',pair('Ear',s),'Ears')
        u=p.ear_axis
        sideway=unit([u[2],0,-u[0]])
        toward=unit(np.cross(u,sideway))
        knots=spline([(-10,6,6,.1),(6,13,9.5,3),(29,16.8,12.4,8),(54,24.1,15.8,13),
                     (88,29.3,18.14,20),(117,26.43,17.5,16.2),(143,17.92,12.4,8.9),(162,6.6,4.7,2.2),(169,.86,.61,.09)],6)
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
        fur=coat_fur([pinna],1.99,5.74,direction=sf*u*AXIS,name='Ear fringe '+str(s),width=.185,color=(.881,.794,.696))
        # Rose inner down stays on the concave side of the pinna.
        base=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)[:,0]/U*AXIS*sf
        r=base-p.ear_base
        ts=r@u
        w=np.interp(ts,np.array(knots)[:,0],np.array(knots)[:,1])
        z=r@toward-3.7*np.sin(ts*.034)
        v=np.abs(r@sideway-2.19*np.sin(ts*.029))/np.maximum(.05,w)
        inside=(ts>12)&(ts<146)&(v<.578)&(z>-5.77)
        radius=field(fur.data.attributes['radius'].data,'value',1).reshape(-1,4)
        pts=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)
        for idx,(mask,mat) in enumerate([(inside,rose),(~inside,fur.data.materials[0])]):
            ear.link(fibre._fibres('Ear lining '+str(idx),pts[mask],radius[mask],mat))
        bpy.data.objects.remove(fur,do_unlink=True)
    tail=a.parts['Cotton tail']
    tail.link(coat_fur(tail.obs,1.03,7,name='Tail fluff',width=.166))
