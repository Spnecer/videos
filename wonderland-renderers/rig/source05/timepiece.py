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
    gilt=surface('Polished gold',(.872,.478,.128),.96,.204)
    brass=surface('Watch case',(.549,.254,.049),.923,.243)
    shadow=surface('Darkened brass',(.139,.061,.014),.78,.319)
    prop=surface('Ivory enamel',(.877,.74,.54),.05,.344)
    ink=surface('Blued steel',(.022,.016,.026),.457,.21)
    ruby=surface('Garnet jewel',(.42,.03,.01),.48,.24)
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
    loop.wire(circle(grip-[0,0,21],9.74,13.89,56),1.91,gilt,n=12)
    stem=clock('Winding crown')
    stem.tube([c+[0,0,v] for v in [29,32,34,35,38,39,41]],[2.65,4.19,3.8,4.9,5.3,4.74,2.61],brass,n=28)
    for t in cycles(20):
        stem.tube([c+[r*sin(t),r*cos(t),z] for z,r in [(34.8,4.75),(37.81,5.29),(39.2,4.29)]],.36,gilt,n=5)
    dial=clock('Enamel dial')
    lathe(dial,[(26.08,4.2),(26.16,6.16),(25.67,6.58),(24.51,6.83),(2,6.83)],prop)
    for r in [16.4,23.3,25.9]:
        dial.wire(circle(c+[0,6.91,0],r,n=100),.11,shadow,n=5)
    marks=clock('Roman chapter ring')
    def mark(t,x,r):return c+[r*sin(t)+x*cos(t),7.02,r*cos(t)-x*sin(t)]
    for i in range(60):
        t=tau*i/60
        marks.tube([mark(t,0,23.6 if i%5 else 22.61),mark(t,0,25.41)],.14 if i%5 else .286,ink,n=6)
    for i,word in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
        t=tau*i/12
        sizes=[1.62 if ch=='I' else 3.37 for ch in word]
        dx=-sum(sizes)/2
        for size,ch in zip(sizes,word):
            mid=dx+.5*size
            lo,hi=17.33,22.17
            strokes={'I':[(0,0)],'V':[(0,-1.27),(0,1.27)],'X':[(-1.32,1.32),(1.32,-1.32)]}
            for j,(bot,top) in enumerate(strokes[ch]):
                marks.tube([mark(t,mid+bot,lo),mark(t,mid+top,hi)],.362 if not j else .168,ink,n=7)
                for x,r in [(bot,lo),(top,hi)]:
                    marks.tube([mark(t,mid+x+d,r) for d in (-.632,.632)],.145,ink,n=5)
            dx+=size
    for name,key,t,r,f,w,mt in [('Hour hand','Hour',-30.3,14,7.53,.81,ink),
            ('Minute hand','Minute',-4,20.72,8.48,.63,ink),('Second hand','Sweep',166,21.64,9.37,.199,ruby)]:
        hand=clock(name,key)
        def u(v,off=0):return mark(radians(t),off,v)+[0,f-7.02,0]
        hand.tube([u(v) for v in [-4,0,r*.58,r*.77,r]],np.array([.752,1,1.1,.71,.12])*w,mt,n=8)
        if key!='Sweep':hand.wire([u(r*.671+1.82*sin(g),1.251*cos(g)) for g in cycles(20)],.49*w,mt,n=6)
        else:hand.wire([u(-3.65+1.06*sin(g),1.06*cos(g)) for g in cycles(16)],.243,ruby,n=6)
    case.ball(c+[0,9.51,0],(1.76,.89,1.76),gilt,n=24)
    case.ball(c+[0,10.22,0],(.923,.58,.923),ink,n=16)
    ring=clock('Jump ring')
    ring.tube([c-[0,0,30.2],c-[0,0,34.3]],[1.84,1.21],brass,n=10)
    ring.wire(circle(end,2.6,3.71,30),.947,gilt,n=8)
    clasp=clock('Waistcoat clasp','Pelvis')
    clasp.tube([fob-[0,11,0],fob-[0,3,0]],[3.3,1.91],brass,n=10)
    clasp.wire(circle(fob,3.92,2.84,26),.961,gilt,n=9)
    for index in range(1,spec['intervals']):
        # Link geometry is centred in its own local frame. Both end rings are fixed.
        item=a.piece('Chain link '+str(index).zfill(2),'Props','Root','Watch chain')
        item.link_number=index
        tilt=.96*pi/2 if index%2 else -.05
        item.wire([[4.05*cos(g),2.22*sin(g)*sin(tilt),2.22*sin(g)*cos(tilt)] for g in cycles(26)],.734,
                  gilt if index%3 else brass,n=7,axis=[0,cos(tilt),-sin(tilt)])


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
    gravity.parent=space;gravity.location=world(spec['fall'])*100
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
            if ref=='distance':
                v.type='LOC_DIFF'
                v.targets[0].id=start;v.targets[1].id=end
            else:
                v.type='SINGLE_PROP'
                v.targets[0].id=math
                v.targets[0].data_path='["'+ref+'"]'
        driver.expression=expr
    def step(label,expr,**kwargs):expression(math.driver_add(prop(label)),expr,**kwargs)
    n=spec['intervals']
    math['pitch']=spec['pitch']
    step('span','d',d='distance')
    # The simple-expression driver evaluates single-precision custom properties.
    # Do not let a nearly taut rope round to exactly zero curvature.
    step('ratio',f'min(.99999, d/{U*n*spec["pitch"]})',d='span')
    step('a0','sqrt(max(0,1-r))*(pi+(sqrt(6)-pi)*r)',r='ratio')
    for i in range(4):
        step('a'+str(i+1),f'u-(sin(u)-{n}*r*sin(u/{n})) / min(-1e-10,cos(u)-r*cos(u/{n}))',u='a'+str(i),r='ratio')
    step('radius','d*.5/max(1e-9,sin(u))',d='span',u='a4')
    for part in a.parts.values():
        if not hasattr(part,'link_number'):continue
        i=part.link_number
        ob=part.obs[0]
        ob.parent=None;ob.parent_type='OBJECT';ob.parent=arc
        # Evaluated F-curves in Blender can round tiny translations to zero.
        # Keep both animated local coordinates outside that dead zone and
        # subtract the same constant in the fixed parent transform.
        from mathutils import Matrix
        ob.matrix_parent_inverse=Matrix.Translation((-.156,0,.023))
        ob.rotation_mode='XYZ'
        t=repr(2*i/n-1)
        expression(ob.driver_add('location',0),'.156+d*.5+r*sin(u*'+t+')',d='span',r='radius',u='a4')
        expression(ob.driver_add('location',2),'-.023-r*(cos(u*'+t+')-cos(u))',r='radius',u='a4')
        expression(ob.driver_add('rotation_euler',1),'-u*'+t,u='a4')
        ob['socket']='Waistcoat clasp to jump ring'
    bpy.context.view_layer.update()
