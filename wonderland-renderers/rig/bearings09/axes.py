"""Rest landmarks and rotation channels for CAD, Blender and the web.
The controls are authoring limits for the puppet, not clinical ranges.
"""
import numpy as np
from math import sin,cos,radians

def unit(v):
    a=np.asarray(v,float)
    return a/np.linalg.norm(a)

def rotation(axis,deg):
    x,y,z=unit(axis)
    s,c=sin(radians(deg)),cos(radians(deg))
    u=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+u*s+(u@u)*(1-c)

# A single mounting angle is shared by the structural orbits, eyelids,
# globe pigmentation, control hinges and bone display directions.
ORBIT_ANGLE=17.5

def orbit_shift(side):
    # The complete socket, globe, lids and their pivots move together.
    return np.array([-3.10*side,.94,-.4])

def orbital_basis(side):
    return rotation([0.,0.,1.],-side*ORBIT_ANGLE)

def add_articulation(p):
    a=p.actor
    r=p.rabbit
    spec=a.spec
    def add(name,parent,origin,tip):
        spec[name]=(parent,np.asarray(origin,float),np.asarray(tip,float))
    def parent(key,new):
        spec[key]=(new,*spec[key][1:])
    # Two distinct structures, one flexion hinge, one oblique radioulnar axis.
    for s,suf in ((1,'.L'),(-1,'.R')):
        reflect=np.array([s,1,1])
        radial_head=(p.elbow+p.out*(5.6 if r else 4.65)+1.4*p.down)*reflect
        ulnar_end=(p.wrist-[0,4.7 if r else 4.1,0])*reflect
        add('Radius'+suf,'Forearm'+suf,radial_head,ulnar_end)
        if not r:
            # One passive skin guide shares the radial axis. The ulna stays
            # fixed to Forearm and the hand follows the entire palm turn.
            add('HalfRoll'+suf,'Forearm'+suf,radial_head,ulnar_end)
        parent('Hand'+suf,'Radius'+suf)
        add('Scapula'+suf,'Clavicle'+suf,p.shoulder*reflect-[s*12,17,1],p.shoulder*reflect)
        parent('UpperArm'+suf,'Scapula'+suf)
        for i,key in enumerate(['Little','Ring','Middle','Index','Thumb']):
            k=key+suf
            _par,start,end=spec[k]
            if i!=4:end=end-p.out*(2.47 if r else 2.7)*reflect
            if i==4:
                if r:
                    add(k,_par,start,start*.5+end*.5)
                    add('ThumbTip'+suf,k,start*.5+end*.5,end)
                else:
                    # Each thumb has a moving first metacarpal, proximal
                    # phalanx and distal phalanx. Opposition starts at the wrist.
                    mc=start+(end-start)*.416
                    ip=start+(end-start)*.746
                    add('ThumbBase'+suf,_par,start,mc)
                    add(k,'ThumbBase'+suf,mc,ip)
                    add('ThumbTip'+suf,k,ip,end)
            else:
                mid=start*.55+end*.45;tip=start*.225+end*.775
                add(k,_par,start,mid)
                add(key+'Mid'+suf,k,mid,tip)
                add(key+'Tip'+suf,key+'Mid'+suf,tip,end)
        if r:
            # The cutaway hangs from a panel over the thigh. This local
            # control lets cloth slip on the rigid leg without shifting it.
            add('Panel'+suf,'Thigh'+suf, p.hip*reflect, (s*70,47,194))
            # The facing can close against the chest as the arm swings in.
            add('Revers'+suf,'Chest',(s*10,-12,358),(s*10,-12,391))
        add('Toes'+suf,'Foot'+suf,(s*p.ankle[0],39,14),(s*p.ankle[0],66,13))
        add('Eye'+suf,'Head',(s*(26.58 if r else 24),52.39 if r else 45,p.crown+(13 if r else 0)),
            (s*(26.58 if r else 24),66.39 if r else 63,p.crown+(13 if r else 0)))
        if r:
            add('Whisk'+suf,'Head',(s*20.1,82.09,p.crown-22.72),
                (s*98.7,51.25,p.crown-25.))
            key='Eye'+suf
            parent_key,base,tip=spec[key]
            shift=orbit_shift(s)
            add(key,parent_key,base+shift,tip+shift)
        # The lids swing over the eyeball on the socket centre. Eye movement
        # and eyelid movement are independent children of the skull.
        _,centre,_=spec['Eye'+suf]
        for name,offset in [('UpperLid',5.),('LowerLid',-5.)]:
            add(name+suf,'Head',centre,centre+[0,11 if r else 14,offset])
        if r:
            basis=orbital_basis(s)
            for part in ('Eye','UpperLid','LowerLid'):
                parent_key,base,tip=spec[part+suf]
                add(part+suf,parent_key,base,base+basis@(tip-base))
        if not r:add('Brow'+suf,'Head',(s*21,0,763),(s*21,54,777))
    add('Jaw','Head',(0,0,p.crown-22),(0,46,p.crown-55))
    # Topological order remains deterministic if the kinematics are extended.
    a.spec={}
    while len(a.spec)<len(spec):
        last=len(a.spec)
        for k,entry in spec.items():
            if entry[0] is None or entry[0] in a.spec:a.spec[k]=entry
        assert last<len(a.spec),'Loop in the joint tree'

