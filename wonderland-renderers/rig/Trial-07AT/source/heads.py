"""Neutral faces. Curve profiles, gaze centres and fitting axes are all in bind space."""
from forms import *
from fibre import _paint as paint,_merge as merge,_ell as egg,coat_fur
from linen import material
import random

def eye(a,s,rabbit=False):
    key=pair('Eye',s)
    ctr=np.array(a.spec[key][1])
    white=paint('Shell white • rabbit' if rabbit else 'Shell white',(.582,.488,.367) if rabbit else (.895,.818,.749),.434,coat=.061)
    rim=paint('Hazel rim' if rabbit else 'Hazel rim • Casement',(.045,.013,.004),.29,coat=.23)
    iris=paint('Chestnut iris' if rabbit else 'Amber iris • Casement',(.0481,.0177,.0049) if rabbit else (.081,.038,.019),.322,coat=.36)
    pupil=paint('Pupil • rabbit' if rabbit else 'Pupil • Casement',(.0031,.00135,.00068) if rabbit else (.0087,.0049,.0027),.204,coat=.168)
    for material in [iris,pupil,rim]:
        globe=material.node_tree.nodes['Principled BSDF']
        globe.inputs['Specular IOR Level'].default_value=.055
        globe.inputs['Coat Weight'].default_value=.037
        globe.inputs['Coat Roughness'].default_value=.216
        if not rabbit:
            # One smooth cornea across all three regions of the iris.
            globe.inputs['Specular IOR Level'].default_value=.042
            globe.inputs['Coat Weight'].default_value=.068
            globe.inputs['Coat Roughness'].default_value=.092
        if rabbit and material is iris:
            globe.inputs['Specular IOR Level'].default_value=.021
            globe.inputs['Coat Weight'].default_value=.009
        if rabbit and material is pupil:
            # Keep the window inlay, soften the broad grey reflections.
            globe.inputs['Specular IOR Level'].default_value=.002
            globe.inputs['Coat Weight'].default_value=.0009
            globe.inputs['Roughness'].default_value=.295
    glow=paint('Window light',(1,.969,.902),.195)
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.713
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.954,.868,1)
    ob=a.piece(key,'Body',key,'Eyes')
    radius=11.105 if rabbit else 14.27
    # The curved inlays face slightly outwards on the same pair of spheres.
    front=unit((.11444*s if rabbit else -.018*s,1,.03419 if rabbit else .019))
    across=unit(np.cross(front,[0,0,1]))
    above=np.cross(across,front)
    size=7.89 if rabbit else 6.254
    from cornea import inlay
    return inlay(ob,ctr,front,across,above,s,rabbit,radius,size,white,rim,iris,pupil,glow)

