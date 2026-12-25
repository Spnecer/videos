"""Motion tracks authored independently of the meshes. Distances use figure scale."""
from kinematics import *
from math import pi,tau
import math
X,Y,Z=np.eye(3)
def blend(t):
    x=np.clip(t,0.,1.)
    return (3-2*x)*x*x
def pulse(t,lo,hi):return sin(pi*np.clip((t-lo)/(hi-lo),0,1))**2
def travel(t,lo,hi):return blend((t-lo)/(hi-lo))
def wrap(t):return (t+180)%360-180

def leg(out,J,C,l,target,ground=True,point=0):
    """Two rigid segments rotating about the actual local knee axis.
    Solve at the ankle first, then cancel shank rotation for a planted foot.
    """
    s=1 if l=='.L' else -1
    hip=J['Thigh'+l][1];knee=J['Shin'+l][1];foot=J['Foot'+l][1]
    a=knee-hip;b=foot-knee
    d=target-np.array(out['shift'])-hip
    A=a[1]*b[1]+a[2]*b[2];B=a[1]*b[2]-a[2]*b[1]
    length=((d@d)-(a@a)-(b@b))*.5-a[0]*b[0]
    bend=max(0,degrees(atan2(B,A)+math.acos(np.clip(length/math.hypot(A,B),-1,1))))
    r=rotation(-X,bend)
    v=a+r@b
    pitch=degrees(asin(np.clip(d[1]/math.hypot(v[1],v[2]),-1,1))-atan2(v[1],-v[2]))
    v=rotation(X,pitch)@v
    lateral=-s*wrap(degrees(atan2(d[0],d[2])-atan2(v[0],v[2])))
    out['Thigh'+l]=[lateral,pitch,0.]
    out['Shin'+l]=[bend]
    parent=unpack(out['Thigh'+l],C['Thigh'+l])@r
    out['Foot'+l]=angles(parent.T@rotation(X,-point),C['Foot'+l]).tolist()
    return ground

def soft_hand(o,C,l,strength):
    for i,k in enumerate(['Thumb','Index','Middle','Ring','Little']):
        o[k+l]=[(37+5.33*i)*strength]
        for piece,v in [('Mid',65),('Tip',38)]:
            if k+piece+l in C:o[k+piece+l]=[v*strength]

def response(o,r,phase,envelope,tilt=1):
    if r:
        for s,l in ((1,'.L'),(-1,'.R')):
            o['Ear'+l]=[(4+s*4.55*sin(phase-.54))*envelope,6.2*envelope*sin(phase-.36),s*2.7*envelope]
            o['Coattail'+l]=[(13+s*10*sin(phase-.63))*envelope,3*envelope]
        o['Tail']=[8*envelope*sin(phase-.6)]
    else:
        o['Hair']=[.66*envelope*sin(phase-.64),1.2*envelope*sin(phase-.36),.8*envelope*cos(phase-.72)]
        for s,l in ((1,'.L'),(-1,'.R')):
            o['Skirt'+l]=[(1.36*sin(phase-.54)+s*1.41*tilt)*envelope,
                            (2.1+s*1.61*sin(phase-.56))*envelope]

def steps(J,C,r,t):
    """Two travelling chassé-like steps and their return. Swing feet clear the floor."""
    ex=travel(t,0,.135)*(1-travel(t,.85,1.))
    amplitude=42 if r else 61
    lift=11 if r else 21
    phase=tau*t*2
    feet={}
    for s,l,aa,bb in [(1,'.L',.075,.792),(-1,'.R',.292,.575)]:
        dx=amplitude*(travel(t,aa,aa+.134)-travel(t,bb,bb+.134))
        dz=lift*(pulse(t,aa,aa+.134)+pulse(t,bb,bb+.134))
        feet[l]=np.array([dx,0,dz])
    move=sum(f[0] for f in feet.values())*.5-amplitude*.145*sin(tau*t*2)*ex
    sink=(6.3 if r else 5.85)*ex*(.943+.34*cos(tau*t*4))
    out={'shift':[move,0,-sink]}
    out['Spine']=[-.8*ex,-3.15*ex*sin(phase),8*ex*sin(phase-.4)]
    out['Chest']=[-1.6*ex,-1.7*ex*sin(phase),-7*ex*sin(phase+.1)]
    out['Head']=[-5*ex,4.7*ex*cos(phase),13.1*sin(tau*t)*ex]
    for s,l in ((1,'.L'),(-1,'.R')):
        swing=s*sin(phase-.21)
        leg(out,J,C,l,J['Foot'+l][1]+feet[l],feet[l][2]<1.e-6,9*feet[l][2]/lift)
        out['Clavicle'+l]=[(8+3*swing)*ex,5.6*ex]
        out['Scapula'+l]=[(12+5*swing)*ex]
        out['UpperArm'+l]=[(34+25*swing)*ex,(15-9*swing)*ex,(5+22*swing)*ex]
        out['Forearm'+l]=[(26-10*swing)*ex]
        out['Radius'+l]=[(-31+19*swing)*ex]
        out['Hand'+l]=[-15*ex,7*sin(phase-1.08)*s*ex]
        soft_hand(out,C,l,.17*ex)
    response(out,r,phase,ex)
    return out,feet

