"""Clothes cut from shared rest profiles. Garment ease is added along body sections."""
from forms import *
from linen import material
from brocade import surface as suiting

def stud(part,p,w,gold,shadow,thread,normal=(0,1,0),depth=1.):
    n=unit(normal)
    axis=unit(np.cross(n,[0,0,1]))
    v=np.cross(axis,n)
    frame=np.array([axis,n,v])
    # A metal shank runs from the back into the reinforced facing.
    part.tube([p-n*.94*w*depth,p-n*.29*w*depth],[w*.18,w*.245],shadow,n=12,axis=(0,0,1))
    part.ball(p,[w,w*.46*depth,w],shadow,n=20,k=9,basis=frame)
    part.ball(p+n*w*.28*depth,[.89*w,.47*w*depth,.89*w],gold,n=22,k=9,basis=frame)
    part.wire([p+n*.49*w*depth+(axis*cos(t)+v*sin(t))*.853*w for t in cycles(26)],.088*w,thread,n=6,axis=n)

def table(seq,n,fn):return [[fn(r,t) for t in cycles(n)] for r in seq]
def trim(part,fn,r,m,count=80):
    part.wire([fn(t) for t in cycles(count)],r,m,n=6,axis=(0,0,1))
def stitches(part,fn,m,count=72,r=.213):
    for i in range(count):
        t=tau*(i+.5)/count;dt=tau*.27/count
        part.tube([fn(t-dt),fn(t+dt)],r,m,n=4,axis=(0,0,1))

