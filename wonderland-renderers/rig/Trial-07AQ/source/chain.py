"""A chain with a linear take-up guide sewn into the waistcoat.

The chord distance between adjacent centres, rather than the length of the
smooth arc, determines the pitch. Everything below works in the Root frame.
"""
import numpy as np
from math import sin,cos,pi,sqrt,acos
from axes import rotation,unit

def suspension(p):
    from seat import SEAT
    grip=p.wrist+16.3*p.down+[0,1.91,0]-4.1*p.out+SEAT[:3]
    centre=grip-[0,0,73-SEAT[3]]
    return dict(pitch=5.84,intervals=40,fall=[-.09,.77,-1.],
                takeup=dict(maximum=19.,slack=12.95,limit='slide',turnLimit=14.,swivel=True,
                            lining=dict(start=3.43,offset=1.175,tilt=20.66,rate=12.3,tip=2.02)),
                grip=grip.tolist(),pivot=centre.tolist(),
                start=['Pelvis',[11.5,82.5,280.]],end=['Watch',(centre-[0,0,37]).tolist()])

def arc_angle(n,d):
    d=min(1.,d)
    a=sqrt(1-d)*(pi+(sqrt(6)-pi)*d)
    for _ in range(4):
        a-=(sin(a)-n*d*sin(a/n))/min(-1.e-10,cos(a)-d*cos(a/n))
    return a

def lining_angles(feed,entrance,delta,limit):
    """Inclination of each hidden chord out of the hanging plane.

    The first few links must pass through the bound eyelet. Once clear, the
    return turns along the chest. Distance into the lining is in pitches.
    The two inputs are the guide angle and the measured angle of the span,
    so the same channel works for new motions as well as the original clips.
    """
    pocket=feed.get('lining')
    if not pocket:return lambda k:0.
    def clamp(x):return min(1.,max(0.,x))
    def smooth(x):
        t=clamp(x)
        return t*t*(3.-2.*t)
    u=min(1.25,max(-1.25,2*(delta+1)))
    v=min(1.25,max(-1.25,4*(-entrance-1.75)))
    g=abs(delta-entrance)/limit
    onset=max(pocket['start']+.19*v,
              g+.44+pocket['offset']*smooth((g-3.1)/.75)*smooth((v+.48)/.7))
    angle=pocket['tilt']-3.48*u-.92*v
    slope=-.9-4.4*u+5.52*v
    taper=(5.1+pocket['tip']*smooth((v-.58)/.21)
           -4.5*smooth((g-3.1)/.58)*smooth((v-.03)/.41))*smooth((v+.32)/.96)
    def bank(k):
        a=min(max(0.,k-onset)*pocket['rate'],angle)
        a+=clamp((k-6.)/10)*slope-smooth((k-7.5)/6.)*taper
        return -max(0.,a)*pi/180
    return bank

def solve(spec,mat):
    root=mat['Root']
    def eyelet(ref):
        key,pt=ref
        m=mat[key]
        return root[:3,:3].T@(m[:3,:3]@pt+m[:3,3]-root[:3,3])
    start=eyelet(spec['start'])
    span=eyelet(spec['end'])-start
    dist=np.linalg.norm(span)
    x=unit(span) if dist>1.e-6 else np.array([1.,0,0])
    cross=np.cross(x,spec['fall'])
    if np.linalg.norm(cross)<1.e-8:cross=np.cross(x,[1.,0,0])
    y=unit(cross)
    basis=np.stack((x,y,np.cross(x,y)),axis=1)
    n=spec['intervals']
    # Dragging the hand pays out the weight hidden in the lining. The
    # free arc can have a non-integer number of pitches. One link at the
    # mouth of the guide eases from the straight run to the arc.
    h=spec['pitch'];feed=spec['takeup']
    tucked=np.clip(n-feed['slack']-dist/h,0.,feed['maximum'])
    free=n-tucked
    alpha=arc_angle(free,dist/(free*h))
    if dist>=n*h or alpha<=1.e-6:
        slots=[*range(1,n),0]+([n] if feed.get('swivel') else [])
        return [(start+x*(dist-(n-i)*h),basis.copy()) for i in slots]
    radius=h*.5/sin(alpha/free)
    j=int(np.floor(tucked))
    t=tucked-j
    delta=-acos(float(np.clip(x@unit(spec['fall']),-1.,1.)))
    def at(i):return alpha*(2*(i-tucked)/free-1)
    def arc(v):return np.array([dist*.5+radius*sin(v),0.,-radius*(cos(v)-cos(alpha))])
    def step(v):return h*np.array([cos(v),0.,sin(v)])
    # Round off the guide with a series of short chords. A pitch straddling
    # the guide interpolates between the same two angles as its neighbours
    # will use after one whole pitch slides into the waistcoat.
    if 'turnLimit' in feed:
        entrance=-alpha+alpha/free
        step_angle=2*alpha/free
        limit=feed['turnLimit']*pi/180
        def guide(k):
            return entrance+min(k*limit,max(-k*limit,delta-entrance))
        def chord(i):
            if i>j:return entrance+step_angle*(i-tucked)
            return (1-t)*guide(j-i)+t*guide(j-i+1)
        bank=lining_angles(feed,entrance,delta,limit)
        def incline(i):
            return 0. if i>j else (1-t)*bank(j-i)+t*bank(j-i+1)
        poses={}
        p=np.array([dist,0.,0.])
        for i in reversed(range(n)):
            theta=chord(i)
            beta=incline(i)
            if i>j:
                p=arc(at(i))
            else:
                p=p-step(theta)*cos(beta)
                p[1]-=h*sin(beta)
            phi=.5*(theta+chord(i-1))
            tilt=.5*(beta+incline(i-1))
            turn=rotation((0,1,0),-phi*180/pi)
            if tilt:turn=turn@rotation((0,0,1),tilt*180/pi)
            poses[i]=(start+basis@p,basis@turn)
        out=[poses[i] for i in [*range(1,n),0]]
        if feed.get('swivel'):
            out.append((start+span,basis@rotation((0,1,0),-chord(n-1)*180/pi)))
        return out
    transition=at(j+1)-alpha/free
    pt=arc(at(j+1))-step(transition+t*(delta-transition))
    solution=[]
    for i in [*range(1,n),0]:
        if i<=j:
            p=pt+(i-j)*step(delta)
            phi=delta if i<j else at(j)+t*(delta-at(j))
        else:
            phi=at(i)
            p=arc(phi)
        point=start+basis@p
        matrix=basis@rotation((0,1,0),-phi*180/pi)
        solution.append((point,matrix))
    return solution
