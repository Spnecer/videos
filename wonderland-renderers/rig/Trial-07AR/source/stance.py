"""Step into the portrait. Each shoe can turn or travel only in its swing phase.
Both rigid segments keep the lengths measured in the actor's rest frame.
"""
from math import sin,cos,pi,radians,degrees,atan2,asin,acos,hypot
import numpy as np
from axes import rotation,unit
def decompose(M,x,y,flip=1):
    frame=np.column_stack((x,y,np.cross(x,y)))
    m=frame.T@M@frame
    return [degrees(atan2(-m[1,2],m[2,2])),
            degrees(asin(np.clip(m[0,2],-1.,1.))),
            flip*degrees(atan2(-m[0,1],m[0,0]))]

# Right and left hind-leg endpoints and swivel angles. These are puppet
# controls in the model frame. Fit both knees without scaling either shin.
HIND=[5.313,-49.776,78.11, -31.6,1.121,-.648, -23.,-29.,30.785,-11.6]

def route(r,s,e):
    if r:
        # The hind feet uncross on separate beats.
        lo,hi=(.19,.66) if s==1 else (.67,.97)
        x,f,angle=HIND[:3] if s==1 else HIND[3:6]
        z=15. if s==1 else 9.
        root=np.array([13.5,12.6,-40.87])*e
        root[2]-=2.3*sin(pi*e)**2
        yaw=33.*(.5-.5*cos(pi*min(1.,e/.615)))
    else:
        lo,hi=(.49,.994) if s==1 else (.08,.415)
        # The rear boot pivots after the hips. Its turn stays under 35
        # degrees relative to the shin even just before the landing.
        x,f,z,angle=(21.3,-17.,15.,61.1) if s==1 else (-53.7,1.,8.,9.4)
        root=np.array([10.8,1.63,-3.45])*e
        root[2]-=2.12*sin(pi*e)**2
        yaw=27.*e
    progress=min(1.,max(0.,(e-lo)/(hi-lo)))
    u=.5-.5*cos(pi*progress)
    ankle=np.array([s*(39. if r else 35.),-6. if r else 0.,39. if r else 45.])
    ground=ankle+(np.array([x,f,ankle[2]])-ankle)*u
    ground[2]+=z*sin(pi*progress)**2
    return root,yaw,ground,angle*u

def fit(p,j,side,e,r):
    s=1 if side=='.L' else -1
    offset,yaw,target,turn=route(r,s,e)
    p['shift']=offset.tolist()
    p['Root']=[0.,0.,yaw]
    p['Pelvis']=[0.,0.,0.]
    hip=np.array(j['Thigh'+side][1])
    knee=np.array(j['Shin'+side][1])
    foot=np.array(j['Foot'+side][1])
    a=knee-hip;b=foot-knee
    d=rotation((0,0,1),yaw)@(target-offset)-hip
    A=a[1]*b[1]+a[2]*b[2]
    B=a[1]*b[2]-a[2]*b[1]
    need=((d@d)-(a@a)-(b@b))*.5-a[0]*b[0]
    bend=max(0.,degrees(atan2(B,A)+acos(np.clip(need/hypot(A,B),-1,1))))
    v=a+rotation((-1,0,0),bend)@b
    pitch=degrees(asin(np.clip(d[1]/hypot(v[1],v[2]),-1,1))-atan2(v[1],-v[2]))
    v=rotation((1,0,0),pitch)@v
    lateral=-s*((degrees(atan2(d[0],d[2])-atan2(v[0],v[2]))+180)%360-180)
    p['Thigh'+side]=[lateral,pitch,0.]
    p['Shin'+side]=[bend]
    p['Foot'+side]=[bend-pitch,lateral,s*(turn-yaw)]
    if not r:
        # A small bend at the ball follows the swing. Zero throughout
        # planted frames, with continuous angular speed at each end.
        p['Toes'+side]=[(target[2]-foot[2])*(.47 if s==1 else .813)]
        return
    # Roll the whole leg around the line between the two fixed endpoints.
    # Split the counter-rotation between the shin and the planted foot.
    X,Y,Z=np.eye(3)
    pole=(HIND[7] if s==-1 else HIND[6])*e
    # Carry the hocks forward on the second beat. The knee can swivel
    # about the hip-to-ankle line without shifting either planted paw.
    u=max(0.,min(1.,(e-.26)/.74))
    pole+=(3.67 if s==1 else 4.4)*u*u*(3.-2.*u)
    # Finish the knee turn about the fixed hip-to-ankle line.
    v_turn=max(0.,min(1.,(e-.56)/.44))
    pole+=(2. if s==1 else 3.)*v_turn*v_turn*(3.-2.*v_turn)
    upper=rotation(unit(d),pole)@rotation(-s*Y,lateral)@rotation(X,pitch)
    counter=(HIND[8] if s==1 else HIND[9])*e
    lower=rotation(-X,bend)@rotation(s*unit(b),counter)
    sole=(upper@lower).T@rotation(-Z,turn-yaw)
    p['Thigh'+side]=decompose(upper,-s*Y,X)
    p['Shin'+side]=[bend,counter]
    p['Foot'+side]=decompose(sole,X,s*Y,-1)
