"""Neutral faces. Curve profiles, gaze centres and fitting axes are all in bind space."""
from forms import *
from fibre import _paint as paint,_merge as merge,_ell as egg,coat_fur
from linen import material
import random

def eye(a,s,rabbit=False):
    key=pair('Eye',s)
    ctr=np.array(a.spec[key][1])
    white=paint('Shell white',(.779,.662,.535),.318,coat=.125)
    rim=paint('Hazel rim',(.045,.013,.004),.29,coat=.23)
    iris=paint('Amber iris',(.163,.066,.021),.28,coat=.36)
    pupil=paint('Pupil',(.0087,.0049,.0021),.193,coat=.168)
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
    front=unit((.169*s if rabbit else -.012*s,1,.037))
    across=unit(np.cross(front,[0,0,1]))
    above=np.cross(across,front)
    size=7.76 if rabbit else 6.51
    def where(u,v,off):
        return ctr+front*(sqrt(max(.001,radius*radius-u*u-v*v))+off)+across*u+above*v
    for fac,lift,m in [(1,.11,rim),(.884,.185,iris),(.674,.261,pupil)]:
        ob.surface([[where(size*k*fac*cos(t),size*k*fac*sin(t),lift) for t in cycles(44)]
                     for k in (.001,.16,.34,.5,.65,.82,.92,1)],m)
    for i in range(32):
        th=i*tau/32
        ob.tube([where(size*b*cos(th),size*b*sin(th),.21) for b in [.62,.75,.80+.026*cos(i*24)]],
                [.023,.093,.017],rim,n=4)
    for x,z,w in [(.354,.357,.661),(-.37,.14,.154),(.41,.52,.201)]:
        ob.ball(where(s*size*x,z*size,.374),(w,.211,w),glow,n=12)
    return ob

