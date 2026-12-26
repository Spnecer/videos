"""A detachable watch and a chain of individually addressable links."""
from forms import *
from brocade import surface
import chain

def build(a):
    spec=a.suspension=chain.suspension(a.pattern)
    c=np.array(spec['pivot'])
    grip=np.array(spec['grip'])
    fob=np.array(spec['start'][1])
    end=np.array(spec['end'][1])
    a.spec['Watch']=('Hand.L',grip,c)
    for key in ['Hour','Minute','Sweep']:
        a.spec[key]=('Watch',c+[0,8,0],c+[0,20,0])
    gilt=surface('Polished gold',(.527,.321,.104),.968,.241)
    brass=surface('Watch case',(.263,.144,.051),.943,.267)
    shadow=surface('Darkened brass',(.139,.061,.014),.78,.319)
    prop=surface('Ivory enamel',(.628,.531,.406),.069,.546)
    ink=surface('Blued steel',(.015,.011,.016),.296,.386)
    ruby=surface('Garnet jewel',(.203,.032,.011),.61,.268)
    def clock(name,joint='Watch'):
        return a.piece(name,'Props',joint,'Pocket watch')
    case=clock('Pocket watch')
    def lathe(part,pairs,m):
        part.surface([circle(c+[0,f,0],r,n=96) for r,f in pairs],m,cap=True)
    lathe(case,[(.5,-8.7),(12,-8.42),(22,-7.7),(28,-5.7),(30.5,-4),(31.2,-2.62),
                 (31.46,.86),(31.1,2.1),(30.15,3.54),(29.83,5.17),(28.92,5.82),(25.7,5.82),(24.5,4.1)],brass)
    for r,f,d,mt in [(31.06,.5,.75,gilt),(31.06,-2.71,.56,shadow),(31.23,-1.86,.47,gilt),
                     (29.36,5.1,1.12,gilt),(27.11,5.91,.54,shadow),(26.53,6.12,.54,gilt),
                     (23.22,-7.56,.46,gilt),(21.72,-7.99,.28,shadow),(9.,-8.42,.51,gilt)]:
        case.wire(circle(c+[0,f,0],r,n=96),d,mt,n=10)
    for i in range(60):
        t=tau*i/60
        case.ball(c+[28.17*sin(t),5.947,28.17*cos(t)],(.44,.36,.44),gilt,n=8)
    for k in range(8):
        def rosette(t):return c+[(13.9+5.33*cos(t))*sin(k*pi/4+.194*sin(t)),-8.31,(13.9+5.33*cos(t))*cos(k*pi/4+.194*sin(t))]
        case.wire([rosette(t) for t in cycles(26)],.43,gilt,n=6)
    # The retention lip stands above the moving minute and second hands.
    for r,f,d,mt in [(26.86,7.44,1.085,brass),(26.87,8.93,1.04,gilt),(27.24,9.35,.42,shadow)]:
        case.wire(circle(c+[0,f,0],r,n=96),d,mt,n=10)
    from optics import watch_crystal
    watch_crystal(a,c)
    loop=clock('Winding bow')
    loop.wire(circle(c+[0,0,50.74],10.56,10.96,56),1.91,gilt,n=12)
    stem=clock('Winding crown')
    stem.tube([c+[0,0,v] for v in [29,32,34,35,38,39,41]],[2.65,4.19,3.8,4.9,5.3,4.74,2.61],brass,n=28)
    for t in cycles(20):
        stem.tube([c+[r*sin(t),r*cos(t),z] for z,r in [(34.8,4.75),(37.81,5.29),(39.2,4.29)]],.36,gilt,n=5)
    dial=clock('Enamel dial')
    lathe(dial,[(26.08,4.2),(26.16,6.16),(25.67,6.58),(24.51,6.83),(2,6.83)],prop)
    for r in [23.3,25.9]:
        dial.wire(circle(c+[0,6.91,0],r,n=100),.11,shadow,n=5)
    marks=clock('Roman chapter ring')
    def mark(t,x,r):return c+[r*sin(t)+x*cos(t),7.02,r*cos(t)-x*sin(t)]
    for i in range(60):
        t=tau*i/60
        begin=23.6 if i%5 else 22.61
        # The outer edge turns down over the radius of the enamel.
        marks.tube([mark(t,0,r)+[0,-.05-.216*max(0,r-24.48),0] for r in (begin,24.48,25.41)],
                   .205 if i%5 else .342,ink,n=6)
    for i,word in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
        t=tau*i/12
        sizes=[1.78 if ch=='I' else 3.70 for ch in word]
        dx=-sum(sizes)/2
        for size,ch in zip(sizes,word):
            mid=dx+.5*size
            lo,hi=17.33,22.17
            strokes={'I':[(0,0)],'V':[(0,-1.27),(0,1.27)],'X':[(-1.32,1.32),(1.32,-1.32)]}
            for j,(bot,top) in enumerate(strokes[ch]):
                w=.53 if not j else .335
                marks.tube([mark(t,mid+bot,lo),mark(t,mid+top,hi)],w,ink,n=7,aspect=.228/w)
                for x,r in [(bot,lo),(top,hi)]:
                    if ch=='V' and j and r==lo:continue
                    marks.tube([mark(t,mid+x+d,r) for d in (-.64,.64)],.228,ink,n=5)
            dx+=size
    for name,key,t,r,f,w,mt in [('Hour hand','Hour',-46.6,14,7.53,.81,ink),
            ('Minute hand','Minute',-4,20.72,8.48,.63,ink),('Second hand','Sweep',166,21.64,9.37,.199,ruby)]:
        hand=clock(name,key)
        def u(v,off=0):return mark(radians(t),off,v)+[0,f-7.02,0]
        # A flat section preserves the visible width at separate depths.
        hand.tube([u(v) for v in [-4,0,r*.58,r*.77,r]],np.array([.752,1,1.1,.71,.12])*w,mt,n=8,
                  aspect=.48 if key!='Sweep' else 1.)
        if key!='Sweep':hand.wire([u(r*.671+1.82*sin(g),1.251*cos(g)) for g in cycles(20)],.49*w,mt,n=6)
        else:hand.wire([u(-3.65+1.06*sin(g),1.06*cos(g)) for g in cycles(16)],.243,ruby,n=6)
    case.tube([c+[0,6.70,0],c+[0,9.3,0]],.48,gilt,n=16)
    case.ball(c+[0,9.51,0],(1.76,.89,1.76),gilt,n=24)
    case.ball(c+[0,10.22,0],(.923,.58,.923),ink,n=16)
    # A small spherical seat on the case lets the jump ring turn with
    # the last chord, even if the wearer presents the watch face forward.
    # Work in mm locally. The socket and pivot share one exact centre.
    scale=1000*U
    socket=[(1.452*sin(theta),1.452*cos(theta)) for theta in np.linspace(.016,.271,6)]
    socket.extend([(.452,1.56),(.528,3.39),(.65,5.),(1.21,8.),(1.34,9.3),(1.54,10.),(1.54,11.9)])
    case.surface([[end+np.array((r*cos(t),r*sin(t),dz))/scale for t in cycles(32)] for r,dz in socket],brass,cap=True)
    ring=clock('Jump ring','Root')
    ring.link_number=spec['intervals']+1
    ring.ball(np.zeros(3),np.full(3,1.447/scale),brass,n=32)
    yaw=-.39
    loop=[];gauge=[]
    for t in cycles(64):
        v=cos(t);w=4.36*sin(t)*(1.+.06*v)
        loop.append(np.array((-3.56*(1.-v),w*sin(yaw),w*cos(yaw)))/scale)
        gauge.append((1.111-.726*np.clip((v-.45)/.455,0.,1.)**.81)/scale)
    ring.wire(loop,gauge,gilt,n=12,axis=[0,cos(yaw),-sin(yaw)])
    clasp=clock('Waistcoat clasp','Pelvis')
    # The eyelet faces the fan of directions taken by the moving links.
    normal=unit([-.33,.396,-.856])
    left=unit(np.array([1.,0.,0.])-normal*normal[0])
    back=np.cross(left,normal)
    clasp.tube([fob-[0,11.50,0],fob-6.40*back],[2.65,.86],brass,n=10)
    clasp.wire([fob+6.40*(left*cos(t)+back*sin(t)) for t in cycles(48)],.84,gilt,n=10,axis=normal)
    # A stop at index zero slides on a straight return run behind the
    # waistcoat. The last export slot is reserved for that end fitting.
    stop=a.piece('Chain stop','Props','Root','Watch chain')
    stop.link_number=spec['intervals']
    stop.ball([-1.8,0,0],[2.46,2.4,2.45],brass,n=16)
    stop.wire([[3.91*cos(g),0,2.41*sin(g)] for g in cycles(38)],.754,gilt,n=10,axis=[0,1,0])
    for index in range(1,spec['intervals']):
        # Link geometry is centred in its own local frame.
        item=a.piece('Chain link '+str(index).zfill(2),'Props','Root','Watch chain')
        item.link_number=index
        tilt=.96*pi/2 if index%2 else -.05
        item.wire([[4.05*cos(g),2.54*sin(g)*sin(tilt),2.54*sin(g)*cos(tilt)] for g in cycles(40)],.726,
                  gilt if index%3 else brass,n=10,axis=[0,cos(tilt),-sin(tilt)])