def alice(a):
    p=a.pattern
    linen=material('Ivory linen',(.51,.369,.221),.879,weave=(2.63,(.834,.664,.469)),grain=.432)
    cotton=material('Dove cotton',(.692,.506,.312),.837,weave=(2.31,(.918,.763,.576)),grain=.441)
    ecru=material('Ecru embroidery',(.77,.622,.439),.668,grain=.26)
    thread=material('Biscuit thread',(.328,.217,.118),.774)
    piping=material('Milk piping',(.93,.794,.61),.65)
    wool=material('Petrol Donegal tweed',(.0378,.0611,.0672),.916,weave=(4.25,(.138,.163,.141)),grain=.533)
    edge=material('Folded selvedge',(.0219,.0399,.045),.914,weave=(4.25,(.087,.122,.109)),grain=.536)
    for cloth in (wool,edge):
        bs=cloth.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Specular IOR Level'].default_value=.106
        bs.inputs['Sheen Weight'].default_value=.053
    flax=material('Dry flax stitch',(.117,.134,.099),.85)
    gold=material('Warm vermeil',(.529,.26,.061),.318,.858,coat=.118)
    patina=material('Bronze',(.223,.104,.032),.498,.54)
    seam=('spine',0)
    def shirt(name,binding=seam):return a.piece(name,'Blouse',binding,'Shirt')
    bodice=shirt('Shirt')
    def fn(z,t,lift=0):
        k=abs(atan2(sin(t),cos(t)))
        extra=np.interp(z,[527,540,556,597,630,647,654],[.41,.76,3.3,5.21,6.12,3.84,3.45])
        folds=(1.08*cos(t*18+.29*sin(t*3)*cos(z*.057))+.71*cos(t*31)*sin(.074*z))*(.36+.64*min(1,k))
        gather=sum(1.824*exp(-((k-u)/.041)**2) for u in [.222,.35,.517])
        tuck=.23+.77*float(smooth((z-532)/22))
        # Draw the side fullness into the waistband below the last stud.
        dart=smooth((.31-cos(t))/.49)*smooth((576.-z)/12.)*smooth((z-548.)/14.)
        extra-=0.96*dart*smooth((extra+folds-1.42)/2.46)
        # Round the side seam into the sleeve cap. Keep the centre and tucks fixed.
        ease=smooth((z-598)/10)*smooth((648-z)/10)*smooth((.57-abs(cos(t)))/.154)
        extra+=ease*(3.6+3*smooth((z-617)/12)+1.2*smooth((-cos(t)-.04)/.21)*smooth((630-z)/11))
        v=p.trunk_pt(z,t,extra+tuck*(folds+gather+lift))
        # Release the front pleats into a shallow bow above the waist.
        edge=.82+.135*smooth((z-568)/33)
        front=smooth((cos(t)-edge)/(1.-edge))*smooth((z-556)/24)*smooth((631-z)/32)
        v[1]+=9.3*front
        v[2]+=float(smooth((523-z)/15))*(7.3*(1-cos(t)**2)+1.04*cos(12*t))
        return v
    levels=np.linspace(508,653,68)
    bodice.surface(table(levels,156,fn),linen)
    # Placket and pin tucks follow the very same profile as the shirt beneath.
    bodice.surface([[fn(z,t,1.028) for t in np.linspace(-.11,.11,11)] for z in levels],cotton,around=False)
    for s in (-1,1):
        for t,rad,m in [(.109,.615,thread),(.214,.66,ecru),(.366,.71,cotton),(.52,.61,ecru),(.96,.43,thread),(2.34,.59,thread)]:
            bodice.tube([fn(z,t*s,1.18 if t<.16 else .37) for z in levels],rad,m,n=7)
    trim(bodice,lambda t:fn(509,t,1.38),.88,cotton,148)
    stitches(bodice,lambda t:fn(512,t,1.86),ecru,108,.32)
    # Add an underarm panel to the shirt on each side. Its curved base stays
    # inside the bodice and the opposite corner moves with the upper sleeve.
    for s in (-1,1):
        gore=[]
        for g in np.linspace(-130.0*pi/180,130.0*pi/180,29):
            z=611-22*cos(g)
            f=26*sin(g)
            rx,rf,_=p.profile(p.trunk,z)
            x=(rx+3)*sqrt(1-(f/(rf+3))**2)
            gore.append((s*x,f,z))
        corner=(p.shoulder+52*p.down-np.array([0.,3.,0.]))*[s,1,1]
        p.stay(seam,pair('UpperArm',s),corner,1.,1.)
        k=len(gore)
        bodice.add(gore+[corner],[(j,j+1,k) for j in range(k-1)],linen,reverse=s>0)
    collar=shirt('High collar')
    def neck(z,t,h=0):
        # The collar stand follows the same neck as the blouse and head.
        # Dip the top at the throat so the two embroidered edges turn in.
        throat=exp(-((1.-cos(t))/.031)**2)
        edge=smooth((z-655.9)/11.5)
        z=z-edge*(2.89*throat+.31*cos(7*t))
        size=4.26+.603*cos(24*t)+.448*sin(z*.58)*cos(3*t)
        size+=edge*(.86-.48*throat)
        return p.trunk_pt(z,t,size+h)
    collar.surface(table(np.linspace(648,667,14),104,neck),linen)
    # Turned collar with a scalloped border and hand-stitched eyelets.
    def scallop(t,u,h=0):
        k=-cos(t*14)
        return neck(654.3+u*(12.96+2.37*k),t,1.01+u*(1.26+.746*k)+h)
    collar.surface([[scallop(t,u) for t in cycles(168)] for u in np.linspace(0,1,7)],cotton)
    trim(collar,lambda t:scallop(t,.99,.31),.72,ecru,196)
    for a0 in cycles(14):
        t=a0+pi/14.
        arc=[scallop(t+.137*cos(k),.552+.313*sin(k),.43) for k in cycles(28)]
        collar.wire(arc,.463,ecru,n=5)
    for z in (650.7,654.9,665):trim(collar,lambda t:neck(z+.28*sin(24*t),t,.43),.753,ecru,132)
    for k in (-1,1):
        trim(collar,lambda t:neck(667.1+.71*k*cos(14*t),t,.61),.651,cotton,196)
        collar.tube([scallop(k*(.021+.021*v+.013*v*v),v,.39) for v in np.linspace(0,1,16)],.535,ecru,n=6)
    for i,z in enumerate([656,645,618.5,598,578]):
        joint=('Neck','Chest','Chest','Spine','Spine')[i]
        p.stay(seam,joint,neck(z,0,.4) if not i else fn(z,0,1.14),4.4,10.8 if i==3 else 6.42)
        button=a.piece('Shirt stud %02d'%(i+1),'Blouse',joint,'Fasteners')
        if i==0:
            stud(button,neck(z,0,2.13),2.88,ecru,thread,cotton)
        else:
            # The first brass button seats on the lower side of the collar stay.
            if i==1:z-=2.4
            # Square the back of each brass button to its own sewn facing.
            rise=(fn(z-2,0,1.14)[1]-fn(z+2,0,1.14)[1])*.25
            stud(button,fn(z,0,2.34+.63*rise*rise),3.64,gold,patina,thread,normal=(0,1,rise))
    for s in (-1,1):
        bind=('arm',s)
        part=shirt(pair('Gathered sleeve',s),('sleeve',s))
        # Sleeve crown and cuff path use the shoulder-to-wrist axis, then the
        # armature transfers the upper arm, elbow and forearm deformation.
        sleeve=np.asarray(spline([(-20,5.4),(-15,14.43),(-6,21.69),(6,23.41),(32,23.87),
                            (61,24.07),(78,26.61),(91,27.39),(102,24.37),(108,19.34),(112,14.4)],6))
        def puff(t,g,raise_by=0):
            r=np.interp(t,sleeve[:,0],sleeve[:,1])
            v=2.09*cos(11*g+t*.032+.56*sin(t*.083+g))+.89*sin(16*g-t*.048)+1.42*cos(7*g+.91*sin(t*.092+2*g))
            pinch=.612+.947*exp(-((t-7)/17)**2)+.456*exp(-((t-101)/15)**2)
            v=v*pinch+1.26*sin(.34*t+2*g)*exp(-((t-93)/23)**2)+.995*sin(.26*t+3*g)*exp(-((t-31)/19)**2)
            # Neck the gathers between the sleeve head and the elbow puff.
            v+=.83*exp(-((t+8.)/13.)**2)-1.21*exp(-((t-41)/19)**2)
            v+=1.46*cos(9*g-.32*sin(g+t*.068))*exp(-((t-18)/20.)**2)
            # Gather short folds into the cuff without changing the elbow.
            pleat=g*15+t*.037+.44*sin(3*g+.118*t)
            crush=exp(-((t-98)/18.)**2)
            v+=crush*(1.54*cos(pleat)-.718*cos(2*pleat)+.97*sin(.44*t+2*g))
            z=t+1.15*crush*cos(pleat-.3)-1.97*smooth((t-94.)/16.)*smooth((116.-t)/6.)
            # Shift volume from the back elbow to the outer shoulder.
            # Apply this in the sleeve's local section, including the trim.
            u=smooth((.27-sin(g))/.6)
            puff_back=7*u*exp(-((z-17)/30)**2)+6*(1-u)*exp(-((z-54)/34)**2)
            taper=2.5*u*exp(-((z-94)/17)**2)*smooth((r+v+raise_by-17.8)/4)
            v+=smooth((-cos(g)-.18)/.5)*smooth((z+18)/11)*smooth((111-z)/11)*(puff_back*smooth((93-z)/19)-taper)
            # Ease the crown down over the shoulder and carry the fold into the upper arm.
            z+=2.68*exp(-((t+18.)/12.)**2)
            rear=smooth((-cos(g)-.28)/.48)
            neck=4.64*exp(-((t-35)/19.)**2)-2.68*exp(-((t+1)/14.)**2)
            neck+=1.66*u*exp(-((t-60)/12.)**2)
            outer=1.-u
            lift=4.15*outer*exp(-((z-87)/17.)**2)-3.26*u*exp(-((z-101)/13.)**2)
            v+=rear*(neck*smooth((t+20)/9)+lift*smooth((111-t)/9))*smooth((r+v-18.)/5)
            return p.arm_pt(s,z,g,r-p.profile(p.arm,z)[0]+v+raise_by)
        part.surface(table(sleeve[:,0],124,puff),linen,cap=True)
        for t in (107,):trim(part,lambda g:puff(t,g),.57,ecru,112)
        for g in [-1.4,-1.27,.547,1.33]:
            part.tube([puff(t,g,.41) for t in np.linspace(-2,107,42)],.55,ecru,n=5)
        # A double row of couching traverses the sleeve, following
        # its rest surface and the same weights as the gathered cloth.
        for phase in (-1,1):
            t=np.linspace(7.5,93.25,71)
            rows=[puff(v,.52+phase*(.033+.038*sin(.42*v)),.68) for v in t]
            part.tube(rows,.418,piping,n=6)
        for t in (12.,17.4):
            part.tube([puff(t+1.76*cos(g*8),g,.42) for g in np.linspace(-1.3,1.31,59)],.568,ecru,n=5)
        under=shirt(pair('Undersleeve',s),bind)
        def under_pt(t,g,off=0):
            return p.arm_pt(s,t,g,2.31+.51*cos(21*g)+.61*cos(t*.27+3*g)+off)
        under.surface(table(np.linspace(85,217,40),60,under_pt),cotton)
        for t in [209,216]:
            trim(under,lambda g:under_pt(t,g,.66),.59,thread)
        cuff=shirt(pair('Cuff',s),bind)
        def band(t,g,h=0):
            ease=5.51+.65*cos((t-118)*.22)+.41*sin(5*g+.3*t)+h+.59*smooth((123.-t)/10)
            # Ease the turned edge over the forearm, leaving the two shanks stationary.
            side=smooth((-cos(g)-.14)/.58)
            ease+=side*(2.7*smooth((sin(g)+.05)/.45)-1.25*smooth((.05-sin(g))/.46))
            t+=1.55*side*smooth((t-122.)/7.)
            return p.arm_pt(s,t,g,ease)
        cuff.surface(table(np.linspace(105,128,18),60,band),linen)
        for t in [106,124,128]:
            trim(cuff,lambda g:band(t,g,.33),.62,ecru)
        trim(cuff,lambda g:band(129+1.5*cos(16*g),g,.36),.41,piping,144)
        cuff.tube([band(t,.63,.4) for t in range(106,128)],.55,thread)
        for i,t in enumerate((112,122)):
            joint=pair('Forearm',s)
            # Keep both the stay and its stud normal clear of the inner elbow.
            g=1.55
            pt=band(t,g)
            p.stay(bind,joint,pt,3.85,3.95)
            stud_piece=a.piece(pair('Cufflink %02d'%(i+1),s),'Blouse',joint,'Fasteners')
            n=(p.out*sin(g)+np.array([0,cos(g),0]))*[s,1,1]
            stud(stud_piece,pt+n*1.25,2.52,gold,patina,piping,n)
    belt=a.piece('Waistband','Skirt',seam,'Skirt')
    def belt_pt(z,t,h=0):
        offset=5.36+.42*cos(t*4)*cos(.77*z)+.36*sin(z*.69+1.3*cos(2*t))
        # Draw the sides in over the shirt darts. Preserve the lower
        # seam and open the upper edge to clear the blouse folds.
        side=smooth((.97-abs(cos(t)))/.65)*smooth((z-531.)/8.)
        offset-=side*(2.5-1.08*smooth((z-547.)/8.))
        return p.trunk_pt(z,t,offset+h+2.35)
    sash=material('Pressed tweed',(.0305,.049,.0542),.899,weave=(4.21,(.117,.138,.119)),grain=.587)
    sash.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.11
    belt.surface(table(np.linspace(526,555,23),104,belt_pt),sash)
    for z in (526,555):
        trim(belt,lambda t:belt_pt(z,t,.29),1.16,edge,112)
        stitches(belt,lambda t:belt_pt(z+(2 if z<530 else -2),t,.58),flax,94,.283)
    belt.tube([belt_pt(z,0,.157) for z in range(526,556)],.314,wool,n=7)
    skirt(a,wool,edge,flax,ecru,cotton)
    boots(a,thread,gold)