def alice(a):
    front_skin=material('Peaches and cream',(.627,.383,.241),.75,grain=.362)
    shadow=material('Contour',(.296,.138,.071),.718)
    lip=material('Rose lip',(.409,.128,.057),.667)
    lower=material('Apricot lip',(.569,.223,.118),.652)
    lash=material('Lashes',(.076,.021,.009),.669)
    brow=material('Copper brow',(.222,.105,.054),.818,grain=.49)
    warm=material('Umber recess',(.133,.052,.025),.837)
    mouth=material('Parted lips',(.047,.014,.006),.732)
    freckle=material('Speckles',(.273,.123,.062),.826)
    m=np.asarray(spline([
        (691.66,.72,.72,40.86),(692.98,10.42,12.84,39.12),(696.12,20.74,22.94,35.34),(701.08,29.24,34.21,27.23),
        (705,35.59,42.33,21.56),(712,41.76,49.32,15.64),(724,49.02,56.59,9.19),
        (737,54.29,61.89,2.1),(751,56.73,62.61,.14),(767,58.1,61.1,-.99),
        (782,55,55.78,-1.62),(795,47.48,48.54,-2.36),(805,36.73,38.4,-3.3),
        (812,24.1,25.9,-4),(816,11,12,-4.5),(817,.69,.79,-4.53)
    ],9))
    def section(z):
        return tuple(np.interp(z,m[:,0],col) for col in m.T[1:])
    def exp2(u,v):return exp(-u*u-v*v)
    def sculpt(x,z,f):
        x=abs(x)
        f+=6.96*exp2((x-27.8)/22.52,(z-733.1)/15.91)
        f+=2.91*exp2((x-31)/16.12,(z-716.8)/11.64)
        f+=2.12*exp2((x-25)/18,(z-771)/9.31)
        f-=1.24*exp2((x-23)/15.9,(z-754)/13.6)
        f+=4.74*exp2(x/9.01,(z-746.66)/14.51)+10.67*exp2(x/9.85,(z-735.59)/8.13)
        f+=4.87*exp2((x-6.42)/4.87,(z-734.23)/5.03)
        f-=1.92*exp2((x-4.68)/1.48,(z-732.37)/1.38)
        f+=1.09*exp2(x/2.83,(z-733.7)/3.37)+.95*exp2((x-2.01)/1.42,(z-727.95)/4.02)-.42*exp2(x/2.01,(z-727.6)/4.66)
        f+=3.08*exp2(x/6.88,(z-736.62)/5.21)-1.12*exp2(x/7.69,(z-729.08)/2.71)
        # Continue the centre line from the bridge to the philtrum.
        # The mouth, tooth profiles and nostrils use the same surface.
        f+=3.08*exp2(x/10.94,(z-735.32)/8.09)
        f+=1.46*exp2((x-5.8)/6.7,(z-734.99)/4.99)
        f+=3.89*exp2(x/13.57,(z-718.81)/8.05)
        f+=7.16*exp2(x/15.61,(z-719.74)/7.66)-1.41*exp2(x/8.24,(z-709.99)/3.41)+3.75*exp2(x/16.73,(z-704.36)/8.61)
        f-=1.09*exp2((x-11.82)/2.54,(z-715.8)/2.17)
        dx=x-24;dz=z-752
        # The skin flows over the eye on both sides. A tangent extension
        # of the sphere at the canthi avoids a sharp trench at the root
        # of the nose. Keep the centre under the eye for the rotating lids.
        upr=7.975 if dz>=-.2 else 7.72
        rho=sqrt((dx/11.38)**2+((dz+1.02*(dx/11.38)**2)/upr)**2)
        if rho<2.66:
            d=sqrt(dx*dx+dz*dz)
            q=min(12.45,d)
            depth=sqrt(14.27**2-q*q)
            n=exp2((dx+10.72)/7.71,dz/8.91)
            v=smooth((rho-.756+.032*n)/.408)
            orbit=45+depth-(d-q)*q/depth-.958+2.151*v
            cheek=1.99*exp2(dx/14.81,(dz+10.51)/6.58)
            bowl=1.76*exp2((dx+10.08)/6.09,(dz+.59)/9.84)
            valley=.63*exp2((dx+1.4)/13.6,(dz-9.17)/3.3)
            f-=smooth((2.66-rho)/.49)*(cheek+bowl+valley)
            # Round the intersection of the temple and outer lid.
            overlap=f-orbit
            width=.747
            blend=.5*(overlap+sqrt(overlap*overlap+width*width))
            t=smooth((rho-.861+.104*n)/(.629+.092*n))
            # Sweep a soft return around the outside corner, over the
            # lateral edge of the moving shell in a closed blink.
            temple=1.86*exp2((dx-12.72)/4.78,(dz+.24)/7.61)
            bridge=orbit+blend*t+temple*smooth((rho-.70)/.56)
            f+=smooth((2.22-rho)/.56)*(bridge-f)
            # Cover the lateral shoulders of the rolling shell. Round the
            # transition into the existing skin without touching the hinges.
            if dx>-.5 and rho<2.32:
                upper=dz>=0
                cap=exp(-((dx-7.53)/4.52)**2)
                r=15.29+1.08*cap if upper else 15.+.04*cap
                q=min(d,14.4)
                root=sqrt(r*r-q*q)
                above=45+root-(d-q)*q/root-f
                width=.645 if upper else .365
                if upper:
                    start=1.07-.172*smooth((dx-4.25)/3.54)
                    roll=smooth((rho-start)/(1.38-start))*smooth((dx+.5)/4.15)
                else:
                    roll=smooth((rho-.735)/.435)*smooth((dx-5.63)/2.7)
                roll*=smooth((abs(dz)-.5)/4)*smooth((2.32-rho)/.44)
                f+=.5*roll*(above+sqrt(above*above+width*width))
        return f
    def front(x,z):
        w,d,f=section(z)
        return sculpt(x,z,f+d*sqrt(max(0,1-(x/w)**2)))
    def cheek(x,depth,z):
        # Carry the lower cheek forward and out, tapering before the
        # orbit, ear root and lip hinges. Freckles follow the skin.
        u=abs(x)
        # Round and lift the nasal wings, including the painted nostril seats.
        if u<16. and 724.<z<744. and depth>54.:
            mask=smooth((16.-u)/6.)*smooth((depth-54.)/10.)
            mask*=smooth((z-724.)/6.)*smooth((744.-z)/5.)
            mask*=smooth((sqrt((u-24.)**2+(z-752.)**2)-13.)/4.)
            arch=mask*exp(-((z-734.6)/8.5)**2)
            # Keep a softly rounded tip and two low wings. Apply the same
            # field to the face, its pigmentation and the two nostril seats.
            x*=1.+.139*arch*smooth((u-3.63)/4.99)
            depth-=3.84*arch*exp(-(u/10.93)**2)
            depth+=mask*(.81*exp2((u-5.73)/4.2,(z-733.23)/4.27)-.63*exp2((u-10.42)/2.11,(z-732.97)/3.76))
            # Blend the paired nasal planes at the midline, inside the nostril seats.
            tip=smooth((2.19-u)/.89)*smooth((z-727.)/4.)
            depth+=1.71*mask*tip*exp2(u/1.29,(z-733.64)/4.32)
            z+=1.17*arch-.91*mask*exp2((u-6.02)/4.29,(z-731.34)/3.66)
        wing=exp(-((u-34.-.301*(z-712.))/17.5)**2)
        wing*=smooth((u-21.)/9.)*smooth((depth-19.)/23.)
        wing*=smooth((z-692.)/14.)*smooth((755.-z)/16.)
        wing*=smooth((sqrt((u-24.)**2+(z-752.)**2)-16.5)/10.)
        gain=wing*(3.46+.33*smooth((742.-z)/24.))
        # Taper the lower third towards the mouth while rounding the chin.
        # Keep the ears, sockets and oral hinge in their own local frames.
        jaw=smooth((u-13.)/14.)*smooth((47.-u)/10.)*smooth((depth-5.)/24.)
        jaw*=smooth((z-690.)/13.)*smooth((740.-z)/17.)
        x-=float(np.sign(x))*1.82*jaw
        depth+=1.46*jaw*smooth((724.-z)/16.)
        return [x+(.647 if x>0 else -.647)*gain,depth+.75*gain,z]
    def point(x,z,lift=0):return cheek(x,front(x,z)+lift,z)
    def complexion(x,z,v=1.):
        bl=v*(1.336*exp2((abs(x)-29.1)/16.15,(z-729.51)/14.23)+.755*exp2(x/11.73,(z-735.77)/7.27))
        shade=v*exp2((abs(x)-24)/15.9,(z-756.6)/11.98)
        flush=v*exp2(x/12.11,(z-717.54)/5.72)
        crease=v*(.461*exp2((abs(x)-5.67)/4.24,(z-731.55)/2.73)+.607*exp2(x/8.29,(z-711.03)/2.89)+.816*exp2((abs(x)-10.81)/2.56,(z-715.83)/2.21))
        # Soft umber in the orbital crease, beneath the lower lip and
        # where the philtrum turns under the end of the nose.
        warmth=v*(exp2((abs(x)-24.)/15.,(z-761.15)/4.21)+.557*exp2(x/7.37,(z-709.21)/2.86))
        form=v*exp2((abs(x)-10.34)/7.71,(z-738.42)/11.34)
        seat=exp2((abs(x)-46.)/12.,(z-725.41)/16.42)
        crease+=.379*v*exp2((abs(x)-9.8)/2.35,(z-732.6)/3.46)
        # A soft ochre underglaze follows the cheek and the turn of the chin.
        ochre=v*(exp2((abs(x)-18.)/31.,(z-704.6)/14.6)
                 +.8*exp2((abs(x)-3.4)/10.23,(z-734.3)/6.7))
        return [.532-.019*bl-.114*seat-.063*shade-.133*flush-.174*crease-.091*warmth-.047*form-.043*ochre,
                .312-.066*bl-.059*seat-.045*shade-.119*flush-.137*crease-.078*warmth-.037*form-.027*ochre,
                .163-.033*bl-.039*seat-.032*shade-.087*flush-.076*crease-.049*warmth-.015*form-.011*ochre,1]
    head=a.piece('Face','Body',('face',0),'Head')
    rows=[];colors=[]
    for z,w,d,f in m:
        row=[]
        for t in cycles(288):
            x=w*sin(t);depth=f+d*cos(t)
            v=float(smooth(cos(t)*3.2))
            depth+=v*(sculpt(x,z,depth)-depth)
            point_on_face=cheek(x,depth,z)
            if z<707.:
                # Lift the underside behind the jaw and round the front on
                # either side of the centre. Leave the chin cap in place.
                u,h,_=point_on_face
                jaw_lift=1.02*smooth((h+12.)/15.)*(1.-smooth((h-27.)/12.))
                round_chin=1.35*smooth((h-39.)/12.)*smooth((abs(u)-2.)/16.)
                point_on_face[2]+=(jaw_lift-round_chin)*smooth((707.-z)/9.)
                # Ease the hollow where the chin meets the lower cheek.
                # This section already travels rigidly with the mandible.
                roll=exp(-((abs(u)-25.)/6.75)**2)*smooth((h-30.)/11.)
                roll*=smooth((abs(u)-7.)/5.)*smooth((41.-abs(u))/6.)
                point_on_face[2]-=1.26*roll*smooth((707.-point_on_face[2])/7.6)
            row.append(point_on_face)
            colors.append(complexion(x,z,v))
        rows.append(row)
    head.surface(rows,front_skin,cap=True)
    head.colors=colors
    nt=front_skin.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Specular IOR Level'].default_value=.202
    bs.inputs['Subsurface Weight'].default_value=.155
    bs.inputs['Subsurface Scale'].default_value=.00467
    attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Blush';attr.location=(-519,425)
    # A fine, spatially varied porcelain finish over the vertex complexion.
    # The complexion travels with the skin as the jaw opens.
    noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
    noise.inputs['Scale'].default_value=327
    noise.inputs['Roughness'].default_value=.704
    dye=nt.nodes.new('ShaderNodeValToRGB')
    ramp=dye.color_ramp
    ramp.elements[0].position=.266
    ramp.elements[0].color=(.249,.191,.144,1)
    ramp.elements[1].position=.733
    ramp.elements[1].color=(1.74,1.64,1.54,1)
    ramp.elements.new(.494).color=(1.,.992,.985,1)
    nt.links.new(noise.outputs['Fac'],dye.inputs['Fac'])
    glaze=nt.nodes.new('ShaderNodeMixRGB')
    glaze.blend_type='MULTIPLY'
    glaze.inputs[0].default_value=.396
    nt.links.new(attr.outputs['Color'],glaze.inputs[1])
    nt.links.new(dye.outputs['Color'],glaze.inputs[2])
    nt.links.new(glaze.outputs['Color'],bs.inputs['Base Color'])
    dye.location=(-525,254);glaze.location=(-235,331)
    head.finish()
    # Both sides of the hinge share the cheek's pore scale, pigmentation
    # and translucence. Keep a separate slot for later makeup changes.
    lid=front_skin.copy()
    lid.name='Alice | Eyelids'
    def disk(ob,x,z,rx,rz,mat):
        v=[point(x,z,.112)]+[point(x+rx*cos(t),z+rz*sin(t),.082) for t in cycles(8)]
        ob.add(v,[(0,i+1,(i+1)%8+1) for i in range(8)],mat)
    dots=a.piece('Freckles','Body',('face',0),'Head')
    accent=material('Deep speckles',(.151,.058,.024),.781)
    dots.slots.extend([freckle,warm,accent])
    # Support the pigment on the actual nose planes. Opposite diagonal
    # splits of the skin can differ, so use their shared outer envelope.
    mesh=head.obs[0].data
    mesh.calc_loop_triangles()
    skin=xyz(head.obs[0])
    ids=field(mesh.loop_triangles,'vertices',3,np.int32)
    local=(abs(skin[:,0])<8)&(abs(skin[:,2]-732)<5)&(skin[:,1]>54)
    triangles=skin[ids[local[ids].any(axis=1)]]
    triangles[:,:,0]=abs(triangles[:,:,0])
    ta,tb,tc=np.moveaxis(triangles,1,0)
    def nostril(s,r,t):
        x,_,z=point(s*(4.4+r*1.321*cos(t)),732.36+r*(1.008*sin(t)+.112*cos(t)))
        u,v,w=(tb-ta).T
        d,e,f=(tc-ta).T
        det=u*f-w*d
        i,j=abs(x)-ta[:,0],z-ta[:,2]
        p,q=(i*f-j*d)/det,(j*u-i*w)/det
        inside=(p>=-1.e-7)&(q>=-1.e-7)&(p+q<=1.0000001)
        support=np.max((ta[:,1]+p*v+q*e)[inside])
        return [x,support+.164,z]
    for s in (-1,1):
        rng=random.Random(38491)
        for cx,z,w,d,n in [(29,733.1,10.79,6.93,89),(11,738,5,3.12,18),(24,790,12,7,84)]:
            for i in range(n):
                xx=abs(rng.gauss(cx,w));zz=rng.gauss(z,d)
                radius=rng.uniform(.137,.542)*(.82 if zz>778 else (.84 if xx<12 or xx>41 else 1.))
                if xx>49 or (742<zz<778) or zz<721 or zz>800:continue
                # Deepen the existing small cluster at the crest of each cheek.
                fleck=accent if (xx-23.5)**2+(zz-734.2)**2<2.1**2 else freckle
                disk(dots,s*xx,zz,radius*1.027,radius*1.044,fleck)
        eye(a,s)
        from expression import lids
        lids(a,s,lid,shadow,lash)
        for label in ('Upper eyelid','Lower eyelid'):
            layer=a.parts[pair(label,s)]
            layer.painted_slots={lid.name}
            layer.colors=[complexion(x,z) for x,y,z in layer.v]
        e=a.piece(pair('Eye crease',s),'Body','Head','Eyes')
        seq=[]
        for j in range(41):
            t=pi*j/40
            u=cos(t)*11.34
            z=752+sin(t)*7.94-1.87*cos(t)**2
            seq.append((s*(24+u),z,.085+.891*sin(t)**.71))
        e.tube([point(x,z+2.78*k,.254) for x,z,k in seq],[k*.243 for x,z,k in seq],shadow)
        b=a.piece(pair('Brow',s),'Body',pair('Brow',s),'Eyes')
        # A soft elliptical undercoat and short whiskers laid along the
        # arch. Both the outside edge and the tips follow the moving brow.
        points=spline([(13.42,774.17,.304),(14.21,774.94,1.47),(16.54,775.93,1.71),
            (21.84,776.44,1.56),(28.81,774.13,1.215),(34.08,771.06,.821),(40.71,764.49,.123)],6)
        # Fill and raise the inner arch, preserving the outer tail.
        points=[(x,z+.56*smooth((30.-x)/12.),
                 r*(1.+.23*smooth((35.-x)/12.))) for x,z,r in points]
        # Refit the medial end across the forehead. The outer end,
        # its temples and the joint at the tail stay in their sockets.
        def crest(x,z,offset):
            x-=1.59*smooth((37.-x)/13.)*smooth((x-8.)/6.)
            return point(s*x,z,offset)
        spine=np.asarray([crest(x,z,.119) for x,z,_ in points])
        b.tube(spine,[r*.755 for x,z,r in points],brow,n=12,aspect=.771)
        arc=np.asarray(points)
        for i in range(108):
            start=rng.uniform(12.32,39.65)
            reach=min(40.82-start,rng.uniform(1.63,3.72))
            span=rng.uniform(-.94,.97)
            rise=rng.uniform(.13,.5)+.46*smooth((21.-start)/7.)
            hair=[]
            for t in (0.,.314,.704,1.):
                x=start+t*reach
                z=np.interp(x,arc[:,0],arc[:,1])
                r=np.interp(x,arc[:,0],arc[:,2])
                v=span+(t-.43)*rise
                f=.122+r*(.689*sqrt(max(.025,1.-v*v))+.177*sin(pi*t)-.19*(1.-t)**4)
                # Seat the inner arch strokes in the brow's curved base.
                # The outer three rings still follow the sculpted profile.
                if t==0. and 15.75<x<25.5:
                    hair.append([np.interp(x,arc[:,0],column) for column in spine.T])
                else:
                    hair.append(crest(x,z+r*v,f))
            b.tube(hair,[.117,.181,.099,.012],brow,n=4)
        ear=a.piece(pair('Ear',s),'Body','Head','Head')
        from alice_pinna import fit_ear
        fit_ear(ear,s,front_skin)
        dots.surface([[nostril(s,r,t) for t in cycles(24)] for r in (.005,.28,.61,.8,1)],warm)
    lips=a.piece('Mouth','Body',('face',0),'Head')
    # Curved vermilion rolls with a recessed opening and a tapered commissure.
    rows=spline([(0,722.57,718.63,715.89,712.53),(2.65,723.43,718.73,715.99,712.87),
        (5.79,721.63,718.24,716.04,713.64),(8.44,719.61,717.63,716.16,714.16),
        (10.51,717.88,716.93,715.75,715.01),(12.47,716.33,716.15,715.91,715.72)],8)
    points=[(-x,*v) for x,*v in rows[:0:-1]]+rows
    def pout(k,i,v):
        x=k[0];z=k[i]*(1-v)+k[i+1]*v
        u=abs(x)/12.47
        if i==1:lift=.08+1.69*v+1.59*sin(pi*v)+.057*cos(1.3*x)*sin(pi*v)
        if i==2:lift= .267+(1.493+.047*v)*(1-sin(pi*v))**2.05
        if i==3:lift=1.792*(1-v)+1.81*sin(pi*v)
        return point(x*1.029,z+.288-.71*u,.112+(1-u**1.95)*lift)
    lips.colors=[]
    for i,mat,red in [(1,lip,(.218,.050,.022)),(2,mouth,(.042,.009,.002)),(3,lower,(.417,.152,.093))]:
        rolls=np.linspace(0,1,17)
        lips.surface([[pout(k,i,v) for v in rolls] for k in points],mat,around=False)
        # Fade the lip into the surrounding skin at the philtrum and corners.
        for k in points:
            u=abs(k[0])/12.47
            for v in rolls:
                hue=1.-.971*smooth((u-.476)/.524)
                if i==1:hue*=smooth(v/.436)
                if i==2:hue=.583+.417*hue
                if i==3:hue*=smooth((1.-v)/.738)
                lips.colors.append([*lerp((.454,.226,.139),red,hue),1.])
        nt=mat.node_tree
        blush=nt.nodes.new('ShaderNodeVertexColor');blush.layer_name='Blush';blush.location=(-377,286)
        pearl=nt.nodes['Principled BSDF']
        pearl.inputs['Subsurface Weight'].default_value=.092 if i!=2 else 0
        pearl.inputs['Subsurface Scale'].default_value=.0024
        nt.links.new(blush.outputs['Color'],pearl.inputs['Base Color'])
    teeth=material('Porcelain edge',(.318,.196,.136),.763)
    front_teeth=a.piece('Front teeth','Body','Head','Head')
    for s in (-1,1):
        # A rounded incisal edge turns under the lip, pinned to the head.
        # Each vertical section is closed around the depth of the tooth.
        def incisor(u,v):
            x=.039+u*2.69
            arch=718.58-.126*u+.024*sin(u*pi)
            bottom=arch-1.17+.433*(2.*u-1.)**4
            height=arch+.52-bottom
            z=bottom+height*(.5+.5*cos(v))
            depth=.466+.683*sin(v)*(.88+.12*sin(pi*u))
            return point(s*x,z,depth)
        front_teeth.surface([[incisor(u,v) for v in cycles(16)] for u in np.linspace(0,1,16)],teeth,cap=True)