def rig_chain(a):
    """Native constraints and simple numeric Blender drivers. No playback script."""
    spec=a.suspension
    tools=bpy.data.collections.new('R / Chain suspension')
    a.collection.children.link(tools)
    def empty(name,ref=None):
        ob=bpy.data.objects.new('Chain • '+name,None)
        tools.objects.link(ob)
        ob.empty_display_size=U*1.6;ob.hide_render=True
        ob.hide_select=True
        if ref:
            key,pt=ref
            ob.parent=a.rig;ob.parent_type='BONE';ob.parent_bone=key
            b=a.rig.data.bones[key]
            from mathutils import Matrix
            ob.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
            ob.location=world(pt)
        return ob
    start=empty('Clasp centre',spec['start'])
    end=empty('Watch centre',spec['end'])
    space=empty('Down')
    space.parent=a.rig
    con=space.constraints.new('COPY_LOCATION')
    con.target=start
    con=space.constraints.new('COPY_ROTATION')
    con.target=a.rig;con.subtarget='Root'
    gravity=empty('Gravity')
    gravity.parent=space
    # Copy Rotation includes the rest basis of the vertical Root bone.
    # Convert the model-space fall into that basis before posing the rig.
    rest=a.rig.data.bones['Root'].matrix_local.to_3x3()
    gravity.location=(rest.inverted()@world(spec['fall']))*100
    arc=empty('Suspension arc')
    pos=arc.constraints.new('COPY_LOCATION')
    pos.target=start
    track=arc.constraints.new('DAMPED_TRACK')
    track.track_axis='TRACK_X';track.target=end
    roll=arc.constraints.new('LOCKED_TRACK')
    roll.lock_axis='LOCK_X';roll.track_axis='TRACK_NEGATIVE_Z';roll.target=gravity
    math=empty('Steps')
    def prop(name):
        math[name]=.1
        return '["'+name+'"]'
    def expression(curve,expr,**kwargs):
        driver=curve.driver;driver.type='SCRIPTED'
        for var,ref in kwargs.items():
            v=driver.variables.new();v.name=var
            if ref in ('distance','opposite'):
                v.type='LOC_DIFF'
                v.targets[0].id=start if ref=='distance' else gravity
                v.targets[1].id=end
            else:
                v.type='SINGLE_PROP'
                v.targets[0].id=math
                v.targets[0].data_path='["'+ref+'"]'
        driver.expression=expr
    def step(label,expr,**kwargs):expression(math.driver_add(prop(label)),expr,**kwargs)
    n=spec['intervals']
    math['pitch']=spec['pitch']
    h=spec['pitch']*U
    # Blender snaps exceptionally small driven values to zero. Keep the
    # stored span in mm and the chord ratio in thousandths until evaluated.
    step('spanMM','1000*d',d='distance')
    # The guide always points into the same lining in the Root frame.
    # Recover its angle in the chord frame by measuring a known triangle.
    length=gravity.location.length
    step('guide',f'-acos(max(-1,min(1,((d*.001)*(d*.001)+{length**2}-a*a)/max(1e-10,{2*length}*d*.001))))',d='spanMM',a='opposite')
    step('stored',f'max(0,min({spec["takeup"]["maximum"]},{n-spec["takeup"]["slack"]}-d*.001/{h}))',d='spanMM')
    step('free',f'{n}-s',s='stored')
    step('inside','floor(s)',s='stored')
    step('part','s-j',s='stored',j='inside')
    step('ratioMilli',f'1000*min(1,(d*.001)/({h}*n))',d='spanMM',n='free')
    step('overrunMM',f'1000*max(0,d*.001-{n*h})',d='spanMM')
    step('a0','sqrt(max(0,1-r*.001))*(pi+(sqrt(6)-pi)*r*.001)',r='ratioMilli')
    for i in range(4):
        step('a'+str(i+1),'u-(sin(u)-n*r*.001*sin(u/n)) / min(-1e-10,cos(u)-r*.001*cos(u/n))',u='a'+str(i),r='ratioMilli',n='free')
    # At full extension the arc becomes a line. Maintain exact pitch at
    # the jump ring and expose any excess travel at the waistcoat end.
    step('radius',f'{h/2}/max(1e-10,sin(u/n)) if u>1e-6 and d*.001<{n*h} else 0',u='a4',n='free',d='spanMM')
    # Turn at most 14 degrees per pitch around the mouth. The hidden
    # run is measured backwards to keep every joint a chord apart.
    bound=int(spec['takeup']['maximum'])+1
    step('entry','u/n-u',u='a4',n='free')
    step('bend',str(radians(spec['takeup']['turnLimit'])))
    # Resolve the inclination into the lining in the same driven frame.
    # These are built-in Blender math expressions, with no custom driver
    # namespace or startup script. The arc's local Y points out of pattern Y.
    lining=spec['takeup']['lining']
    step('guideSide','min(1.25,max(-1.25,2*(g+1)))',g='guide')
    step('guideHeight','min(1.25,max(-1.25,4*(-e-1.75)))',e='entry')
    step('turns','abs(g-e)/b',g='guide',e='entry',b='bend')
    def ease(label,raw,**args):
        step(label+'Raw',f'min(1,max(0,{raw}))',**args)
        step(label,'x*x*(3-2*x)',x=label+'Raw')
    ease('endOfBend','(g-3.1)/.75',g='turns')
    ease('clothDepth','(v+.48)/.7',v='guideHeight')
    ease('lastBend','(v-.58)/.21',v='guideHeight')
    ease('turnTaper','(g-3.1)/.58',g='turns')
    ease('riseTaper','(v-.03)/.41',v='guideHeight')
    ease('tipTaper','(v+.32)/.96',v='guideHeight')
    step('onset',f'max({lining["start"]}+.19*v,g+.44+{lining["offset"]}*a*b)',
         v='guideHeight',g='turns',a='endOfBend',b='clothDepth')
    step('inclination',f'{lining["tilt"]}-3.48*u-.92*v',u='guideSide',v='guideHeight')
    step('slope','-.9-4.4*u+5.52*v',u='guideSide',v='guideHeight')
    step('taper',f'(5.1+{lining["tip"]}*a-4.5*b*c)*d',a='lastBend',b='turnTaper',c='riseTaper',d='tipTaper')
    for i in range(-2,bound+1):
        k=f'(j-({i}))'
        ease('ramp'+str(i),f'({k}-7.5)/6',j='inside')
        step('bank'+str(i),f'max(0,min(max(0,{k}-o)*{lining["rate"]},a)+min(1,max(0,({k}-6)/10))*l-z*t)',
             j='inside',o='onset',a='inclination',l='slope',z='ramp'+str(i),t='taper')
        if i>=-1:
            step('roll'+str(i),f'((1-p)*a+p*b)*pi/180 if {i}<=j else 0',
                 j='inside',a='bank'+str(i),b='bank'+str(i-1),p='part')
    for i in range(-1,bound+1):
        a0=f'b*(j-({i}))';a1=f'b*(j-({i-1}))'
        expr=f'e+((1-p)*max(-{a0},min({a0},g-e))+p*max(-{a1},min({a1},g-e)) if j>={i} else 2*u*({i}-s)/n)'
        step('chord'+str(i),expr,e='entry',p='part',g='guide',b='bend',j='inside',u='a4',s='stored',n='free')
    for i in range(bound,-1,-1):
        v=f'(u*(2*({i}-s)/n-1))'
        args=dict(u='a4',n='free',s='stored',r='radius')
        ax=f'd*.5+1000*r*sin({v})';az=f'-1000*r*(cos({v})-cos(u))'
        ahead={}
        if i<bound:
            args.update(j='inside',v='chord'+str(i),b='roll'+str(i))
            ax=f'x-{1000*h}*cos(v)*cos(b) if {i}<=j else '+ax
            az=f'z-{1000*h}*sin(v)*cos(b) if {i}<=j else '+az
            ahead=dict(x='x'+str(i+1),z='z'+str(i+1))
            step('y'+str(i),f'y-{1000*h}*sin(b)',y='y'+str(i+1),b='roll'+str(i))
        else:
            step('y'+str(i),'0')
        step('x'+str(i),ax,d='spanMM',**args,**({'x':ahead['x']} if ahead else {}))
        step('z'+str(i),az,**args,**({'z':ahead['z']} if ahead else {}))
    for part in a.parts.values():
        if not hasattr(part,'link_number'):continue
        i=n if part.link_number==n+1 else part.link_number%n
        ob=part.obs[0]
        ob.parent=None;ob.parent_type='OBJECT';ob.parent=arc
        # Bias the translation channels clear of Blender's tiny-value
        # rounding threshold. The parent inverse cancels the bias.
        from mathutils import Matrix
        ob.matrix_parent_inverse=Matrix.Translation((-.49,0,.49))
        ob.rotation_mode='XYZ'
        t=f'(u*(2*({i}-s)/n-1))'
        if i==n:
            # The bearing is centred on the pin. Its wire follows chord 39.
            expression(ob.driver_add('location',0),'.49+d*.001',d='spanMM')
            ob.location.z=-.49
            expression(ob.driver_add('rotation_euler',1),'0 if r<=0 else a',r='radius',a='entry')
        elif i<=bound:
            ob.rotation_mode='ZYX'
            ob.matrix_parent_inverse=Matrix.Translation((-.49,-.41,.49))
            expression(ob.driver_add('location',1),'.41+(0 if r<=0 else y*.001)',r='radius',y='y'+str(i))
            expression(ob.driver_add('rotation_euler',2),'0 if r<=0 else .5*(a+b)',
                       r='radius',a='roll'+str(i-1),b='roll'+str(i))
            expression(ob.driver_add('location',0),f'.49+(d*.001-{(n-i)*h} if r<=0 else x*.001)',
                       d='spanMM',r='radius',x='x'+str(i))
            expression(ob.driver_add('location',2),'-.49+(0 if r<=0 else z*.001)',r='radius',z='z'+str(i))
            expression(ob.driver_add('rotation_euler',1),'0 if r<=0 else -.5*(a+b)',
                       r='radius',a='chord'+str(i-1),b='chord'+str(i))
        else:
            args=dict(r='radius',u='a4',s='stored',n='free')
            expression(ob.driver_add('location',0),f'.49+(d*.001-{(n-i)*h} if r<=0 else d*.0005+r*sin({t}))',
                       d='spanMM',**args)
            expression(ob.driver_add('location',2),f'-.49+(0 if r<=0 else -r*(cos({t})-cos(u)))',**args)
            expression(ob.driver_add('rotation_euler',1),f'0 if r<=0 else -{t}',**args)
        ob['socket']='Waistcoat guide to jump ring'
    bpy.context.view_layer.update()
