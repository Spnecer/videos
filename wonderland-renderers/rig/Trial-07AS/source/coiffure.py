"""A mirrorable coiffure with loose curls, a separate barrette and a native strand groom."""
from forms import *
from fibre import _paint as paint,_fibres
from math import acos

def build(a):
    from locks import rig
    rig(a)
    locks=a.piece('Hair','Hair',('locks',0),'Hairstyle')
    core=[paint('Coffee undercoat',(.071,.024,.011),.73,sheen=.123,texture=.51),
          paint('Auburn curls',(.126,.049,.021),.759,sheen=.113,texture=.563),
          paint('Walnut curl',(.147,.058,.024),.745,sheen=.104,texture=.53)]
    colors=[(.078,.026,.014),(.137,.051,.023),(.176,.071,.031),(.242,.102,.045),
            (.352,.153,.064),(.466,.219,.091),(.59,.287,.126)]
    colors=[(r*.817,g*.843,b*.892) for r,g,b in colors]
    hues=[paint('Copper filament '+str(j),c,.652,sheen=.083) for j,c in enumerate(colors)]
    # Colour is attached along each fibre. The roots stay dark when the
    # head turns and the weathered tips travel with the curl controls.
    for index,m in enumerate(core+hues):
        nt=m.node_tree
        bs=nt.nodes['Principled BSDF']
        bs.inputs['Specular IOR Level'].default_value=.204 if index<3 else .166
        bs.inputs['Sheen Tint'].default_value=(.603,.379,.261,1.)
        if index<3:continue
        info=nt.nodes.new('ShaderNodeHairInfo')
        info.location=(-814,355)
        dye=nt.nodes.new('ShaderNodeValToRGB')
        dye.location=(-525,351)
        ramp=dye.color_ramp
        ramp.interpolation='EASE'
        pigment=colors[index-3]
        for j,(t,gain) in enumerate([(0.,(.637,.634,.619)),(1.,(1.316,1.515,2.053)),
                                     (.28,(.838,.836,.897)),(.672,(1.065,1.152,1.395)),
                                     (.485,(.965,1.009,1.153))]):
            # Soften single bright hairs through the middle of the wave.
            if j==4:gain=tuple(f*(1.+.054*(6-index)) for f in gain)
            pt=ramp.elements[j] if j<2 else ramp.elements.new(t)
            pt.color=(*[x*f for x,f in zip(pigment,gain)],1)
        nt.links.new(info.outputs['Intercept'],dye.inputs['Fac'])
        # Keep each ribbon of colour on its own fibres throughout the pose.
        tint=nt.nodes.new('ShaderNodeAttribute')
        tint.attribute_name='Lock tint'
        tint.location=(-814,65)
        gain=nt.nodes.new('ShaderNodeMath')
        gain.operation='ADD'
        gain.inputs[1].default_value=1.
        gain.location=(-510,43)
        tone=nt.nodes.new('ShaderNodeVectorMath')
        tone.operation='SCALE'
        tone.location=(-197,334)
        nt.links.new(tint.outputs['Fac'],gain.inputs[0])
        nt.links.new(gain.outputs[0],tone.inputs['Scale'])
        nt.links.new(dye.outputs['Color'],tone.inputs[0])
        nt.links.new(tone.outputs[0],bs.inputs['Base Color'])
    rng=np.random.default_rng(81425)
    buckets={}
    def dress_back(points,turn):
        # Comb the lower locks behind the gathered sleeves. The taper starts
        # at the shoulders so the hairline, clip and upper curls stay seated.
        points[...,1]-=4.32*np.logaddexp(0.,(points[...,1]+100.)/6.)*smooth((676.-points[...,2])/61.)
        # Only the innermost hooks can reach the returning undersleeve.
        points[...,1]-=11.*smooth((578.-points[...,2])/36.)*smooth((82.-np.abs(points[...,0]))/22.)
        # Sweep the wide wave back in at the shoulder and turn the ends
        # under. The same change is applied to the solids and native curves.
        x,f,z=points[...,0].copy(),points[...,1],points[...,2]
        rear=smooth((np.abs(x)-47.)/69.)*smooth((-f-39.)/38.)*smooth((692.-z)/37.)
        tip=smooth((572.-z)/41.)
        bend=-11.63*np.exp(-((z-632.)/24.2)**2)+6.65*np.exp(-((z-590.)/14.9)**2)-19.72*tip
        points[...,0]+=np.sign(x)*rear*bend
        points[...,1]-=rear*2.52*smooth((660.-z)/59.)
        points[...,2]+=rear*9.56*tip
        # Round the loose waves behind the shoulders. Keep the hairline,
        # clip and inner locks clear of the curl ends.
        u=np.abs(points[...,0])
        z=points[...,2].copy()
        free=smooth((u-58.)/30.)*smooth((-points[...,1]-38.)/36.)
        free*=smooth((701.-z)/28.)
        points[...,1]-=free*11.25*np.exp(-((z-672.)/29.)**2)
        wave=4.36*np.exp(-((z-603.)/16.)**2)-8.05*np.exp(-((z-632.)/19.)**2)
        wave+=8.73*np.exp(-((z-673.)/22.)**2)
        low=smooth((577.-z)/21.)
        # Carry the broad hooks outward. Leave the finer ends hanging
        # lower and curling inwards at the sides.
        loose=9.3*smooth((u-78.)/23.) if turn else 4.6-10.*smooth((u-99.)/23.)
        points[...,0]+=np.sign(points[...,0])*free*(wave+low*loose)
        points[...,2]-=free*low*(4.01 if turn else 15.1*smooth((u-76.)/33.))
    def brow_sweep(points):
        # Round the inside turn of each lock at the temple. Apply the same
        # sweep to shell, bright filaments and loose strands in bind space.
        x=np.abs(points[...,0]);f=points[...,1];z=points[...,2]
        mask=smooth((f-29.)/13.)*smooth((x-9.)/14.)*smooth((56.-x)/10.)
        mask*=smooth((z-747.)/15.)*smooth((807.-z)/10.)
        inner=38.74-.697*(z-777.)-.0083*(z-777.)**2
        dx=.801*mask*np.logaddexp(0.,(inner-x)/1.53)*1.53
        dx+=mask*(.57*np.exp(-((z-777.)/14.)**2)-2.36*np.exp(-((z-788.)/7.9)**2))
        lift=1.75*mask*np.exp(-((z-784.)/10.3)**2)
        points[...,0]+=np.sign(points[...,0])*dx
        points[...,1]+=lift-.36*dx
        points[...,2]+=.13*dx
    def comb_hairline(points):
        # Comb loose fibres round the moving eyelid in the neutral head frame.
        x=np.abs(points[...,0])
        f=points[...,1]
        z=points[...,2]
        dx=x-19.
        dz=z-750.
        r=np.hypot(dx,dz)
        mask=smooth((f-22.)/11.)*smooth((z-721.)/14.)*smooth((x-5.)/7.)*smooth((52.-x)/6.)
        lift=mask*1.6*np.logaddexp(0.,(24.-r)/1.6)/np.maximum(1.,r)
        points[...,0]+=np.sign(points[...,0])*dx*lift
        points[...,2]+=dz*lift
    def comb_for_clip(points):
        # Ease the fine temple wisps under the mounting plate before mirroring.
        a,b,_=unit([.519,.812,0.])
        c,s=cos(radians(40.9)),sin(radians(40.9))
        u,v,w=70.52-points[...,0],points[...,1]-30.13,points[...,2]-774.77
        along=a*u+b*v
        x,y,h=c*along-s*w,s*along+c*w-1.23,a*v-b*u
        mask=smooth((26.-np.abs(x))/5.)*smooth((14.-np.abs(y))/5.)
        seat=-1.52+.048*x-.0041*x*x
        pressure=mask*.54*np.logaddexp(0.,(h-seat)/.54)
        points[...,0]-=b*pressure
        points[...,1]-=a*pressure
    def add_lock(p,kind,count=136,volume=.83,frizz=1,clump=locks):
        cp=np.asarray(spline(p,4))
        path=cp[:,:3].copy()
        crown=smooth((path[:,2]-760)/49)
        path[:,2]-=4.61*crown
        cp[:,3]*=(1.-.108*crown)
        # Sweep the front locks away from the pinna on each side.
        tuck=np.exp(-((path[:,2]-724)/22.6)**2)*smooth((path[:,1]+38)/46)
        path[:,1]-=22.36*tuck
        path[:,0]-=4.21*tuck
        lower=smooth((704-path[:,2])/103)
        path[:,1]-=lower*(11+smooth((path[:,1]+75)/40)*27)
        path[:,0]*=1+.086*lower-.078*np.exp(-((path[:,2]-597)/24.)**2)
        path[:,0]*=1-.151*smooth((path[:,2]-712)/57)
        path[:,0]+=2.53*np.sin((path[:,2]-702)*.142+kind*.51)*smooth((path[:,2]-718)/44)
        bend=(path[:,2]-680.)*.068+kind*.43+path[0,0]*.059
        cascade=smooth((727.-path[:,2])/80)
        path[:,0]+=cascade*(6.96*np.sin(bend)+4.71*np.sin(1.88*bend)+1.53*np.sin(2.42*bend))
        path[:,1]+=cascade*(6.72*np.cos(bend)-3.68*np.sin(2.42*bend))
        # Keep a fall of curls down the back, even with the neck turned.
        path[:,1]+=smooth((636.-path[:,2])/85)*24.1
        # Open the long waves above the tips while keeping the shoulders free.
        sideflow=smooth((path[:,0]-53.)/31.)*smooth((654.-path[:,2])/45.)*smooth((path[:,2]-513.)/37.)
        path[:,0]+=sideflow*(5.64+4.46*np.cos((path[:,2]-566.)*.062))
        # Gather some of the long curls behind the waistband and sleeve.
        path[:,0]-=np.minimum(path[:,0]*.115,7.63)*smooth((601.-path[:,2])/60.)
        # The crown parts in small bundles with alternating curvature.
        u=np.linspace(0,1,len(path))
        away=smooth((path[:,2]-746)/38)*np.sin(pi*u)
        path[:,0]+=5.89*away*np.sin(21*u+kind)
        path[:,2]+=3.45*away*np.cos(18*u+kind*1.9)
        swept=smooth((path[:,1]-34)/16)*smooth((path[:,2]-748)/47)
        path[:,0]+=5.47*swept*smooth(path[:,0]/21)
        path[:,2]+=5.37*swept
        # Set the temple sweep back enough to expose the outer brow.
        high=smooth((path[:,2]-747)/34)
        temple=smooth((path[:,0]-33)/23)*high
        path[:,1]-=4.76*temple
        path[:,0]-=2.76*temple
        path[:,2]-=2.91*temple
        cp[:,3]*=1.-.086*temple
        cp[:,3]*=1.-.208*cascade
        turn=False
        if path[-1,2]<626:
            fall=np.linspace(0,1,len(path))
            u=smooth((fall-.819)/.181)
            phase=4.25*u+.096*path[-1,0]
            path[:,0]+=8.15*u*np.sin(phase)
            path[:,1]+=7.56*u*np.cos(phase)
            # Let the tips curl back up into tapered hooks at the bottom.
            # Hold the last section behind the sleeves as it turns.
            path[:,0]+=2.14*u*np.sin(phase*1.66)
            path[:,1]-=1.79*u
            path[:,2]+=7.71*u*u+3.26*np.power(u,4)
            cp[:,3]*=(1-.657*u*u)
            # Reuse the last nine samples for a rounded open curl. No new RNG calls.
            turn=path[-1,2]<550. and path[-1,0]>52. and abs(path[-8,0]-path[-1,0])<34.
            if turn:
                tip=path[-1].copy()
                seed=.191*tip[0]+.277*path[-8,0]+kind+.159*path[0,2]
                r=7.8+1.15*sin(seed)
                x=.52*tip[0]+.48*path[-6,0]-4.*smooth((tip[0]-75.)/23.)
                hand=1. if path[-8,0]<x else -1.
                arc=np.linspace(0.,3.68+.34*cos(1.7*seed),6)
                path[-6:,0]=x+hand*r*np.cos(arc)
                path[-6:,2]=tip[2]-5.4+r*(1.-np.sin(arc))
                depth=path[-9:,1].copy()
                start=path[-10].copy()
                control=start+unit(start-path[-11])*9.8
                end=path[-6].copy()
                u=np.arange(1,4)[:,None]/4.
                path[-9:-6]=(1-u)**3*start+3*(1-u)**2*u*control+3*(1-u)*u**2*(end+[0.,0.,9.2])+u**3*end
                path[-9:,1]=depth-6.2*smooth(np.arange(1,10)/6.)
                cp[-7:,3]*=1.+.69*np.sin(np.linspace(0.,pi,7))
        tangent=unit(np.gradient(path,axis=0))
        v=[unit(np.cross(tangent[0],(0,1,0)))]
        for t in tangent[1:]:v.append(unit(v[-1]-t*np.dot(t,v[-1])))
        v=np.asarray(v);w=np.cross(tangent,v)
        t=np.linspace(0,1,len(path))
        a=np.arange(18)[:,None]*tau/18
        # Irregular longitudinal furrows create a strand pattern at browser resolution.
        size=np.maximum(cp[:,3],.09)
        groove=(.764+.071*np.sin(7*a+.9*t)+.092*np.cos(5*a-1.6*t))*size
        ang=a+.48*np.sin(t*3.28)
        shell=path[None]+(np.cos(ang)[:,:,None]*v+volume*np.sin(ang)[:,:,None]*w)*groove[:,:,None]
        dress_back(shell,turn)
        brow_sweep(shell)
        for s in (-1,1):
            reflect=np.array([s,1,1])
            clump.surface(shell.transpose(1,0,2)*reflect,core[kind],cap=True)
            for j in (0,4,8,12,16):
                q=shell[j,::2]*reflect
                if len(q)>3:
                    clump.tube(q,np.maximum(.05,np.minimum(.38,size[::2]*.08)),hues[2+(j//4+kind)%4],n=4)
        g=lambda:rng.uniform(size=(count,1))
        phase=t[None,:]
        wild=(g()<.103)
        a0=tau*g();n=tau*g()
        span=(.772+g()*.41)*size
        freq=g()*8.9+4
        amplitude=(g()*2.68+1.14+wild*11.22)*frizz
        curl=a0+(g()-.49)*1.26*phase+.228*np.sin(freq*phase+n)+.058*np.sin(40*phase+a0)
        ripple=(np.sin(n+phase*freq)+.097*np.cos(33*phase+a0)+.084*np.sin(16*phase+n))
        d=span+amplitude*(.22+.78*np.sin(pi*phase)**.78)*ripple+wild*frizz*5.*np.sin(pi*phase)
        d+=rng.normal(0,.124,size=d.shape)
        if turn:
            # Splay only preselected wild strands as the locks swing back up.
            z=np.linspace(0.,1.,9)[None]
            d[:,-9:]+=wild*(2.+2.6*np.cos(n+2.9*z))*np.sin(.86*pi*z)
        curves=path+(np.cos(curl)[:,:,None]*v+volume*np.sin(curl)[:,:,None]*w)*d[:,:,None]
        dress_back(curves,turn)
        brow_sweep(curves)
        comb_hairline(curves)
        comb_for_clip(curves)
        radii=(.052+.118*g())*np.minimum(1,np.minimum(.38+9*t,.065+(1-t)*7))
        tones=np.clip(np.round(rng.normal([2.53,3.4,3.93][kind]+.984*float(smooth((723.-path[-1,2])/157))-1.396*float(smooth((path[-1,2]-693)/86)),1.39,count)),0,6)
        tint=.164*sin(.24*path[0,1]+.14*path[-1,0]+2.5)+.113*np.cos(2.*a0[:,0]+kind*.5)
        for tone in range(7):
            mask=tones==tone
            if not np.any(mask):continue
            bits=buckets.setdefault((clump,len(path),tone),[[],[],[]])
            for s in (-1,1):
                bits[0].append(curves[mask]*[s,-1,1]*U)
                bits[1].append(radii[mask]*U)
                bits[2].append(tint[mask])
    def scalp(t,x):
        # Recess the edge of the cap into the skull under the swept locks.
        # This leaves the hairline to the curls, including at the low LOD.
        a=acos(max(-1,min(1,cos(x))))
        temple=smooth((1.37-a)/.54)
        part=(.097+.056*sin(2.93*a)**2)*temple
        theta=t*min(2.35,.728+.593*a-part)
        edge=temple*smooth((t-.747)/.253)
        return ((66.1-3.66*edge)*sin(x)*sin(theta),
                -3+(68.2-5.64*edge)*cos(x)*sin(theta),
                750.62+(68.67-2.56*edge)*cos(theta))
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
            (16+4*t,53-75*t,806+11.3*sin(t*pi),8.63+1.9*t),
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
        add_lock(knots,2 if j in [0,5] else j%2,241,.84,.89)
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
               (53+3.1*j,43-8*d,775.34+1.68*j,5.92),
               (64+2*j,35-7*d,769.5-j,5.96),
               (67.4+1.67*j,25-7*d,758-4*j,6.71),
               (66+2.7*j,14-6*d,750-3*j,4.98),
               (62+1.6*j,11-7*d,746-3*j,.21)]
        add_lock(knots,[1,1,0,2,1][j],75,.915,.64)
    for j in range(3):
        knots=[(59,32-8*j,777+4*j,1.68),(71,21-5*j,761+2*j,4.1),(74,10-5*j,747-3*j,3.8),
               (69,-6-4*j,735-2*j,3.3),(62,-12-6*j,728-2*j,1.37)]
        add_lock(knots,2-j%2,47,.88,.86)
    # A pair of loose temple waves turns back above the ear.
    for j in range(4):
        u=j/3
        knots=[(43,39-7*u,791+2*u,2.6),(59+2*u,42-4*u,770+6*u,5.51),
               (62+4*u,37-5*u,755+6*u,6.3),(58.7+6*u,31.1-3*u,747+4*u,5.2),
               (64+3*u,28-2*u,740+3*u,5.18),(76+2*u,12-2*u,735+4*u,5.11),
               (83,13,743,4.53),(78,12,755,3.54),(72,9,757,1.62)]
        add_lock(knots,[1,0,2,1][j],88,.74,.98)
    for j in range(2):
        knots=[(65,13,755,3.9),(76,7,737+5*j,5.9),(77,-.7,724,4.71),
               (79+3*j,-2,708,4.37),(69+2*j,-5,699,4.15),(68,0,687,3.25),
               (79,13,673,1.46),(82,5,654,.5)]
        add_lock(knots,2-j,71,.75,1.3)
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
    # Fine, lifted temple curls follow the broad waves down to the shoulders.
    for j in range(7):
        a0=2.23*j
        first=776-3*j
        knots=[(58.,19-j*3.1,first,1.73),(67.,15-j*3.1,first-17,1.76)]
        for k in range(13):
            t=(k+1)/13
            q=k*.887+a0
            knots.append((69.35+t*12.01+13.2*sin(q)+5.2*sin(1.55*q),
                          6.-j*4.85-t*33.9+10.1*cos(q),first-17-t*(167.8+23.4*sin(j)),1.44*(1.-t)+.19))
        add_lock(knots,2 if j in [0,1,6] else 1,19,.93,1.03)
    # Slim tendrils turn around the ear and coil back at the nape.
    for j in range(3):
        q=j*2.9
        add_lock([(56,39-q,774+q,1.67),(63.4,34-q,761,2.41),
                  (59+q,30-q,746,2.1),(57.4+q*.5,31.2-q,737,1.21),
                  (58.1+q,24.53-q,727,.79),(64.27+q,12.41-q,714,.87),
                  (66.8+q,8.5-q,702,.91),(61.4+q,6.4-q,694,.58),
                  (55+q,12.6-q,688,.19)],1+j%2,41,.82,1.18)
    # Let the upper wave fall forward and roll back over the shoulders.
    # Work on both sides after shaping the hooks and setting the barrette.
    def sweep(x,f,z):
        rim=smooth((np.abs(x)-72.)/15.)*smooth((745.-z)/16.)
        rim*=smooth((z-621.)/23.)*smooth((5.-f)/20.)
        sleeve=np.exp(-((z-652.)/17.)**2)
        back=smooth((-f-38.)/36.)
        radial=2.7*np.abs(x)/np.maximum(45.,-f)
        dx=4.75*np.exp(-((z-691.)/18.)**2)+(radial*back-4.96*(1.-back))*sleeve
        df=7.15*np.exp(-((z-723.)/19.)**2)-(6.4-3.7*back)*sleeve
        # Give the rear crown a little lift. Roll the high front arches back
        # on both sides while preserving the scalp and centre part.
        u=np.abs(x)
        radius=np.sqrt(x*x+(f+3.)**2+(z-750.)**2)
        rear=smooth((z-798.)/18.)*smooth((9.-f)/22.)*smooth((46.-u)/19.)
        rear*=smooth((radius-69.4)/6.2)
        fringe=smooth((z-789.)/16.)*smooth((f-24.)/19.)*smooth((50.-u)/14.)
        fringe*=smooth((radius-69.4)/14.8)
        roll=smooth((z-790.)/25.)
        arch=roll*smooth((u-5.)/23.)
        dz=3.76*rear+fringe*(2.67*(1.-roll)-3.33*arch)
        return np.sign(x)*(rim*dx-1.48*fringe*arch),rim*df-2.4*fringe*roll,dz
    v=np.asarray(locks.v)
    v+=np.column_stack(sweep(*v.T))
    locks.v=v.tolist()
    locks.ribbon_rest={}
    locks.ribbon_pairs={}
    # Each dye has its own native object. Curves of different lengths share
    # one modifier and an explicit offset per run in the portable exporter.
    import fibre
    for dye,material in enumerate(hues):
        points=[];widths=[];runs=[];tints=[];pairs=[]
        for (clump,k,tone),(xyz,radii,tint) in buckets.items():
            if tone!=dye:continue
            points.extend(v.reshape(-1,3) for v in xyz)
            widths.extend(v.ravel() for v in radii)
            tints.extend(tint)
            runs.extend((sum(len(v) for v in xyz),k))
            # The two sides of each lock are adjacent blocks. A run can
            # contain many locks of different widths in the same dye.
            assert len(xyz)%2==0
            pairs.append([len(v) for v in xyz[::2]])
        if not runs:continue
        d=bpy.data.hair_curves.new('Copper filaments '+str(dye))
        d.add_curves(np.repeat(np.array(runs[1::2]),runs[::2]).tolist())
        p=np.concatenate(points).astype('f')
        x,f,z=(p.astype(float)*AXIS/U).T
        dx,df,dz=sweep(x,f,z)
        # Ease the few forward flyaways that meet the raised sleeve.
        edge=668.+5.6*smooth((76.-np.abs(x))/14.)+2.6*smooth((np.abs(x)-88.)/9.)
        gust=smooth((f-7.)/4.)*smooth((681.-z)/5.)
        near=np.maximum(gust,smooth((edge-z+.54*f)/3.4))
        near*=smooth((z-638.)/12.)*smooth((684.-z)/8.)
        start=0
        for n,k in zip(runs[::2],runs[1::2]):
            u=slice(start,start+n*k)
            peak=np.max(near[u].reshape(n,k),axis=1)
            relief=12.5*np.repeat(peak,k)*smooth((z[u]-638.)/18.)*smooth((691.-z[u])/18.)
            df[u]-=np.maximum(0.,relief+np.minimum(df[u],0.))
            start+=n*k
        j=np.flatnonzero((dx!=0.)|(df!=0.)|(dz!=0.))
        # Keep a sparse scratch copy for transporting strip frames. No
        # attributes or extra vertices survive into either exported file.
        locks.ribbon_rest[d.name]=(j,p[j])
        locks.ribbon_pairs[d.name]=pairs
        p[j,0]+=dx[j]*U
        p[j,1]-=df[j]*U
        p[j,2]+=dz[j]*U
        d.attributes['position'].data.foreach_set('vector',p.ravel())
        d.attributes.new('radius','FLOAT','POINT').data.foreach_set('value',np.concatenate(widths).astype('f'))
        variation=np.concatenate(tints)
        variation=np.clip(variation-variation.mean(),-.35,.35)
        d.attributes.new('Lock tint','FLOAT','CURVE').data.foreach_set('value',variation.astype('f'))
        d['runs']=runs
        locks.link(fibre._put('Sienna strands '+str(dye),d,material))
    # Ornamental asymmetry belongs to the removable prop layer.
    clip=a.piece('Hair clip','Props','Hair','Hairstyle')
    gold=paint('Gilt',(.588,.351,.099),.269,.936)
    bronze=paint('Burnished',(.282,.091,.022),.342,.884)
    shine=paint('Gilt pearls',(.729,.501,.215),.237,.914)
    # The long axis follows the temple. The hinge axle runs across it.
    along=unit([.519,.812,0.])
    normal=np.array([-along[1],along[0],0.])
    tilt=radians(40.9)
    axis=along*cos(tilt)-np.array([0.,0.,sin(tilt)])
    crossbar=along*sin(tilt)+np.array([0.,0.,cos(tilt)])
    def pin(x,y,h):
        return np.array([-70.52,30.13,774.77])+axis*x+crossbar*(y+1.23)+normal*(h-.48)
    def jewel(x,y,h=0.):
        return pin(x,y,.88+.048*x-.0041*x*x+h)
    def rail(x):
        return -3.55-.0027*x*x
    def vine(points,r=.45,h=0.,m=gold,close=False):
        path=[jewel(x,y,h) for x,y in points]
        r=np.asarray(r)*1.172 if not np.isscalar(r) else r*1.172
        if close:clip.wire(path,r,m,n=7,k=4)
        else:clip.tube(path,r,m,n=7,k=4)
    # Half-round lower rail and the raised return of the chased edge.
    bar=np.linspace(-19.65,18.22,43)
    clip.tube([jewel(x,rail(x),-.33) for x in bar],.842,gold,n=10)
    clip.tube([jewel(x,rail(x)+.56,.14) for x in bar],.242,shine,n=7)
    # The closed spring pin. Its central knuckle fits between two bored lugs.
    left=-13.6
    foot=rail(left)
    depth=-3.96
    def lug(b,r,w,hole,m):
        section=[(-w,hole),(-w,r-.14),(.12-w,r),(w-.12,r),(w,r-.14),(w,hole)]
        clip.surface([[pin(left+d*cos(t),foot+b+y,depth+d*sin(t)) for t in cycles(18)]
                      for y,d in section],m,loop=True)
    for side in (-1,1):
        lug(1.184*side,1.04,.47,.384,gold)
        clip.tube([pin(left,foot+1.184*side,depth),pin(left,foot+1.184*side,-2.14),
                   jewel(left,foot+.49*side,-.41)],.427,bronze)
    lug(0,.965,.63,.512,bronze)
    clip.tube([pin(left,foot+t,depth) for t in (-1.84,1.84)],.437,bronze,n=12)
    for t in (-1.84,1.84):clip.ball(pin(left,foot+t,depth),(.66,)*3,shine,n=10)
    clip.tube([pin(x,y,h) for x,y,h in [(-13.23,foot,-4.65),(-12,-4.24,-6.84),
        (-7.16,-4.35,-10.51),(-1.9,-4.42,-12.26),(3.8,-4.34,-12.08),
        (10.45,-4.27,-9.6),(14.6,-4.19,-6.19),(17.65,-4.22,-4.57)]],
        [.48,.67,.71,.71,.71,.71,.71,.71],bronze,n=9,k=4)
    clip.ball(pin(17.65,-4.22,-4.57),(.78,)*3,shine,n=10)
    # Turned keeper and four rounded comb teeth, each rooted in the spine.
    clip.tube([jewel(16.65,rail(16.65),-.46),pin(16.88,-4.97,-2.14),
               pin(16.86,-5.22,-4.39),pin(16.85,-4.44,-5.75),
               pin(16.86,-3.39,-5.39),pin(16.88,-3.23,-4.47)],0.497,gold,n=9,k=4)
    for x in (2.,5.,8.,11.):
        # Turn the hinge-side tooth into the same dense wave as its neighbour.
        seat=1. if x==2. else 0.
        tip=pin(x+.99+1.09*seat,1.15-.74*seat,-10.51-1.68*seat)
        clip.tube([jewel(x,rail(x),-.58),pin(x,-3.18,-1.47),
                   pin(x+.16,-1.58,-5.24),pin(x+.65+.43*seat,-.52-.26*seat,-8.32-.69*seat),tip],
                  [.53,.54,.49,.39,.29],bronze,k=3)
        clip.ball(tip,(.297,)*3,gold,n=8)
    # Pierced anthemion on the hinge end, with a returned leaf and bud.
    vine([(-19.64,-4.56),(-19.01,-1.63),(-17.29,1.1),(-14.38,1.85),(-11.92,.1),(-10.16,-2.41)],.603)
    vine([(-15.27,.26),(-14.8,2.4),(-13.08,3.54),(-11.61,2.62),(-12.15,1.06),(-13.17,1.37)],[.46,.46,.46,.435,0.375,.294],.16)
    vine([(-15.07,-4.21),(-12.66,-2.92),(-11.48,-.73),(-11.17,1.97),
          (-10.13,4.2),(-8.14,4.45)],.415,.12,shine)
    vine([(-13.11,-3.9),(-10.55,-4.36),(-8.34,-3.08),(-5.93,1.09)],.43)
    # A cinqfoil and a smaller quatrefoil grow from a twisted central stem.
    def flower(x,y,petals,span,width,angle):
        for j in range(petals):
            a=angle+tau*j/petals
            def petal(t):
                d=.49+(span-.49)*(.5+.5*cos(t))
                k=width*sin(t)*(.94+.29*cos(t))
                return jewel(x+d*cos(a)-k*sin(a),y+d*sin(a)+k*cos(a),.75-.61*cos(t))
            clip.wire([petal(t) for t in cycles(28)],.582 if petals==5 else .466,gold,n=7)
        clip.ball(jewel(x,y,1.33),(1.095,)*3,gold,n=12)
        clip.ball(jewel(x,y,2.),(.686,)*3,shine,n=10)
    flower(-4.52,1.81,5,6.42,2.27,-.11)
    flower(4.88,2.98,4,3.97,1.36,.41)
    vine([(-4.52,1.81),(-2.39,1.72),(.51,2.18),(4.88,2.98),
          (7.17,2.28),(9.81,.42),(12.67,-1.47),(16.65,-3.9)],.419,.925,shine)
    vine([(-2.72,-3.64),(-.49,-2.36),(1.54,.9),(4.,2.71)],.414,.11)
    # Reversed S scroll, open heart and seed curl on the keeper end.
    vine([(2.79,4.12),(5.21,4.33),(9.76,6.),(12.5,5.56),
          (14.13,3.52),(13.28,1.66),(11.84,1.87),(12.18,3.)],[.541,.541,.541,.541,.541,.46,0.327,.276])
    vine([(4.33,2.78),(8.2,3.52),(10.86,4.06),(13.43,3.36),
          (15.82,.33),(17.72,-.11),(17.58,1.68),(16.72,2.04)],.396,.335,shine)
    vine([(12.07,5.67),(15.11,4.99),(18.,2.64),(19.,-.56),(18.33,-4.28)],.593)
    vine([(18.6,-2.79),(16.73,-1.21),(15.18,-1.46),(14.14,-3.93)],.417,.12)
    vine([(8.05,-3.53),(6.72,-2.8),(6.84,-1.02),(8.91,-.22),(9.72,-1.42),(8.96,-1.9)],[.382,.382,.382,.354,0.264,.242])
    for x,y in [(-13.1,1.42),(12.11,3.04),(8.91,-1.86)]:
        clip.ball(jewel(x,y,.3),(.677,)*3,shine,n=10)
    # A pair of rounded loops below the rail. Both end in the gilt spine,
    # leaving room behind it for the hinge, spring and the four comb teeth.
    for x,w,d in [(-5.09,2.7,5.21),(1.54,3.38,4.41)]:
        t=np.linspace(0.,pi,20)
        arc=[jewel(x-w*cos(u)-.48*sin(u),rail(x-w*cos(u))-d*sin(u),
                   .19+2.42*sin(u)) for u in t]
        clip.tube(arc,.538,gold,n=7)
        clip.tube([arc[10],jewel(x+.15,rail(x)-1.96,1.61),jewel(x+.73,rail(x),.22)],
                  .361,shine,n=6,k=4)
    # A cupped lower leaf arches clear of the straight spring.
    clip.tube([jewel(x,y,h) for x,y,h in [
        (-11.51,-3.93,.11),(-11.44,-5.61,1.44),(-9.57,-6.29,3.41),
        (-7.16,-5.46,4.11),(-4.77,-4.41,3.17),(-3.53,-3.94,.44)]],
        .562,gold,n=7,k=4)
    clip.tube([jewel(x,y,h) for x,y,h in [
        (-10.02,-4.09,.21),(-9.12,-4.93,2.52),(-7.16,-5.46,4.09)]],
        .327,shine,n=7,k=4)