def alice(a):
    front_skin=material('Peaches and cream',(.632,.371,.244),.713,grain=.64)
    lid=material('Eyelids',(.579,.312,.194),.6,grain=.22)
    rose=material('Ear folds',(.565,.292,.179),.66)
    shadow=material('Contour',(.292,.108,.054),.69)
    lip=material('Rose lip',(.409,.119,.052),.56)
    lower=material('Apricot lip',(.668,.269,.139),.542)
    lash=material('Lashes',(.102,.025,.007),.51)
    brow=material('Copper brow',(.18,.069,.023),.65,grain=.41)
    warm=material('Umber recess',(.089,.019,.008),.68)
    mouth=material('Parted lips',(.066,.012,.003),.64)
    freckle=material('Speckles',(.341,.146,.069),.57)
    m=np.asarray(spline([
        (691.8,.72,.72,35.6),(693.48,8.16,11,35.8),(695.91,17.87,21.46,32.41),(700.2,27.1,31.48,24.4),
        (705,34.4,43,17.35),(712,41.35,50.58,11.26),(724,50.91,56.04,7.46),
        (737,55.5,60.9,1.87),(751,58,62.61,.14),(767,58.1,61.1,-.99),
        (782,55,55.78,-1.62),(795,47.48,48.54,-2.36),(805,36.73,38.4,-3.3),
        (812,24.1,25.9,-4),(816,11,12,-4.5),(817,.69,.79,-4.53)
    ],7))
    def section(z):
        return tuple(np.interp(z,m[:,0],col) for col in m.T[1:])
    def exp2(u,v):return exp(-u*u-v*v)
    def sculpt(x,z,f):
        x=abs(x)
        f+=4.94*exp2((x-29)/19,(z-734)/14)
        f+=2.36*exp2((x-25)/18,(z-771)/8.91)
        f-=2.51*exp2((x-23)/15.7,(z-755)/11.9)
        f+=4.79*exp2(x/6.08,(z-746.9)/16.04)+10.12*exp2(x/8.04,(z-737.)/6.82)
        f+=4.37*exp2((x-5.21)/3.26,(z-734.33)/3.42)
        f+=1.36*exp2(x/1.99,(z-733.7)/3.07)+.95*exp2((x-2.01)/1.42,(z-727.95)/4.02)-.42*exp2(x/2.01,(z-727.6)/4.66)
        f+=4.49*exp2(x/13.81,(z-719.5)/6.73)-1.05*exp2(x/8.06,(z-711.7)/2.7)+2.79*exp2(x/13.9,(z-705.4)/6.29)
        f-=1.09*exp2((x-11.82)/2.54,(z-715.8)/2.17)
        dx=x-24;dz=z-752
        rho=sqrt((dx/11.38)**2+((dz+1.97*(dx/11.38)**2)/(8.05 if dz>=-.2 else 7.72))**2)
        if rho<1.53:
            ed=45+sqrt(max(1,14.27**2-dx**2-dz**2))
            u=float(smooth((rho-.91)/.19))
            v=float(smooth((rho-1.11)/.42))
            f=(1-v)*(ed-.86+1.99*u)+v*f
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
            bl=v*(.676*exp2((abs(x)-32)/16.5,(z-732)/12.6)+1.16*exp2(x/11,(z-737)/6.7))
            shade=v*exp2((abs(x)-24)/15.4,(z-757)/9.76)
            flush=v*exp2(x/13.85,(z-717)/5)
            colors.append([.592+.037*bl-.169*shade-.061*flush,.345-.093*bl-.156*shade-.104*flush,.216-.05*bl-.109*shade-.074*flush,1])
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
    glaze.inputs[0].default_value=.422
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
        for cx,z,w,d,n in [(30,732,10.09,8.67,155),(11,738,5,3.12,27),(24,790,12,7,49)]:
            for i in range(n):
                xx=abs(rng.gauss(cx,w));zz=rng.gauss(z,d)
                radius=rng.uniform(.107,.537)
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
        e.tube([point(x,z+2.56*k,.53) for x,z,k in seq],[k*.269 for x,z,k in seq],shadow)
        b=a.piece(pair('Brow',s),'Body',pair('Brow',s),'Eyes')
        points=spline([(12.8,776.79,.33),(15.7,778.6,1.49),(22,778.31,1.48),(28,776.47,1.15),(34,772.97,.94),(39,767.2,.08)],6)
        b.tube([point(s*x,z,.77) for x,z,_ in points],[r for x,z,r in points],brow,n=11)
        for x,z,r in points:
            q=r*rng.uniform(-1.06,1.08)
            b.tube([point(s*x,z+q-.61,.5),point(s*(x+1),z+q+.43,1.67),point(s*(x+2.7),z+q+.65,1.35)],[.15,.22,.031],brow,n=5)
        ear=a.piece(pair('Ear',s),'Body','Head','Head')
        # Dish-shaped ear. The helix and the folds of the cup are continuous
        # through the lobe. A second surface closes the back of the pinna.
        def cup(theta,t,back=False):
            u,v=cos(theta)*t,sin(theta)*t
            radius=12.74*(1+.127*v-.046*sin(theta*2))
            x=radius*u+.587*v+1.59
            h=726.6+14.33*v+1.58*u
            # The helix blends into a soft lobe below the concha.
            slope=.5+.5*max(-1.,min(1.,(v+.71)/.27))
            brim=4.5*exp(-((t-.856)/.122)**2)
            ridge=3.12*exp(-((u-.04-.42*(v+.4))/.159)**2-((v-.096)/.55)**2)
            bowl=2.62*exp(-((u-.032)/.394)**2-((v+.04)/.499)**2)
            f=(3.18+slope*(brim+ridge-bowl)+2.82*(1-slope))*(1-smooth((t-.91)/.09))
            if back:f=-5.32*sqrt(max(0,1-t*t))
            a=radians(13)
            return [s*(51.72+1.048*x*cos(a)+f*sin(a)),7.13-x*sin(a)+f*cos(a),h]
        arc=np.linspace(.001,1,29)
        ear.surface([[cup(g,t) for g in cycles(64)] for t in arc]+
                    [[cup(g,t,True) for g in cycles(64)] for t in arc[-2::-1]],rose,cap=True)
        ear.ball([s*50.86,10.64,722.9],[2.67,2.01,4.52],rose,n=19)
        ear.ball([s*54.1,8.54,725.5],[4.07,1.71,5.25],shadow,n=21)
        disk(dots,s*4.23,733.21,1.19,.947,warm)
    lips=a.piece('Mouth','Body',('face',0),'Head')
    # Curved vermilion rolls with a recessed opening and a tapered commissure.
    rows=spline([(0,720.92,718.8,715.89,712.38),(2.65,721.68,718.99,715.96,712.75),
        (5.79,720.76,718.49,716.12,713.27),(8.44,718.99,717.47,716.17,714.13),
        (10.51,717.18,716.66,715.89,715.28),(12.47,715.66,715.57,715.48,715.4)],8)
    points=[(-x,*v) for x,*v in rows[:0:-1]]+rows
    def pout(k,i,v):
        x=k[0];z=k[i]*(1-v)+k[i+1]*v
        u=abs(x)/12.47
        if i==1:lift=.39+1.32*v+1.19*sin(pi*v)+.23*cos(1.3*x)*sin(pi*v)
        if i==2:lift=.31-.11*sin(pi*v)
        if i==3:lift=1.5*(1-v)+1.85*sin(pi*v)
        return point(x,z,.154+(1-u**1.67)*lift)
    for i,mat in [(1,lip),(2,mouth),(3,lower)]:
        lips.surface([[pout(k,i,v) for v in np.linspace(0,1,12)] for k in points],mat,around=False)
    teeth=material('Porcelain edge',(.571,.384,.253),.54)
    front_teeth=a.piece('Front teeth','Body','Head','Head')
    for s in (-1,1):
        front_teeth.surface([[point(s*x,718.45+.12*cos(1.6*x)+v,.523) for v in (-.356,-.13,.14,.53)]
                             for x in np.linspace(.139,3.98,14)],teeth,around=False)