def drill(J,C,r,t):
    ex=travel(t,0,.16)*(1-travel(t,.83,1.))
    f=(42 if r else 73)*travel(t,.04,.16)*(1-travel(t,.83,.97))
    q=pulse(t,.04,.16)+pulse(t,.83,.97)
    feet={'.L':np.array([9*f/(42 if r else 73),f,q*(13 if r else 24)]),'.R':np.zeros(3)}
    reach=[pulse(t,.22,.38)+pulse(t,.531,.638),pulse(t,.365,.519)+pulse(t,.625,.78)]
    o={'shift':[0,.49*f+(.034*f)*sum(reach),-(6 if r else 7.33)*ex]}
    o['Spine']=[4*ex,1.3*(reach[0]-reach[1]),7*(reach[1]-reach[0])]
    o['Chest']=[3*ex,0,12*(reach[1]-reach[0])]
    o['Head']=[1*ex,0,17*(reach[0]-reach[1])]
    for i,(s,l) in enumerate(((1,'.L'),(-1,'.R'))):
        k=reach[i]
        o['Clavicle'+l]=[3.4*ex,11*k]
        # Open the elbows in guard. Keep a little space between both fists
        # while rotating the punching arm towards the centre line.
        o['UpperArm'+l]=[(-28 if r else -11.9)*ex-(4 if r else 16)*k,30*ex+53*k,(-13*ex+10*k if r else -3*ex)]
        o['Forearm'+l]=[103*ex-95*k]
        o['Hand'+l]=[5*ex-5*k,0]
        o['Radius'+l]=[-20*ex-49*k]
        soft_hand(o,C,l,.91*ex)
        leg(o,J,C,l,J['Foot'+l][1]+feet[l],feet[l][2]<1.e-6)
    response(o,r,tau*4*t,ex,.55)
    return o,feet

def clip(actor,mode,duration,maker):
    J,C,_=load(actor)
    r=actor=='Rabbit'
    frames=[];error={};slip=[];low=[];contacts={};drift=[]
    for t in np.linspace(0,1,24*duration+1):
        p,feet=maker(J,C,r,t)
        for k,v in p.items():
            if k=='shift':continue
            val=limit(v,C[k])
            err=np.max(abs(val-np.array(v)))
            if err>.05:error[k]=round(max(error.get(k,0),float(err)),4)
            p[k]=val
        p={k:np.round(v,5).tolist() for k,v in p.items()}
        mats,_=evaluate(J,C,p)
        for l,v in feet.items():
            k='Foot'+l;h=J[k][1]
            tM=mats[k]
            if v[2]<1.e-6:
                actual=tM[:3,:3]@h+tM[:3,3]
                slip.append(1.75*np.linalg.norm(h+v-actual))
                low.append(turn_error(np.eye(3),tM[:3,:3]))
                if l not in contacts:contacts[l]=actual
                drift.append(1.75*np.linalg.norm(contacts[l]-actual))
            else:contacts.pop(l,None)
        frames.append(p)
    print(actor,mode,'angle clipping',error,'foot error',round(max(slip),5),'tilt',round(max(low),4),flush=True)
    print('Stance travel, mm',round(max(drift),5),flush=True)
    return dict(seconds=duration,frequency=24,poses=frames,footErrorMM=max(slip),stanceDriftMM=max(drift),footTiltDeg=max(low),clipping=error)
if __name__=='__main__':
    dest=ROOT/'Motion-lab-06'/'Library'
    dest.mkdir(exist_ok=True,parents=True)
    for actor in ['Alice','Rabbit']:
        records={}
        for name,duration,fn in [('steps',8,steps),('drill',6,drill)]:
            records[name]=clip(actor,name,duration,fn)
        if actor=='Alice':
            records['suspension']=json.loads((ROOT/'Motion-lab'/'Swing-03'/'sample.json').read_text())
        (dest/(actor+'.json')).write_text(json.dumps(records,separators=(',',':'),allow_nan=False))