def skirt(a,wool,edge,flax,ecru,cotton):
    p=a.pattern
    linen=material('Petticoat linen',(.272,.178,.105),.895,weave=(1.74,(.47,.365,.255)))
    knit=material('Unbleached stockings',(.295,.234,.175),.945,weave=(2.27,(.492,.384,.26)),grain=.261)
    def panel(name):return a.piece(name,'Skirt',('skirt',0),'Skirt')
    shell=panel('Skirt')
    skirt=spline([(531,36.4,29.3,1.8),(523,43.7,36,3.8),(512,57,51,6.6),
        (495,72.3,65,8.91),(469,90,81,10.38),(427,111,98,13.2),
        (379,131,116,16.3),(324,150,132,19.5),
        (269,169,150,27.28),(231.1,181.6,163.8,29.12),(207.5,189.4,172,31.0),(181.9,194.65,176.8,32.88)],3)
    def bell(r,t,lift=0,hem=0,gather=False):
        z,w,d,amp=r
        h=max(0,(531-z)/354)
        # Maintain the boot clearance around the side seam in a high
        # step. Put the extra cloth into the folds and over the hips.
        hip=smooth((h-.03)/.08)*(1-smooth((h-.14)/.16))
        side=smooth((abs(cos(t))-.19)/.23)
        deep=side*smooth((h-.385)/.275)
        flare=side*smooth((h-.595)/.195)*(1-smooth((h-.83)/.15))
        ph=t+.007*sin(3*t)-.007*sin(5*t)-.005*sin(8*t)+.024*(1-h)*sin(4*t)*cos(3*h)
        ph+=deep*(.03*sin(4*t)-.014*sin(2*t))
        # Ease the long pleats towards the front without shifting the back seam.
        front=cos(t)
        sweep=smooth((h-.42)/.26)
        ph+=.036*sweep*smooth((front-.43)/.23)*sin(2*t)
        q=13*ph+.214*sin(6*t)*sin(h*5.2)+.174*sin(2*t)*sin(h*7.7)
        pin=(1.-sqrt(.0067+.9933*sin(q*.5)**2))**1.096
        pleat=-pin*(1.+.135*cos(3*t)*cos(5*h))+.026*cos(q)+.025*cos(2*q)+.021*cos(3*q)
        g=amp*pleat*(1.+.37*h+.208*(1.-h)**1.17)+1.14*cos(t*8)*cos(h)+.54*cos(31*t)*sin(6*h)+1.04*max(0,1-h*5)*cos(32*t)
        g+=hip*(9.6*cos(t)-1.05)+flare*(3.2*cos(3*t)+.9)-.27*amp*deep*pin**2
        if gather and .023<h<.263:
            # A narrow return between each pair of long pleats.
            # Keep the first four rings, side seams and lining unchanged.
            tuck=smooth((h-.023)/.015)*(1-smooth((h-.135)/.128))
            tuck*=smooth((abs(cos(t))-.58)/.23)
            ripple=.54*cos(31*t)*sin(6*h)+1.04*max(0,1-h*5)*cos(32*t)
            main=((1+cos(q))*.5)**3.5
            small=((1-cos(q+.17*sin(6*t)))*.5)**3.5
            g+=tuck*(1.-main-5.25*small-.72*ripple)
        # Round the front rolls into narrow valleys. The short tucks
        # under the waistband open out before the knees. Both fabrics
        # follow the same fold and return to the original hem.
        roll=smooth((cos(t)-.354)/.34)*smooth((h-.046)/.124)*(1-smooth((h-.664)/.218))
        if roll:
            u=.5-.5*cos(q)
            crest=.232*sqrt(.014+.986*u)+.165-.261*exp(-u/.112)
            tuck=(1-smooth((h-.292)/.16))*(.5-.5*cos(q+.17*sin(6*t)))**4
            g+=roll*(amp*crest-5.46*tuck)
        fall=16.07*h**1.84*cos(t)+1.95*h**2.12*cos(3*t)+h*(1.43*cos(5*t)+1.31*cos(10*t))
        fall-=h*h*(1.05*cos(2*t)+3.9*cos(4*t))
        fall+=deep*h*h*(-1.5+h*(cos(t)+7.*pin))
        # Draw in the two low front crests before lifting the adjoining folds.
        # Keep the seam and the back of the lining clear of the raised boot.
        if h>.42:
            c=cos(t)
            turn_in=smooth((h-.42)/.26)*smooth((c-.11)/.16)
            g-=turn_in*h**3*(23.6*exp(-((c-.762)/.158)**4)+1.5*exp(-((c-.36)/.145)**2))
            fall-=turn_in*h**2.5*(7*exp(-((c-.41)/.13)**2)+3.5*exp(-((c-.779)/.09)**2))
        # Draw the hips in below the waistband. Keep the short return
        # between the long folds open a little farther down both layers.
        c=cos(t)
        w-=3.55*smooth((h-.06)/.05)*(1-smooth((h-.174)/.08))
        short=(.5-.5*cos(q+.17*sin(6*t)))**4
        taper=smooth((c-.38)/.32)*smooth((h-.062)/.09)*(1-smooth((h-.296)/.118))
        g+=taper*(4.*(1.-short)-1.72*short)
        # Raise the front hem and round the corners. Fade out before
        # reaching the back seam where the raised toe passes the lace.
        lower=smooth((h-.642)/.342)
        corner=smooth((c+.165)/.24)*(1-smooth((c-.31)/.22))
        w-=1.65*lower*corner
        fall-=lower*(3.05*smooth((c-.836)/.13)+4.6*exp(-((c-.39)/.127)**2)*smooth((c-.12)/.12)
                    +3.05*smooth((c+.165)/.165)*(1-smooth((c-.05)/.17)))
        # Let both layers open below the hip. The back seam retains its
        # allowance for the shoe and the folded return in a raised step.
        crown=smooth((h-.212)/.091)*(1-smooth((h-.406)/.1))
        g+=4.*crown*smooth((c-.4)/.27)*(1-smooth((c-.76)/.125))
        flank=smooth((-c-.076)/.115)*(1-smooth((-c-.54)/.16))
        g-=2.5*flank*smooth((h-.085)/.09)*(1-smooth((h-.63)/.14))
        corner=smooth((c+.08)/.19)*(1-smooth((c-.39)/.18))
        g-=3.15*sweep*corner*(1-.27*smooth((h-.874)/.116))
        g+=.52*amp*sweep*smooth((c-.93)/.057)*pin
        lip=2.55*smooth((c-.3)/.38)+1.65*exp(-((c-.915)/.116)**2)
        lip-=.65*smooth((c-.13)/.11)*(1-smooth((c-.358)/.174))
        fall+=smooth((h-.646)/.302)*lip
        return [(w+g+lift)*sin(t),(d+g+lift)*cos(t),z-fall-hem]
    shell.surface(table(skirt,324,lambda r,t:bell(r,t,gather=True)),wool)
    # Vary the wool's nap across one pleat pitch. The finer yarn on
    # exposed ridges catches more light than the sheltered cloth.
    xyz=np.asarray(shell.v).reshape(len(skirt),324,3)
    rho=np.hypot(xyz[:,:,0],xyz[:,:,1])
    h=np.clip((531.-xyz[:,:,2])/354.,0.,1.)
    mean=sum(np.roll(rho,i,axis=1) for i in range(-12,13))/25
    high=np.tanh((rho-mean)/(1.31+8.9*h))
    top=1.-smooth((h-.245)/.16)
    fade=smooth((h-.023)/.067)*(1.-smooth((h-.741)/.205))
    dye=(.008+.256*top)*np.maximum(0.,high)-(.125+.194*top)*np.maximum(0.,-high)
    nap=fade*(dye-.084*smooth((h-.49)/.20))
    shell.point_values={'Wool nap':nap.ravel()}
    # A missing scalar on the shared waistband thread gives neutral gain.
    nt=wool.node_tree
    bs=nt.nodes.get('Principled BSDF')
    base=bs.inputs['Base Color']
    weave=base.links[0].from_socket
    field=nt.nodes.new('ShaderNodeAttribute')
    field.attribute_name='Wool nap';field.location=(-682,856)
    gain=nt.nodes.new('ShaderNodeMath')
    gain.operation='ADD';gain.inputs[1].default_value=1.;gain.location=(-406,844)
    shade=nt.nodes.new('ShaderNodeVectorMath')
    shade.operation='SCALE';shade.location=(0,602)
    nt.links.new(field.outputs['Fac'],gain.inputs[0])
    nt.links.new(weave,shade.inputs[0])
    nt.links.new(gain.outputs[0],shade.inputs['Scale'])
    nt.links.new(shade.outputs[0],base)
    turn=panel('Skirt hem')
    top=tuple(a+.24*(b-a) for a,b in zip(skirt[-4],skirt[-3]))
    turn.surface(table([top,*skirt[-3:]],324,lambda r,t:bell(r,t,1.37)),edge)
    turn.surface(table([1.37,0,-1.37,-2.61],280,lambda d,t:bell(skirt[-1],t,d,-.51*(d-1)**2)),edge)
    for r,width in [(skirt[-1],1.27),(top,1.55)]:
        trim(turn,lambda t:bell(r,t,1.39),width,edge,364)
    for r,h in [(top,2.42),(skirt[-1],-2.08)]:
        stitches(turn,lambda t:bell(r,t,1.91,h),flax,210,.336)
    lining=panel('Petticoat')
    def beneath(r,t,d=0,h=0):
        k=max(0,(531-r[0])/354)
        h+=1.85*smooth((k-.642)/.342)*smooth((cos(t)-.162)/.18)
        return bell(r,t,-5.7-6*k+k*(1.8*cos(22*t)+1.2*cos(52*t)+1.62*cos(78*t))+d,
                    12.66*k+k*(1.18*cos(16*t)+1.37*cos(28*t)+1.06*cos(44*t))+h)
    lining.surface(table(skirt,280,beneath),linen)
    lace=panel('Lace edging')
    ecru=material('Ecru edging',(.318,.291,.241),.857,grain=.423)
    cotton=material('Cotton hem braid',(.321,.276,.214),.849,weave=(1.87,(.558,.476,.352)),grain=.536)
    for k in (-1,1):
        trim(lace,lambda t:beneath(skirt[-1],t,.28,2.1+2.25*k*cos(110*t)),.637,ecru,550)
    trim(lace,lambda t:beneath(skirt[-1],t,.18,4.52+1.49*cos(55*t)),.741,cotton,495)
    stitches(lace,lambda t:beneath(skirt[-1],t,.25,4.51+1.3*cos(t*110)),ecru,220,.546)
    for t in cycles(132):
        lace.wire([beneath(skirt[-1],t+.023*cos(v),.51+.7*cos(v),1.01+5.25*sin(v)) for v in cycles(14)],.701,ecru,n=5)
        lace.wire([beneath(skirt[-1],t+.018*sin(2*v),1.24+.56*cos(v),1.6+4.8*sin(v)) for v in cycles(14)],.635,cotton,n=5)
    for s in (-1,1):
        zone=('leg',s)
        bloom=a.piece(pair('Bloomers',s),'Foundations',zone,'Pantalettes')
        def pt(z,t):
            k=np.interp(z,[288,302,325,383,451,479],[3.3,9.12,12.3,8.1,4.2,3.67])
            return p.leg_pt(s,z,t,k+1.46*cos(16*t)*exp(-((z-307)/22)**2))
        bloom.surface(table(np.linspace(288,478,30),48,pt),linen)
        trim(bloom,lambda t:pt(290+1.03*cos(22*t),t),1.16,cotton,84)
        sock=a.piece(pair('Stocking',s),'Foundations',zone,'Stockings')
        def rib(z,t):
            calf=smooth((z-87)/27)*(1-smooth((z-145)/58))
            fine=.46*cos(32*t)
            return p.leg_pt(s,z,t,2.1+fine+calf*(1.34+.56*cos(18*t)-fine))
        sock.surface(table(np.linspace(50,331,33),72,rib),knit)
        trim(sock,lambda t:p.leg_pt(s,323,t,2.48),1.4,cotton)