def build(a):
    if a.rabbit:rabbit(a)
    else:alice(a)


def oral_keep(paths,radii,lower):
    # Keep strands clear of the swept lining and the fixed dental seats.
    # Work in hinge coordinates. Drop is positive toward the chin.
    import palate
    grid,weight=palate.pattern()
    x,f,d=grid.transpose(2,0,1)
    w=1.-weight if lower else weight
    stops=[]
    for a in np.linspace(0.,np.deg2rad(-22. if lower else 22.),5):
        y=f+w*(f*(cos(a)-1.)-d*sin(a))
        z=d+w*(d*(cos(a)-1.)+f*sin(a))
        stops.append(np.stack((x,y,z),axis=-1))
    v=np.asarray(stops)
    # Include the two end caps. Take each of the 32 mirrored
    # panels between adjacent poses with a margin for the curved arc.
    v=v[:,:,:33]
    v=np.concatenate((v[:,:1,::-1],v,v[:,-1:,::-1]),axis=1)
    blocks=np.stack([v[i:i+4,j:j+12,k:k+32] for i in (0,1)
                     for j in (0,1) for k in (0,1)])
    low=blocks.min(axis=0).reshape(-1,32,3)
    high=blocks.max(axis=0).reshape(-1,32,3)
    keep=np.ones(len(paths),dtype=bool)
    # Cull by the entire strand so changes to the ruff length remain safe.
    room=(radii.max(axis=1)*1.53+.13)[:,None]
    lower_bound=paths.min(axis=1)-room
    upper_bound=paths.max(axis=1)+room
    ids=np.where(np.all((lower_bound<=[19.,81.,55.]) &
                        (upper_bound>=[-19.,16.,-21.]),axis=1))[0]
    p=paths[ids]
    a,b=p[:,:-1].reshape(-1,3),p[:,1:].reshape(-1,3)
    r=(1.53*np.maximum(radii[ids,:-1],radii[ids,1:])).reshape(-1,1)+.13
    lo=np.minimum(a,b)-r
    hi=np.maximum(a,b)+r
    xlo,xhi=lo[:,0].copy(),hi[:,0].copy()
    lo[:,0]=np.maximum(0.,np.maximum(xlo,-xhi))
    hi[:,0]=np.maximum(-xlo,xhi)
    # Test the upper lip and enamel in fixed skull coordinates.
    hit=np.zeros(len(a),bool)
    prev_lo,prev_hi=np.minimum(a,b),np.maximum(a,b)
    for t in np.linspace(0.,np.deg2rad(22.),13 if lower else 1):
        m=np.array([[1.,0.,0.],[0.,cos(t),sin(t)],[0.,-sin(t),cos(t)]])
        qa,qb=a@m,b@m
        bot=np.minimum(prev_lo,np.minimum(qa,qb))-r
        top=np.maximum(prev_hi,np.maximum(qa,qb))+r
        prev_lo,prev_hi=np.minimum(qa,qb),np.maximum(qa,qb)
        centre=np.array([0.,58.92,18.52])
        gap=np.maximum(0.,np.maximum(bot-centre,centre-top))
        hit|=((gap/[12.52,10.25,8.48])**2).sum(axis=1)<=1.
        hit|=(lo[:,0]<6.9)&(bot[:,1]<74.4)&(top[:,1]>68.3)&(bot[:,2]<25.6)&(top[:,2]>14.)
    # Refine potential crossings in the local normal of each face.
    block=blocks.reshape(8,-1,32,3)
    normal=np.cross(block[1]-block[0],block[2]-block[0])
    normal/=np.maximum(np.linalg.norm(normal,axis=-1,keepdims=True),1.e-10)
    slab=(normal*block).sum(axis=-1)
    for j in range(32):
        u,t=low[:,j],high[:,j]
        ix=np.where((~hit)&np.all((lo<=t.max(0))&(hi>=u.min(0)),axis=1))[0]
        if len(ix):
            i,k=np.where(np.all((lo[ix,None,:]<=t)&(hi[ix,None,:]>=u),axis=2))
            row=ix[i]
            n=normal[k,j].copy()
            n[:,0]*=np.where(a[row,0]+b[row,0]<0.,-1.,1.)
            pa,pb=(a[row]*n).sum(1),(b[row]*n).sum(1)
            near=np.minimum(pa,pb)-r[row,0]<=slab[:,k,j].max(0)
            near&=np.maximum(pa,pb)+r[row,0]>=slab[:,k,j].min(0)
            near|=a[row,0]*b[row,0]<0.
            hit[row[near]]=True
    keep[ids[hit.reshape(-1,3).any(axis=1)]]=False
    return keep