def axes(p):
    a=p.actor
    data={}
    def channel(key,label,axis,minimum,maximum):
        assert key in a.spec,key
        data.setdefault(key,[]).append([label,unit(axis).round(9).tolist(),minimum,maximum])
    x,y,z=np.eye(3)
    for k,bend,tilt,turn in [('Root',15,15,180),('Pelvis',24,18,30),('Spine',27,18,22),
                             ('Chest',24,18,35 if a.rabbit else 26),('Neck',25,24,32),('Head',33,27,48)]:
        channel(k,'Pitch',-x,-bend,bend)
        channel(k,'Tilt',y,-tilt,tilt)
        channel(k,'Turn',-z,-turn,turn)
    channel('Jaw','Open',-x,0,22 if a.rabbit else 7)
    if a.rabbit:channel('Tail','Lift',-x,-14,20)
    for s,l in ((1,'.L'),(-1,'.R')):
        mirror=np.array([s,1,1])
        outer=p.out*mirror
        down=p.down*mirror
        def c(key,label,axis,low,high):channel(key+l,label,axis,low,high)
        c('Clavicle','Elevate',-s*y,-10,24)
        c('Clavicle','Reach',s*z,-14,24)
        c('Scapula','Upward rotation',-s*y,-8,36)
        c('UpperArm','Lift',-s*y,-43,86)
        c('UpperArm','Reach',s*outer,-43,130)
        c('UpperArm','Roll',s*down,-114 if a.rabbit else -83,82)
        c('Forearm','Bend',s*outer,0,139)
        start,end=a.spec['Radius'+l][1:]
        c('Radius','Palm turn',s*(end-start),-78,78)
        c('Hand','Curl',s*y,-52,55)
        # The watch paw has additional travel at the carpal hinge.
        # Both sides of the puppet share its range, including the free hand.
        c('Hand','Deviation',s*outer,-40 if a.rabbit else -23,18)
        for key in ['Thumb','Index','Middle','Ring','Little']:
            c(key,'Curl',s*y,0,76)
            if key=='Thumb':
                if a.rabbit:c(key,'Oppose',-s*outer,-14,44)
                else:
                    c('ThumbBase','Curl',s*y,-12,56)
                    c('ThumbBase','Oppose',-s*outer,-14,44)
                    _,begin,end=a.spec['ThumbBase'+l]
                    c('ThumbBase','Roll',s*(end-begin),-26,32)
            else:
                c(key,'Spread',s*outer,-12,12)
                c(key+'Mid','Bend',s*y,0,85)
            c(key+'Tip','Bend',s*y,0,60)
        c('Thigh','Open',-s*y,-14,45)
        c('Thigh','Lift',x,-25,100)
        c('Thigh','Roll',s*z,-32,41)
        c('Shin','Bend',-x,0,129)
        if a.rabbit:
            # The hock can roll without translating the ankle. Use the
            # actual knee-to-ankle direction of the lengthened rest frame.
            line=np.array(a.spec['Foot'+l][1])-a.spec['Shin'+l][1]
            c('Shin','Twist',s*line,-31,31)
            c('Panel','Wrap',-s*z,-34,34)
            c('Panel','Drop',-x,-9,25)
            c('Panel','Gather',s*y,-16,16)
            c('Revers','Fold',s*z,0,22)
        c('Foot','Pitch',x,-37,48 if a.rabbit else 30)
        c('Foot','Tilt',s*y,-16,16)
        c('Foot','Turn',-s*z,-38,46 if a.rabbit else 35)
        c('Toes','Flex',x,-12,28)
        c('Eye','Gaze',-s*z,-17,17)
        hinge=orbital_basis(s)@x if a.rabbit else x
        c('Eye','Look up',hinge,-12,14)
        c('UpperLid','Close',-hinge,0,62 if a.rabbit else 49)
        c('LowerLid','Raise',hinge,0,42 if a.rabbit else 21)
        if not a.rabbit:c('Brow','Raise',x,-3,4)
        if a.rabbit:
            # Local roll is axial. It changes which side of the pinna is seen
            # while leaving its base and tip fixed.
            length=p.ear_axis*mirror
            across=unit([length[2],0,-length[0]])
            c('Ear','Spread',s*np.cross(length,across),-35,65)
            c('Ear','Fold',across,-28,54)
            c('Ear','Roll',s*length,-69,55)
            c('Whisk','Forward',s*z,-12,27)
            c('Whisk','Lift',-s*y,-12,16)
            # Distal section is compliant about the same local axes.
            if 'EarTip'+l in a.spec:
                c('EarTip','Flop',s*np.cross(length,across),-25,32)
                c('EarTip','Bend',across,-34,41)
                c('EarTip','Twist',s*length,-25,25)
            c('Coattail','Sway',-x,-7,42)
            c('Coattail','Flare',-s*y,-3,25)
        else:
            c('Skirt','Sway',x,-20,20)
            c('Skirt','Flare',-s*y,-3,17)
    if 'Hair' in a.spec:
        channel('Hair','Sway',x,-17,17)
        channel('Hair','Tilt',y,-12,12)
        channel('Hair','Twist',z,-13,13)
        if 'Curl.L' in a.spec:
            for sign,suffix in ((1.,'.L'),(-1.,'.R')):
                for curl,angle in [('Curl',18.),('CurlTip',28.)]:
                    channel(curl+suffix,'Swing',x,-angle,angle)
                    channel(curl+suffix,'Lift',-sign*y,-angle,angle)
                    channel(curl+suffix,'Twist',sign*z,-angle,angle)
    if 'Watch' in a.spec:
        channel('Watch','Swing',y,-35,35)
        channel('Watch','Rock',x,-28,28)
        channel('Watch','Turn',-z,-85,85)
        if 'CasePivot' in a.spec:channel('CasePivot','Swivel',z,0.,165.)
        for k in ('Hour','Minute','Sweep'):channel(k,'Clockwise',y,-360,360)
    return data