def lacing_weights(pattern,part,q):
    # Both sides use the same facing, measured in the material's rest frame.
    zone=part.binding
    seats=part.eyelet_seats
    if part.name.startswith('Boot eyelets.'):
        # Each rim and its inset share one blend, even when spread across slots.
        nearest=np.argmin(((q[:,None]-seats)**2).sum(axis=2),axis=1)
        return pattern.weights(seats[nearest],zone)
    weights=pattern.weights(q,zone)
    # Ten crosses, each a 3-point tube sampled four times per segment.
    # Measure distance around the arch rather than in a straight line.
    end=10*9*6
    centres=q[:end].reshape(10,9,6,3).mean(axis=2)
    pairs=np.arange(10)[:,None]+np.array([[0,3],[0,1]]*5)
    anchors=seats[pairs]
    assert np.allclose(centres[:,[0,-1]],anchors+[0.,.26,0.],atol=.001)
    d=np.linalg.norm(np.diff(centres,axis=1),axis=2).cumsum(axis=1)
    t=np.column_stack((np.zeros(10),d/d[:,-1:]))
    arch=4.*t*(1.-t)
    table=pattern.weights(anchors.reshape(-1,3),zone)
    natural=pattern.weights(centres[4],zone)
    spans={}
    for joint,ends in table.items():
        a,b=ends.reshape(10,2).T
        w=(1.-t)*a[:,None]+t*b[:,None]
        # The third underpass follows the leather around the ankle bend.
        w[4]+=.2*arch[4]*(natural.get(joint,0.)-w[4])
        spans[joint]=w
    # Carry looser overpasses at the instep on the foot. A narrow taper
    # keeps the final two crosses separated through the full toe turn.
    ball=pair('Toes',zone[1])
    ease=np.array([0.,0.,0.,0.,0.,.72,0.,.05,0.,.05])
    transfer=spans[ball]*arch*ease[:,None]
    spans[ball]-=transfer
    spans[pair('Foot',zone[1])]+=transfer
    for joint,w in spans.items():
        weights[joint][:end]=np.repeat(w.ravel(),6)
    return weights