def oral_coat(ob,pivot,lower=False):
    # Filter after the seeded groom so retained strands keep their shape
    # and dye. Each of these coats uses four control points per strand.
    src=ob.data
    xyz=field(src.attributes['position'].data,'vector',3).reshape(-1,4,3)
    radii=field(src.attributes['radius'].data,'value',1).reshape(-1,4)
    q=xyz*np.array([1.,-1.,-1.])/U+[0.,0.,pivot]
    keep=oral_keep(q,radii/U,lower)
    if np.all(keep):return ob
    dst=bpy.data.hair_curves.new(src.name)
    dst.add_curves([4]*int(keep.sum()))
    dst.attributes['position'].data.foreach_set('vector',xyz[keep].ravel())
    rd=dst.attributes.new('radius','FLOAT','POINT')
    rd.data.foreach_set('value',radii[keep].ravel())
    for slot in src.materials:dst.materials.append(slot)
    tone=field(src.attributes['material_index'].data,'value',1,np.int32).ravel()
    dst.attributes.new('material_index','INT','CURVE').data.foreach_set('value',tone[keep])
    old_name=src.name
    ob.data=dst
    bpy.data.hair_curves.remove(src)
    dst.name=old_name
    return ob

def dyed_down(part,ob):
    """Keep the pigment of each lock on its own native curve material."""
    from fibre import _fibres
    src=ob.data
    xyz=field(src.attributes['position'].data,'vector',3).reshape(-1,4,3)
    radii=field(src.attributes['radius'].data,'value',1).reshape(-1,4)
    ids=field(src.attributes['material_index'].data,'value',1,np.int32).ravel()
    assert len(xyz)==len(radii)==len(ids) and 0<=ids.min()<=ids.max()<len(src.materials)
    # Separate draw groups, all bound to the same face or jaw asset.
    # Preserve the groomed coordinates, per-hair width and root position.
    for index,material in enumerate(src.materials):
        take=ids==index
        if not np.any(take):continue
        part.link(_fibres(src.name+' · '+str(index),xyz[take],radii[take],material))
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.hair_curves.remove(src)

