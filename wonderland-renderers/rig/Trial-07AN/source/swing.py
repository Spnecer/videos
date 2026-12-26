"""Secondary motion derived from animated anchor accelerations.

The two cascades share the same tuning. Sample the posed skull in world
space, express gravity and acceleration in its local frame, then integrate
two linked damped rotational responses. The saved pose keys work offline.
"""
import numpy as np
from axes import rotation

def matrices(joints,poses,anchor='Hair'):
    # Evaluate just the ancestors of the attachment, including the root.
    n=len(poses)
    frame=np.broadcast_to(np.eye(3),(n,3,3)).copy()
    shift=np.array([p.get('shift',[0.,0.,0.]) for p in poses])
    hierarchy=[]
    k=anchor
    while k:
        hierarchy.append(k)
        k=joints[k][0]
    for key in reversed(hierarchy):
        axis=np.eye(3) if key=='Hair' else np.diag([-1.,1.,-1.])
        head=np.array(joints[key][1])
        if key.startswith('Ear.'):
            axis=ear_axes(joints,key)[0]
        q=np.array([list(p.get(key,[]))+[0.]*(3-len(p.get(key,[]))) for p in poses])
        shift+=frame@head
        for direction,deg in zip(axis,q.T):
            if np.max(abs(deg))<1.e-7:continue
            local=np.array([rotation(direction,r) for r in deg])
            frame=frame@local
        shift-=frame@head
    return frame,shift

def integrate(stimulus,omega,drag,coupling):
    state=np.zeros(3);rate=np.zeros(3)
    lower=state.copy();drift=rate.copy()
    mid=[];ends=[]
    prev=np.zeros(3)
    # Eight small steps per frame keep the system stable at 24 fps.
    dt=1./192.
    for target in stimulus:
        for i in range(1,9):
            goal=prev+(target-prev)*(i/8.)
            rate+=dt*(omega**2*(goal-state)-2.*omega*drag*rate)
            state+=dt*rate
            lag=.47*goal+coupling*(state-goal)-.023*rate
            w=omega*.727
            drift+=dt*(w*w*(lag-lower)-1.12*w*drift)
            lower+=dt*drift
        mid.append(state.copy());ends.append(lower.copy())
        prev=target
    return np.array(mid),np.array(ends)

def ear_axes(joints,key):
    s=1. if key.endswith('.L') else -1.
    up=np.asarray(joints[key][2])-joints[key][1]
    up=up/np.linalg.norm(up)
    across=np.array([up[2],0.,-up[0]])
    across/=np.linalg.norm(across)
    return np.array([s*np.cross(up,across),across,s*up]),up

def ear_tips(joints,poses):
    # The upper ear trails the head because its pivot moves and turns.
    # Compute the change in gravitational torque about the neutral axis.
    # Include the tangential acceleration at the centre of the pinna tip.
    n=len(poses)
    result=[{} for _ in poses]
    u=np.minimum(np.arange(n),np.arange(n)[::-1])
    v=np.clip(u/8.,0.,1.);taper=v*v*(3.-2.*v)
    def rate(x):return np.gradient(x,axis=0)*24.
    for suffix in ('.L','.R'):
        key='Ear'+suffix
        frame,shift=matrices(joints,poses,key)
        axes,up=ear_axes(joints,key)
        pivot=np.asarray(joints[key][2])
        centre=frame@(pivot+up*30.)+shift
        accel=rate(rate(centre))*.00175
        padded=np.pad(accel,((2,2),(0,0)),mode='edge')
        accel=sum(a*padded[i:i+n] for i,a in enumerate((.1,.2,.4,.2,.1)))
        gravity=np.array([0.,0.,-9.81])
        specific=np.einsum('nji,nj->ni',frame,gravity-accel)-gravity
        torque=np.cross(up,specific)@axes.T
        angles=np.array([p.get(key,[0.,0.,0.]) for p in poses])
        stimulus=torque*np.array([1.51,1.39,0.])-.061*rate(angles)
        stimulus=18.*np.tanh(stimulus/18.)
        response,_=integrate(stimulus,17.92,.414,0.)
        for i,q in enumerate(result):
            q['EarTip'+suffix]=np.round(np.clip(response[i],-21,21)*taper[i],5).tolist()
    return result

def curves(joints,poses):
    if 'EarTip.L' in joints:return ear_tips(joints,poses)
    frame,shift=matrices(joints,poses)
    n=len(poses)
    result=[{} for _ in range(n)]
    def grad(x):return np.gradient(x,axis=0)*24
    # Match the first and last neutral frame even for an abrupt actor stop.
    u=np.minimum(np.arange(n),np.arange(n)[::-1])
    v=np.clip(u/8.,0.,1.)
    taper=v*v*(3.-2.*v)
    for s,k in ((1.,'.L'),(-1.,'.R')):
        arm=np.asarray(joints['Curl'+k][1])
        p=frame@arm+shift
        accel=grad(grad(p))*.00175
        accel=np.pad(accel,((2,2),(0,0)),mode='edge')
        accel=sum(a*accel[i:i+n] for i,a in enumerate((.1,.2,.4,.2,.1)))
        fall=np.array([0.,0.,-9.81])-accel
        local=np.einsum('nji,nj->ni',frame,fall)
        twist=np.unwrap(np.arctan2(frame[:,1,0],frame[:,0,0]))
        forcing=np.column_stack([.284*np.degrees(np.arctan2(local[:,1],-local[:,2])),
             s*.38*np.degrees(np.arctan2(local[:,0],-local[:,2])),
             -s*.061*np.degrees(grad(twist))])
        forcing=14.*np.tanh(forcing/14.)
        a,b=integrate(forcing,15.2,.613,1.98)
        for i,q in enumerate(result):
            q['Curl'+k]=np.round(np.clip(a[i],-16.5,16.5)*taper[i],5).tolist()
            q['CurlTip'+k]=np.round(np.clip(b[i],-24.,24.)*taper[i],5).tolist()
    return result

def add(joints,poses):
    if 'Curl.L' not in joints and 'EarTip.L' not in joints:return
    for p,r in zip(poses,curves(joints,poses)):p.update(r)

_saved={}
def sample(actor,which,t,duration,source):
    j=actor.actor.spec
    key=(which,id(j),duration)
    n=int(duration*24)
    if key not in _saved:
        frames=[source(actor,which,i/n,True) for i in range(n+1)]
        _saved[key]=curves(j,frames)
    i=min(n-1,max(0,int(n*t)))
    u=n*t-i
    samples=_saved[key]
    if abs(u)<1e-8:return samples[i]
    if abs(u-1)<1e-8:return samples[i+1]
    return {k:((1.-u)*np.array(v)+u*np.array(samples[i+1][k])).tolist() for k,v in samples[i].items()}