# The spectacle rim limits the upward motion of swept-back whiskers.
# Describe the same sloped stop in the exported controller table.
WHISKER_STOP = dict(driver='Forward', follower='Lift', slope=.4, intercept=16.8)


def seat_whiskers(values):
    if len(values)<2:
        return values
    forward = min(27., max(-12., values[0]))
    roof = WHISKER_STOP['intercept'] + WHISKER_STOP['slope']*forward
    return [forward, min(16., roof, max(-12., values[1]))]


def evaluate(joints,controls,pose):
    """Matrices map unposed model positions to their moving attachment frames."""
    mats={};local={}
    for name,(parent,head,tail) in joints.items():
        R=np.eye(3)
        values=pose.get(name,[])
        if name.startswith('Whisk.'):
            values=seat_whiskers(values)
        for v,(label,axis,lo,hi) in zip(values,controls.get(name,[])):
            R=R@rotation(axis,np.clip(v,lo,hi))
        if name.startswith('HalfRoll.'):
            source='Radius'+name[-2:]
            _,axis,low,high=controls[source][0]
            R=rotation(axis,.5*np.clip(pose.get(source,[0.])[0],low,high))
        if name=='Watch':
            R=mats[parent][:3,:3].T@mats['Root'][:3,:3]@R
        mat=np.eye(4);mat[:3,:3]=R
        mat[:3,3]=head-R@head
        if name=='Root':mat[:3,3]+=pose.get('shift',[0,0,0])
        local[name]=R
        mats[name]=mats[parent]@mat if parent else mat
    return mats,local

def manifest(p):
    names=('elbow','shoulder','wrist','hand','ankle','hip','knee','out','down')
    a=p.actor
    landmarks={key:getattr(p,key).tolist() for key in names}
    if getattr(p,'recut',False):
        for key,bone in [('elbow','Forearm'),('shoulder','UpperArm'),('wrist','Hand'),('ankle','Foot'),('hip','Thigh'),('knee','Shin')]:
            landmarks[key]=a.spec[bone+'.L'][1].tolist()
        landmarks['hand']=a.spec['Hand.L'][2].tolist()
    return dict(name=a.name,unitMM=1.75,suspension=getattr(a,'suspension',None),
        landmarks=landmarks,
        coupledStops={k:dict(WHISKER_STOP) for k in a.spec if k.startswith('Whisk.')},
        joints={k:[pa,h.tolist(),t.tolist()] for k,(pa,h,t) in a.spec.items()},controls=axes(p))