def boots(a,thread,gold):
    p=a.pattern
    hide=material('Waxed umber leather',(.081,.068,.058),.712,grain=.907,coat=.061)
    counter=material('Cordovan quarter',(.068,.052,.044),.699,grain=.771,coat=.028)
    welt=material('Sole leather',(.029,.019,.012),.704,grain=.61)
    lace=material('Waxed cord',(.077,.054,.0345),.716,grain=.827)
    dark=material('Eyelet core',(.013,.006,.003),.64)
    polish=material('Buffed toe',(.0558,.0464,.0372),.517,grain=.888,coat=.113)
    tongue=material('Inset tongue',(.068,.052,.045),.822,grain=.946)
    thread=material('Leather stitch',(.168,.103,.057),.828,grain=.566)
    for leather in (hide,counter,welt,tongue,polish):
        leather.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.21
    # Let the toe catch a small window reflection across the curved last.
    polish.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.174
    def power(x,n):return (1 if x>=0 else -1)*abs(x)**n
    for s in (-1,1):
        def boot(name):return a.piece(pair(name,s),'Boots',('boot',s),'Boots')
        def pt(x,d,z):return np.array([s*(p.ankle[0]+x),d,z])
        def last(r,t,h=0):
            z,w,heel,tip,e=r
            height=z
            q=power(cos(t),e)
            l=(tip+heel)*.5+q*((tip-heel)*.5+h)
            # Carry the tongue over a fuller instep and round the end of the toe.
            l+=smooth((z-12)/9)*max(0.,q)**3*(10.5*exp(-((z-39)/17)**2)-5*exp(-((z-21)/5)**2))
            fold=1.16*exp(-((z-61)/18)**2)*sin(.49*(85-z)+4*t)+.64*exp(-((z-46)/17)**2)*sin(.89*(88-z)+6*t)
            fade=exp(-((z-88)/6)**2)
            w+=fold+.67*cos(4*t)*fade
            l+=.83*fade*q-1.1*max(0.,q)**3*exp(-((height-19.)/5.5)**2)
            l+=fold*.69*cos(t)
            z+=fade*(1.34*cos(3*t+.51)+.55*sin(6*t))
            u=max(0,min(1,(40-z)/26))
            z+=u*(7.35*exp(-((l-16)/18)**2)+1.48*exp(-((l-80)/13)**2)+2.65*float(smooth((9.-l)/27.)))
            w*=1+u*(.081*q-.076*exp(-((l-13)/14)**2))
            # Keep the welt, heel and planting surfaces on the original last.
            front=max(0.,q)
            l+=8.1*front**1.19*exp(-((height-50)/13)**2)*smooth((height-18)/13)*smooth((76-height)/12)
            l+=5.5*front**1.23*exp(-((height-19)/5)**2)*smooth((height-10)/6)
            z-=3.58*smooth((height-75)/11)
            return pt(power(sin(t),e)*(w+h),l,z)
        shaft=spline([(88.3,20.44,-18.48,18.19,.95),(86.75,21.32,-20,20,.96),(75,18.3,-17,17,.94),
            (60,17.25,-16.5,16.9,.96),(48,19.5,-19,20,.95),(41,20,-21,25,.89),
            (31,21.5,-23,41,.85),(25,22.2,-23.8,65,.83),(21,23.53,-23,76,.81),
            (12,23.81,-22.3,83,.78),(7,23.41,-22,83.5,.76),(4,23.84,-22,83.6,.76)],3)
        upper=boot('Boot')
        upper.surface(table(shaft,60,last),hide)
        for r,lift,w,m in [(shaft[0],.25,1.34,counter),(shaft[3],.1,.61,counter),(shaft[0],-.654,1.038,welt)]:
            trim(upper,lambda t:last(r,t,lift),w,m)
        sole=boot('Sole')
        base=spline([(5.6,24.33,-22,84,.76),(4.8,25,-22.8,85,.76),(1.8,25,-22.8,85,.76),(.05,24.3,-22,84,.76)],3)
        # Span the sole in cross sections so the arch and turned toe are
        # preserved on the underside as well as on both stitched edges.
        n=76
        deck=table(base,n,last)
        faces=grid((len(base),n))
        for ring in [0,len(base)-1]:
            for j in range(n//2):
                rim=(j,j+1,-1-j,-j)
                faces.append(list(dict.fromkeys(ring*n+k%n for k in rim)))
        sole.add(deck,faces,welt)
        trim(sole,lambda t:last(base[1],t,.22),.9,lace,90)
        stitches(sole,lambda t:last(base[2],t,.91),thread,68,.29)
        heel=spline([(9.79,18.64,-22,8,.53),(5,18.25,-21.5,7,.54),(.02,17.36,-21,6,.56)],3)
        sole.surface(table(heel,44,lambda r,t:pt(power(sin(t),r[4])*r[1],(r[2]+r[3])/2+(r[3]-r[2])*.5*power(cos(t),r[4]),r[0])),welt,cap=True)
        quarters=boot('Leather panels')
        def row_angle(i):return .28*smooth((i-3)/5)*(1-smooth((i-11)/8))
        for side in (-1,1):
            for d,m,w in [(1.98,counter,.55),(1.91,thread,.193),(2.86,counter,.56),(2.91,thread,.21)]:
                quarters.tube([last(r,side*d,.43) for r in shaft],w,m,n=6,axis=(1,0,0))
            quarters.surface([[last(r,side*t+row_angle(i),.86) for t in (.19,.24,.31,.38,.45,.51)] for i,r in enumerate(shaft[:19])],counter,around=False)
        # A continuous seam around the toe cap. The fractional station
        # keeps the curve smooth where the welt meets the rounded upper.
        def toe(t,h=0,k=0):
            j=20.58+10.*t*t+k
            i=int(j);d=j-i
            return last(np.asarray(shaft[i])*(1-d)+np.asarray(shaft[i+1])*d,t,h)
        # The toe guard follows the last, including the raised welt. Taper
        # the polish into the seam at the two ends of the arc.
        def guard(v,t):
            station=20.58+10.*t*t
            k=v*(32.72-station)
            pad=.49+.238*sin(v*pi)*cos(1.47*t)**2
            return toe(t,pad,k)
        quarters.surface([[guard(v,t) for t in np.linspace(-1,1,69)] for v in np.linspace(0,1,15)],polish,around=False)
        # Insert a tongue below the laces. Roll the two quarters over it and
        # let the flaps open a little at the ankle.
        def flap(i,sn,t,h):
            spread=1.+.42*exp(-((i-3)/3.7)**2)
            return last(shaft[i],sn*t*spread+row_angle(i),h)
        quarters.surface([[last(shaft[i],t+row_angle(i),.51) for t in np.linspace(-.297,.297,15)]
                           for i in range(1,21)],tongue,around=False)
        for side in (-1,1):
            quarters.tube([flap(i,side,.193,1.14) for i in range(1,19)],.86,counter,n=8)
            quarters.tube([flap(i,side,.207,1.52) for i in range(1,19)],.184,thread,n=5)
        for k,r,mat in [(0,.72,counter),(.67,.317,counter),(-.49,.309,counter)]:
            quarters.tube([toe(t,.39,k) for t in np.linspace(-1.,1.,62)],r,mat,n=6)
        for t in np.linspace(-.958,.958,32):
            quarters.tube([toe(t+q,.72,.69) for q in (-.016,.016)],.228,thread,n=4)
        for sgn in (-1,1):
            for i in range(1,17):
                quarters.tube([last(shaft[i],sgn*d+row_angle(i),1.16) for d in (.386,.454)],.17,thread,n=5)
        eye=boot('Boot eyelets')
        holes=[]
        for i in [5,8,11,14,16,18]:
            pair_pts=[]
            for q in (-1,1):
                center=flap(i,q,.313,1.63)
                if i==8 and q<0:center[1]-=.14
                eye.wire(circle(center,1.53,1.45,14),.45,gold,n=6)
                eye.ball(center,(.93,.84,.92),dark,n=8)
                pair_pts.append(center+[0.,0.26,0.])
            holes.append(pair_pts)
        laces=boot('Bootlaces')
        eye.eyelet_seats=laces.eyelet_seats=np.asarray(holes).reshape(-1,3)-[0.,.26,0.]
        for i in range(len(holes)-1):
            for j in (0,1):
                f,b=holes[i][j],holes[i+1][1-j]
                across=holes[i][1]-holes[i][0]
                along=sum(holes[i+1])-sum(holes[i])
                away=s*unit(np.cross(across,along))
                stand=(3.1, 4.29, 4.29, 4.29, 3.66)[i]+(2.45, 2.47, 3.5, 5.44, 3.85)[i]*j
                laces.tube([f,(f+b)/2+stand*away,b],1.145,lace,n=6,k=4)
        knot=pt(6.6,26.8,83.62)
        laces.ball(knot,(3.12,2.2,2.7),lace,n=12)
        for k in (-1,1):
            def loop(x,y,z):
                # Follow the tongue with the free ends of the bow.
                lift=8.1*exp(-((33.62+z)/13)**2)
                return knot+[s*k*x*0.936,y+.144*x*(k<0)+lift,z*0.97-1.88*x/18.]
            laces.tube([loop(x,y,z) for x,y,z in [(0,0,0),(8,2,5.53),(14.6,2,4.1),(18.18,3,-5.43),(14.63,3,-5.62),(6,2,-1.23),(0,0,0)]],
                       1.168,lace,k=4)
            laces.tube([loop(x,y,z) for x,y,z in [(0,1.8,0),(4,2,-3),(7,2,-11),(6.8,3,-15),(6.1,4,k*2.35-21.5)]],.94,lace,k=4)
            inset=np.array([0.,.31 if k>0 else 0.,0.])
            laces.tube([knot-inset,holes[0][int(k>0)]-inset],1.24,lace)

def build(a):
    if a.rabbit:
        import suit
        suit.build(a)
        import timepiece
        timepiece.build(a)
    else:alice(a)