def build(a):
    if a.rabbit:rabbit(a)
    else:alice(a)


def rabbit(a):
    p=a.pattern
    c=p.crown
    ivory=paint('Ivory undercoat',(.92,.837,.681),.82,sheen=.16,texture=.68)
    wisp=paint('White silk',(.99,.967,.902),.53)
    rose=paint('Warm petal',(.879,.557,.406),.675,texture=.43)
    pink=paint('Deep pink',(.694,.402,.285),.785,sheen=.105,texture=.52)
    shadow=paint('Shadow',(.236,.114,.057),.67)
    nose=paint('Blossom',(.645,.217,.127),.56,texture=.27)
    brass=paint('Worn brass',(.398,.179,.05),.28,.841)
    gold=paint('Polished gold',(.356,.177,.038),.213,.944)
    edge=paint('Chased rim',(.841,.456,.136),.172,.923)
    def skull(x,f,z):
        x=np.abs(x);z=z-c
        q=(x,f,z)
        base=egg(q,(0,-1,0,58.4,61.1,56.3))
        for dims,k in [((0,-10,-19,62.93,52,29.3),9),((32,-1,-19,33,45,29),11),
                       ((38,-30,-18,18,29,12),10),((0,29,-24,46,36,26),8),((0,53,-7,23,26.5,22),10),
                       ((0,58,-40.7,20.42,19.74,16.87),5),((16.29,62.24,-25.76,23.56,24.3,20.53),3.7),((28,41,12,17,15,19),8)]:
            base=merge(base,egg(q,dims),k)
        base=-merge(-base,egg(q,(29,56.9,13,12.01,10.83,11.44)),2.56)
        return -merge(-base,egg(q,(0,84,-27,1.58,6.43,12.95)),1.62)
    head=a.piece('Face','Body','Head','Head')
    face=head.solid(skull,(-77,-75,c-70),(77,95,c+69),1.52,ivory)
    def brush(q,n,span):
        x,f,z=(q*AXIS-[0,0,c]).T
        cheeks=np.clip((-z-3)/26,0,1)*np.clip((49-f)/39,0,1)
        puff=np.clip((f-28)/25,0,1)
        high=np.clip((z-13)/39,0,1)
        socket=np.exp(-((np.abs(x)-29)/14.15)**2-((z-13)/13.38)**2)*np.clip((f-31)/12,0,1)
        lips=np.exp(-(x/9.81)**2-((z+28)/18.71)**2)*np.clip((f-42)/22,0,1)
        span[:,0]*=(1+.72*cheeks-.36*puff-.04*high)*(1-.85*socket)*(1-.861*lips)
        flow=np.column_stack([np.tanh(x/20)*(.83+.45*cheeks),.93+.7*cheeks,
                            -.46+.81*high-.54*cheeks-.09*np.sin(abs(x)*.43+f*.23)])
        return flow,span
    head.link(coat_fur([face],2.83,6.34,groom=brush,name='Face and cheek ruff',width=.157,color=(.93,.852,.746)))
    button=a.piece('Nose','Body','Head','Head')
    button.ball([0,82.52,c-12.14],[7.82,6.19,7.14],nose,n=26)
    mouth=a.piece('Mouth','Body','Head','Head')
    mouth.tube([(0,d,c+z) for d,z in [(87.49,-15),(83.92,-21),(81.44,-29),(78.55,-34)]],[.63,1.04,1.21,1.08],shadow,n=9,k=4)
    from optics import spectacle_lenses
    spectacle_lenses(a)
    specs=a.piece('Spectacle frame','Accessories','Head','Eyewear')
    specs.tube([(-9,69.5,c+13),(-5,72,c+16),(0,72.7,c+17.1),(5,72,c+16),(9,69.5,c+13)],1.48,gold,n=12,k=5)
    for s in (-1,1):
        sf=np.array([s,1,1])
        eye(a,s,True)
        button.ball([s*4.66,82.22,c-10.87],[6.91,5.73,5.18],pink,n=24)
        button.tube([(s*x,y,c+z) for x,y,z in [(10.5,85.27,-10.32),(8.05,87.29,-11.1),(6,87.98,-12.23),(.86,87.89,-14.83)]],
                    [.11,.75,.73,.11],shadow,n=7,k=4)
        mouth.tube([(s*x,d,c+z) for x,d,z in [(0,80.03,-32),(4,79.73,-36.8),(11,78.24,-40.22),(19,73.43,-42.14)]],
                   [1.33,1.71,1.01,.07],shadow,n=8,k=4)
        whiskers=a.piece(pair('Whiskers',s),'Body','Head','Head')
        for i in range(4):
            d=i-1.6
            whiskers.tube([(s*x,y,c+z) for x,y,z in [(17,80.8,-20+d*1.51),(42,89,-18+d*5.94),(79-i*1.72,96,-27+d*12.43),
                      (114-3.68*i,84,-48+d*14.64)]],[.18,.311,.191,.022],wisp,n=6,k=7)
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
                     (88,30.74,19.19,20.92),(117,26.43,17.5,16.2),(143,16.97,11.4,8.52),(162,5.45,3.98,2.07),(169,.86,.61,.09)],6)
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
        inside=(ts>12)&(ts<146)&(v<.625)&(z>-5.77)
        radius=field(fur.data.attributes['radius'].data,'value',1).reshape(-1,4)
        pts=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)
        for idx,(mask,mat) in enumerate([(inside,rose),(~inside,fur.data.materials[0])]):
            ear.link(fibre._fibres('Ear lining '+str(idx),pts[mask],radius[mask],mat))
        bpy.data.objects.remove(fur,do_unlink=True)
    tail=a.parts['Cotton tail']
    tail.link(coat_fur(tail.obs,1.03,7,name='Tail fluff',width=.166))