def rabbit(a):
    p=a.pattern
    c=p.crown
    ivory=paint('Ivory undercoat • Face',(.697,.541,.418),.883,sheen=.093,texture=.339)
    wisp=paint('White silk',(.995,.951,.866),.616)
    rose=paint('Warm petal',(.621,.379,.261),.846,texture=.57)
    pink=paint('Deep pink',(.382,.233,.181),.852,sheen=.08,texture=.52)
    shadow=paint('Shadow',(.096,.035,.021),.67)
    nose=paint('Blossom',(.561,.247,.155),.813,texture=.557)
    brass=paint('Worn brass',(.271,.134,.032),.29,.879)
    gold=paint('Polished gold',(.206,.117,.037),.224,.944)
    edge=paint('Chased rim',(.682,.438,.159),.196,.935)
    def skull(x,f,z):
        x=np.abs(x);z=z-c
        q=(x,f,z)
        base=egg(q,(0,-1.85,1.74,60.23,63.96,55.3))
        for dims,k in [((0,-10,-13.21,61.97,49.57,26.24),9),((32,-1,-15.48,32.45,44.25,25.39),11),
                       ((39,-35.81,-14.14,15.78,24.8,12.67),7),((0,31,-22,49.35,38.62,28.82),8),((0,55.09,-5.18,26.99,26.1,25.41),10),
                       ((0,61.07,1.31,18.19,10.96,15.14),4.77),((0,47.26,-36.95,21.07,16.9,13.21),6.1),((12.88,59.94,-24.97,26.95,29.39,21.64),5.87),((26.58,44.17,12,17.42,15.38,19.74),8)]:
            base=merge(base,egg(q,dims),k)
        base=-merge(-base,egg(q,(26.58,60.09,13,12.58,11.44,11.98)),2.56)
        # The rims and spring bridge rest in a shallow seat around the orbit.
        radial=np.sqrt(((x-31.6)/19.36)**2+((z-13.22)/20.47)**2)
        depth=66.71-3.86*(x-31.6)/19.36-3.39*(z-13.22)/20.47
        # Round the inner brow behind the lens, leaving the full section of
        # the wire and the shallow meniscus in front of the solid muzzle.
        groove=np.maximum((radial-1.144)*19.51,(depth-2.161-f)*.94)
        base=-merge(-base,groove,2.69)
        arch=np.maximum(8.61-z,np.maximum(x-11.84,73.03-.042*x*x-.48*(z-17)-f))
        base=-merge(-base,arch,2.86)
        return -merge(-base,egg(q,(0,84,-27.76,1.31,5.6,10.41)),1.75)
    head=a.piece('Face','Body','Head','Head')
    face=head.solid(skull,(-77,-75,c-70),(77,95,c+69),1.31,ivory)
    # Refit the silhouette behind the eye sockets. Reuse the same spatial
    # adjustment for the temples of the spectacles, with a little ease.
    def back_profile(points,amount):
        v=np.asarray(points,dtype=float).copy()
        f=v[:,1].copy();z=v[:,2]-c
        lift=smooth((z+6.)/28.)
        mask=amount*smooth((13.-f)/45.)*smooth((z+55.)/26.)*smooth((52.-z)/18.)
        v[:,0]*=1.-mask*(.19+.106*lift)
        v[:,1]+=mask*(9.+6.*lift)
        v[:,2]-=amount*5.7*smooth((z-14.)/42.)
        return v
    # Seat the projecting nose on a tapered centre of the paired cheek pads.
    # Reuse this continuous deformation for the mouth seam and whisker roots.
    def snout(points, support=False):
        q=np.array(points,dtype=float,copy=True)
        if len(q)==0:return q
        x,f,h=q.T
        w=smooth((f-69.)/18.)*smooth((8.-(h-c))/14.)*smooth((23.-np.abs(x))/13.)
        q[:,0]=x*(1.+.066*w)
        q[:,1]=f+8.*w
        q[:,2]=h+.65*w
        # Seat the underside of the short central seam on the paired pads.
        z=q[:,2]-c
        if support:
            floor=np.interp(z,[-43,-33,-29,-24.5,-20.3,-16,-12,4],
                               [77,92.01,95.41,96.65,97.40,98.05,99.25,96.])
            seat=smooth((f-74.)/9.)*smooth((5.5-np.abs(x))/4.)
            seat*=smooth((z+41.)/7.)*smooth((3.-z)/17.5)
            q[:,1]+=.79*seat*np.maximum(0.,floor-f)
        # Recess the lower crease and both adjoining pads together.
        fold=smooth((f-75.)/12.)*smooth((-z-26.75)/6.7)*smooth((16.-np.abs(x))/10.)
        q[:,1]-=4.42*fold
        q[:,2]-=1.52*fold
        # The paired pads stand proud on either side of the central cleft.
        # Keep the hinge, upper teeth, eyelids and nose seat unchanged.
        a=np.abs(q[:,0])
        pads=smooth((a-5.8)/6.7)*smooth((42.-a)/22.)
        pads*=smooth((q[:,1]-58.)/20.)*smooth((-z-9.)/10.)*smooth((z+40.5)/9.)
        q[:,0]+=1.7*np.sign(q[:,0])*pads
        q[:,1]+=3.53*pads
        q[:,2]+=.26*pads
        return q
    def nose_fit(points):
        q=snout(points)
        if len(q):
            q[:,0]*=1.012
            q[:,1]+=.95
            q[:,2]=c-8.8+(q[:,2]-c+8.8)*1.113-1.18
            # Round the nose and both nostril inlays together over the cleft.
            a=np.abs(q[:,0])
            front=smooth((q[:,1]-86.)/9.)
            centre=smooth((11.-a)/8.)
            lower=smooth((c-q[:,2]-7.)/7.)
            q[:,0]*=.956
            q[:,1]+=front*centre*(.84+.53*lower)
            q[:,2]-=front*(1.13+1.37*centre*lower)
        return q
    profile=snout(back_profile(xyz(face),.85),support=True)
    face.data.vertices.foreach_set('co',(profile*AXIS*U).astype(np.float32).ravel())
    face.data.update()
    def brush(q,n,span):
        x,f,z=(q*AXIS-[0,0,c]).T
        cheeks=np.clip((-z-3)/26,0,1)*np.clip((49-f)/39,0,1)
        puff=np.clip((f-28)/25,0,1)
        high=np.clip((z-13)/39,0,1)
        socket=np.exp(-((np.abs(x)-26.58)/14.15)**2-((z-13)/13.38)**2)*np.clip((f-31)/12,0,1)
        lips=np.exp(-(x/9.81)**2-((z+28)/18.71)**2)*np.clip((f-42)/22,0,1)
        rad=np.hypot((abs(x)-31.6)/19.36,(z-13.22)/20.47)
        lens=np.exp(-((rad-.95)/.29)**2)*smooth((f-41)/17)
        bridge=np.exp(-(x/13.8)**4-((z-15.15)/6.7)**2)*smooth((f-43.)/12.)
        span[:,0]*=1.-.94*bridge
        pad=np.exp(-(x/13.2)**4-((z+9.2)/8.85)**4)*smooth((f-67)/14.)
        span[:,0]*=1.-.945*pad
        # Soften the line just under the spectacles. Let the ruff spread
        # behind the cheek while keeping the rim clear.
        span[:,0]*=1.-.19*smooth((f-53.)/17.)
        # Keep the long fibres behind the jaw. A shorter coat shows
        # the curve of the cheek under the spectacles.
        down=smooth((-z+4.5)/22.)*smooth((75.-f)/24.)
        span[:,0]*=1.-.281*down
        span[:,0]*=1.+.047*np.sin(1.36*f+.281*z+1.482*np.abs(x))
        span[:,0]*=(1+1.43*cheeks-.167*puff+.259*high)*(1-.99*socket)*(1-.79*lips)*(1-.96*lens)
        # Trim only the inside of the upper lip. The lower jaw and its
        # own fibres can swing past this pad without brushing the enamel.
        pocket=smooth((12.3-np.abs(x))/4.)*smooth((f-48.)/8.)
        pocket*=smooth((81.7-f)/5.)*smooth((-z-36.5)/4.)
        span[:,0]*=1.-.989*pocket
        flow=np.column_stack([np.tanh(x/20)*(.96+.262*cheeks),.478+1.422*cheeks,
                            -1.11+1.49*high+.993*cheeks-.119*np.sin(abs(x)*.19+f*.356)])
        return flow,span
    whisk=oral_coat(coat_fur([face],4.72,6.58,groom=brush,name='Face and cheek ruff',crown=c,width=.129,color=(.704,.579,.448)),c-22.)
    # Turn the two orbital cups around fixed spherical centres. Apply the
    # same radial falloff to the roots and all control points of the ruff.
    from axes import ORBIT_ANGLE,orbital_basis,orbit_shift
    def cheek_roll(q):
        # Round the lower cheek outside the sweep of the jaw.
        x,f,h=q.T
        a=np.abs(x)
        z=h-c
        band=smooth((a-12.)/9.)*smooth((47.-a)/11.)
        band*=smooth((f-46.)/17.)*smooth((88.-f)/11.)
        band*=smooth((np.hypot(x/24.,(f-49.)/30.)-1.16)/.14)
        q[:,2]-=1.31*band*smooth((-z-26.)/11.)*smooth((z+45.)/7.)
        # Round the outer muzzle down into the cheek. The same field
        # carries both cheek pads, their guard hairs and whisker roots.
        z=q[:,2]-c
        pad=smooth((a-14.)/14.)*smooth((47.-a)/10.)
        pad*=smooth((f-54.)/16.)*smooth((97.-f)/8.)
        pad*=smooth((np.hypot(a/24.,(f-49.)/30.)-1.16)/.14)
        tuck=pad*smooth((f-63.)/11.)*smooth((-z-12.)/9.)*smooth((z+43.)/12.)
        drop=pad*smooth((-z-14.)/14.)*smooth((z+52.)/10.)
        q[:,0]-=np.sign(x)*1.78*tuck
        q[:,2]-=3.67*drop
        return q
    def orbit_fit(points):
        q=np.array(points,dtype=float,copy=True)
        for side in (-1,1):
            shift=orbit_shift(side)
            center=a.spec[pair('Eye',side)][1]-shift
            rel=q-center
            r=np.linalg.norm(rel,axis=1)
            angle=-side*radians(ORBIT_ANGLE)*smooth((23.8-r)/10.3)
            ca,sa=np.cos(angle),np.sin(angle)
            q[:,0]=center[0]+rel[:,0]*ca-rel[:,1]*sa
            q[:,1]=center[1]+rel[:,1]*ca+rel[:,0]*sa
            # Rigid out to the lid return, then blend into the temple.
            q+=smooth((24.-r)/10.5)[:,None]*shift
        return (cheek_roll(q)*AXIS*U).astype(np.float32).ravel()
    face.data.vertices.foreach_set('co',orbit_fit(xyz(face)))
    face.data.update()
    fiber_points=whisk.data.attributes['position'].data
    control=orbit_fit(field(fiber_points,'vector',3)*AXIS/U).reshape(-1,4,3)
    # Keep a close nap where the inner orbital cup meets the moving globe.
    # Scale the length and thickness together about the attached root.
    radius_data=whisk.data.attributes['radius'].data
    thickness=field(radius_data,'value',1).reshape(-1,4)
    for side in (-1,1):
        center=np.asarray(a.spec[pair('Eye',side)][1])*AXIS*U
        distance=np.linalg.norm(control-center,axis=2)/U
        lash_margin=smooth((11.605-distance.min(axis=1))/.25)
        lash_margin*=smooth((distance.max(axis=1)-10.605)/.25)
        keep=1.-.96*lash_margin
        root=control[:,:1]
        control[:,1:]=root+(control[:,1:]-root)*keep[:,None,None]
        thickness*=keep[:,None]
    # Keep a close nap along the split of the muzzle and under the rear ruff.
    # Work on the comb after sampling to keep the anchored roots and colour.
    x,f,z=(control[:,0]*AXIS/U-[0.,0.,c]).T
    x=np.abs(x)
    rear=smooth((15.-f)/17.)*smooth((-z-24.)/14.)*smooth((f+50.)/25.)
    line=-34.3-.565*np.minimum(x,8.)-.165*np.maximum(x-8.,0.)
    cleft=smooth((f-73.)/10.)*smooth((23.-x)/11.)
    cleft*=smooth((z-line+3.)/4.)*smooth((line+10.-z)/7.)
    keep=(1.-.30*rear)*(1.-.428*cleft)
    # Comb the guard hairs away from the split under the nose.
    column=smooth((f-82.)/9.)*smooth((10.-x)/6.)*smooth((-z-6.)/7.)*smooth((z+38.)/8.)
    keep*=1.-.37*column
    # Let the fine pile vary across the pad, clear of the lens and lip.
    nap=smooth((x-16.)/8.)*smooth((51.-x)/8.)*smooth((f-42.)/15.)
    nap*=smooth((91.-f)/13.)*smooth((-z-14.)/9.)*smooth((z+42.)/9.)
    keep*=1.+.121*nap*(.92+.52*np.sin(1.81*x+.73*f+.49*z))
    # Trim long cheek guards while preserving their normal attachment.
    # The thinner, shorter pile leaves the cheek pad round at the seam.
    soft=smooth((x-9.)/20.)*smooth((8.-z)/16.)*smooth((z+49.)/18.)
    soft*=smooth((f+50.)/32.)*smooth((89.-f)/34.)
    keep*=1.-.453*soft
    thickness*=1.-.09*soft[:,None]
    control[:,1:]-=(control[:,1:]-control[:,:1])*(1.-keep[:,None,None])
    thickness*=keep[:,None]
    fiber_points.foreach_set('vector',control.astype(np.float32).ravel())
    radius_data.foreach_set('value',thickness.astype(np.float32).ravel())
    dyed_down(head,whisk)
    button=a.piece('Nose','Body','Head','Head')
    def pad(x,f,z):
        x=np.abs(x);z=z-c
        q=(x,f,z)
        centre=egg(q,(0,84.43,-9.42,7.14,6.89,6.22))
        wing=egg(q,(5.11,84.89,-8.41,5.418,6.51,4.52))
        soft=merge(centre,wing,4.36)
        inset=egg((x,f,z-x*.49),(5.16,91.95,-13.86,4.,2.08,1.63))
        return -merge(-soft,inset,.79)
    tip=button.solid(pad,(-15,72,c-21),(15,95,c+2),.57,nose)
    tip.data.vertices.foreach_set('co',(nose_fit(xyz(tip))*AXIS*U).astype(np.float32).ravel())
    tip.data.update()
    mouth=a.piece('Mouth','Body',('lining','Jaw'),'Head')
    cleft=paint('Muzzle crease',(.102,.054,.03),.79)
    mouth.tube([(0,d,c+z) for d,z in [(89.5,-13.78),(87.62,-21),(85.32,-29),(83.19,-34.4)]],[.916,1.32,1.27,1.68],cleft,n=9,k=4)
    # The lower jaw has its own hinge. Incisors stay with the skull when
    # the chin lowers. The curved inner lip fills the opening behind them.
    lip=paint('Rosewood lip',(.197,.068,.041),.75)
    enamel=paint('Milk enamel',(.799,.697,.529),.47)
    mouth.ball([0,58.92,c-40.52],[12.52,10.25,8.48],lip,n=46)
    # A two-bone lining unfolds behind the teeth. The outer seam
    # and upper lip retain full Head influence even at the open stop.
    import palate
    mucosa=paint('Inner cheek',(.083,.029,.022),.793)
    outside=paint('Lower cheek',(.451,.307,.221),.817,sheen=.069)
    for s in (-1,1):
        mouth.tube([(s*x,d,c+z) for x,d,z in [(0,83.19,-34.4),(3.64,81.92,-37.44),(6.25,79.55,-40.58),(12,75.55,-42.72)]],
                   [1.62,1.21,.713,.125],cleft,n=8,k=4)
    palate.add(mouth,c-22.,outside,mucosa)
    chin=a.piece('Chin','Body','Jaw','Head')
    chin.ball([0,49.94,c-41.55],[23.88,29.27,13.98],ivory,n=58)
    # Recess only the inside surface in circles concentric with the jaw hinge.
    # This leaves room for the stationary inner lip and both upper teeth.
    q=np.asarray(chin.v,dtype=float)
    x,f,z=q.T
    pivot=c-22.
    radius=np.hypot(f,z-pivot)
    angle=np.arctan2(pivot-z,f)
    fore=smooth((radius-64.)/10.)
    width=14.4-5.9*fore
    gate=smooth((radius-41.)/10.)*smooth((79.95-radius)/2.1)
    gate*=smooth((width+4.05-np.abs(x))/4.35)
    floor=29.25-1.9*smooth((radius-66.)/9.)-2.5*smooth((59.-radius)/6.)
    floor-=.012*x*x*(1.-fore)
    cap=smooth((radius-67.)/8.)
    limit=(28.96-.83*(radius-77.)-.029*x*x)*cap+40.*(1.-cap)
    turn=gate*np.maximum(0.,np.minimum(floor,limit)/radius-angle)
    # Share a little of the turn with adjacent rings on the 58-column surface.
    v=turn.reshape(-1,58)
    u=np.pad(v,((1,1),(0,0)),mode='edge')
    turn=.69*v+.0775*(u[:-2]+u[2:]+np.roll(v,1,1)+np.roll(v,-1,1))
    angle+=turn.ravel()
    q[:,1]=radius*np.cos(angle)
    q[:,2]=pivot-radius*np.sin(angle)
    chin.v=q.tolist()
    lower=chin.finish()
    def jaw_down(points,n,span):
        # Keep the enamel pocket free of long guard hair.
        x,f,z=(points*AXIS-[0.,0.,pivot]).T
        cavity=smooth((17.-np.abs(x))/6.)*smooth((f-41.)/7.)
        cavity*=smooth((n[:,2]+.32)/.44)
        span[:,0]*=1.-.987*cavity
        return np.broadcast_to((0.,-.52,-.96),points.shape),span
    dyed_down(chin,oral_coat(coat_fur([lower],3.72,5.02,groom=jaw_down,name='Chin down',width=.134,color=(.533,.380,.275)),pivot,True))
    for s in (-1,1):
        tooth=a.piece(pair('Incisor',s),'Body','Head','Head')
        profile=[(-47.44,2.52,1.34),(-47.07,3.05,1.63),(-46.2,3.22,1.84),(-43.18,3.32,2.06),(-38.46,3.13,2.3),(-36.18,2.71,1.82)]
        def edge_of(t,x=1.):return np.sign(x)*abs(x)**.63
        tooth.surface([[[s*(3.46+w*edge_of(t,cos(t))),71.78+d*edge_of(t,sin(t))-.019*(z+42)**2,c+z] for t in cycles(36)]
                       for z,w,d in spline(profile,3)],enamel,cap=True)
    from optics import spectacle_lenses
    spectacle_lenses(a)
    specs=a.piece('Spectacle frame','Accessories','Head','Eyewear')
    horn=paint('Pale horn nose rests',(.482,.296,.149),.366,coat=.1)
    specs.tube([(-12.2,70.57,c+13.2),(-6.5,74.37,c+15.99),(0,75.71,c+17.42),(6.5,74.37,c+15.99),(12.2,70.57,c+13.2)],1.48,gold,n=12,k=5)
    for s in (-1,1):
        sf=np.array([s,1,1])
        eye(a,s,True)
        button.tube([(s*x,y,c+z) for x,y,z in [(9.01,89.55,-9.16),(7.23,90.41,-10.28),(5.67,90.42,-11.12),(3.61,90.51,-12.07),(1.39,89.91,-13.43)]],
                    [.17,.82,.962,.579,.129],shadow,n=7,k=4)
        whiskers=a.piece(pair('Whiskers',s),'Body','Head','Head')
        profiles = [
            [(20.1,82.09,-26.75),(38.38,77.,-15.31),(68.24,50.02,-23.55),(99.13,42.01,-52.48)],
            [(20.1,82.09,-22.72),(38.63,78.,-14.01),(67.5,50.38,-18.),(122.25,34.38,-34.63)],
            [(20.1,82.09,-18.69),(42.26,87.25,-8.12),(78.52,68.,-6.46),(117.,38.25,-9.22)],
        ]
        for row in profiles:
            whiskers.tube([(s*x,y,c+z) for x,y,z in row],
                          [.109,.185,.146,.019],wisp,n=6,k=7)
        from expression import lids
        lids(a,s,ivory,rose,shadow)
        center=a.spec[pair('Eye',s)][1]
        mount=orbital_basis(s)
        for name in ('Eye','Upper eyelid','Lower eyelid'):
            piece=a.parts[pair(name,s)]
            piece.v=(center+(np.asarray(piece.v)-center)@mount.T).tolist()
        for w,m,offset in [(1.51,gold,0),(.298,edge,1.21)]:
            specs.wire([(s*(31.6+19.36*cos(t)),66.71-3.86*cos(t)-3.39*sin(t)+offset,c+13.22+20.47*sin(t)) for t in cycles(72)],w,m,n=11)
        # Paired horn saddles sit on the sloping bridge. The stems and pads
        # belong to the removable frame. Eye and lid controls are independent.
        facing=unit([.92*s,1.,.75])
        tangent=unit(np.cross(facing,[0.,0.,1.]))
        normal=np.cross(tangent,facing)
        centerline=np.array((s*8.4,71.1414,c+13.2))
        specs.ball(centerline,(1.34,.679,2.035),horn,n=18,
                   basis=np.stack((tangent,facing,normal)))
        specs.tube([(9.25*s,72.74,c+14.76),
                    (9.13*s,72.32,c+14.1),
                    (8.85*s,71.68,c+13.68),
                    centerline+facing*.31],[.502,.434,.49,.617],
                    brass,n=10,k=3,axis=(0,0,1))
        arm_start=len(specs.v)
        specs.tube([(s*x,d,c+z) for x,d,z in [(50,63.05,14),(52.4,63.,14),(53.54,54,13.02),(56.12,38,9.16),
                    (60.86,22,4.29),(65.27,8,.35),(67.66,-5,-3.0),(67.68,-14,-5.04),(65.38,-26.,-8.14)]],
                    1.19,gold,n=11,k=4,axis=(0,0,1))
        specs.v[arm_start:]=back_profile(specs.v[arm_start:],.84).tolist()
        specs.ball((s*51,64.54,c+14),(2.62,2.52,2.41),brass,n=16)
        specs.ball((s*51,66.44,c+14),(1.54,1.42,1.5),edge,n=12)
        ear=a.piece(pair('Ear',s),'Body',('pinna',s),'Ears')
        u=p.ear_axis
        sideway=unit([u[2],0,-u[0]])
        toward=unit(np.cross(u,sideway))
        knots=spline([(-10,6,6,.1),(6,13,9.5,3),(29,16.8,12.4,8),(54,25.7,16.2,14.9),
                     (88,31.69,21.73,26.93),(117,27.53,17.92,19.47),(143,15.92,10.36,9.63),(157.6,4.94,3.26,2.05),(164.05,.86,.61,.09)],6)
        # A tapered profile gives both ears the same cross section at
        # corresponding heights. Fur allocation uses the revised widths too.
        def crown_taper(t):
            return smooth((t-107.)/31.)*smooth((165.-t)/9.)
        def side_arc(t):
            return (-5.8*smooth((t-4.)/32.)*smooth((91.-t)/34.)
                    +2.31*smooth((t-47.)/32.)*smooth((119.-t)/27.))
        def back_arc(t):
            return (-6.1*smooth((t-6.)/43.)*smooth((129.-t)/40.)
                    -2.02*smooth((t-18.)/23.)*smooth((93.-t)/35.)
                    +2.24*smooth((t-84.)/39.)*smooth((165.-t)/13.))
        def thin(t,w,d,depth):
            a=np.interp(t,[5,27,54,102,125,144,157,164],[0,.4,.7,1.,1.02,1.08,.67,0.])
            broad=smooth((t-26.)/24.)*smooth((148.-t)/26.)
            span=(1.-.154*a)*(1.-.17*crown_taper(t))
            gauge=(1.-.129*a)*(1.-.12*broad-.21*crown_taper(t))
            # Increase width through the middle and round the end of the
            # cup. The thinner base can still turn at the ear hinge.
            barrel=smooth((t-35.)/34.)*smooth((125.-t)/33.)
            nose=smooth((t-129.)/27.)*smooth((165.-t)/9.)
            span*=1.+.105*barrel+.113*nose
            end=smooth((t-80.)/30.)*smooth((165.-t)/8.)
            gauge*=1.+.069*end+.209*nose
            return (t,w*span,d*gauge,depth*gauge)
        knots=[thin(*row) for row in knots]
        rows=[]
        for t,w,d,depth in knots:
            center=p.ear_base+t*u+[2.19*sin(t*.029),5.8*sin(t*.034),0]
            center=center+sideway*side_arc(t)+toward*back_arc(t)
            row=[]
            for theta in cycles(60):
                b=cos(theta);f=sin(theta)
                v=d*f+max(0,f)*(.38*exp(-((abs(b)-.769)/.23)**2)*d)-depth*max(0,f)**3.65
                row.append((center+sideway*b*w+toward*v)*sf)
            rows.append(row)
        from ear_lining import line
        line(ear,rows,knots)
        pinna=ear.finish()
        fur=coat_fur([pinna],4.02,4.83,direction=sf*u*AXIS,name='Ear fringe '+str(s),width=.113,color=(.895,.659,.489))
        # Rose inner down stays on the concave side of the pinna.
        base=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)[:,0]/U*AXIS*sf
        r=base-p.ear_base
        ts=r@u
        w=np.interp(ts,np.array(knots)[:,0],np.array(knots)[:,1])
        z=r@toward-5.8*np.sin(ts*.034)-back_arc(ts)
        v=np.abs(r@sideway-2.19*np.sin(ts*.029)-side_arc(ts))/np.maximum(.05,w)
        # A soft, broken edge where the long guards turn into pink down.
        fringe=np.random.default_rng(9541).normal(0.,.069,len(ts))
        height=np.interp(ts,np.array(knots)[:,0],np.array(knots)[:,2])
        # Do not let the pink velvet show through the thin back at the tip.
        # The near edge turns up into the cup before reaching the guard hairs.
        lip=.691-.085*smooth((115.-ts)/21.)*smooth((ts-36.)/27.)
        inside=(ts>16+21*fringe)&(ts<142.84+19.2*fringe)&(v<lip+fringe)&(z>-.49*height)
        radius=field(fur.data.attributes['radius'].data,'value',1).reshape(-1,4)
        pts=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)
        tips=np.random.default_rng(1081).uniform(size=len(inside))
        basecoat=~inside
        # The shorter down round the shoulders of the cup is almost white.
        # A darker band runs all around the outer turn of the ear.
        rim=smooth((v-.78)/.19)*smooth((ts-8.)/25.)*smooth((166.-ts)/12.)
        bump=smooth((ts-15.)/28.)*smooth((106.-ts)/41.)*smooth((-z-2.)/7.)
        tips=np.clip(tips+.29*bump-.137*rim,0.,1.)
        # Shorter guard fibres break up the pale silhouette on the outer ear.
        hair=paint('Ear guard hair',(.303,.188,.095),rough=.805,sheen=.137)
        fine=paint('Ear tips',(.994,.897,.773),rough=.686,sheen=.104)
        # A dense velvet lining follows the surface into the ear hollow.
        taper=.51+.409*smooth((v[inside]-.41)/.27)
        pts[inside,1:]=pts[inside,:1]+(pts[inside,1:]-pts[inside,:1])*taper[:,None,None]
        for idx,(mask,mat) in enumerate([(inside&(tips>.29),rose),(inside&(tips<=.29),pink),(basecoat&(tips>=.11)&(tips<.7),fur.data.materials[0]),
                                       (basecoat&(tips<.11),hair),(basecoat&(tips>=.7),fine)]):
            fibres=fibre._fibres('Ear lining '+str(idx),pts[mask],radius[mask],mat)
            if idx<2:
                # The hollow and the back meet at the tapered end. Use
                # local thickness to reserve the rose fibres for the cup.
                depth=height[mask]
                deep=.108+.638*smooth((113.-ts[mask])/39.)
                slot=np.where(z[mask]<=-.50*depth,2,np.where(tips[mask]<=deep,1-idx,idx))
                # Keep the strand order and the portable groom sample stable.
                fibres.data.materials.append(pink if idx==0 else rose)
                fibres.data.materials.append(fur.data.materials[0])
                tone=fibres.data.attributes.new('material_index','INT','CURVE')
                tone.data.foreach_set('value',slot.astype(np.int32))
                dyed_down(ear,fibres)
            else:ear.link(fibres)
        bpy.data.objects.remove(fur,do_unlink=True)
    button.v=nose_fit(button.v).tolist()
    mouth.v=snout(mouth.v).tolist()
    for part in (a.parts['Whiskers.R'],a.parts['Whiskers.L']):
        part.v=cheek_roll(snout(part.v)).tolist()
    tail=a.parts['Cotton tail']
    tail.link(coat_fur(tail.obs,1.03,7,name='Tail fluff',width=.166))
