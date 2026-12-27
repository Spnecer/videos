"""Clip library. Angles are expressed exclusively in joint controls.
Keep the body action independent of responses such as cloth lag and ear motion.
"""
from math import sin,cos,pi,tau,exp
import numpy as np
CLIPS={
    'turn': ('Palm turn',6),
    'reach':('Bend & grasp',5),
    'greeting':('Wave',5),
    'bow':('Court bow',6),
    'watch':('Check the time',6),
    'portrait':('The invitation',8),
    'guard':('Guard & reach',5),
    'balance':('Ballet balance',6),
    'curiosity':('A second glance',6),
    'count':('Count to five',7)
}
def ease(t):return .5-.5*cos(pi*min(1,max(0,t)))
def arc(t,up=.26,down=.74):return ease(t/up)*ease((1-t)/(1-down))
def hold_bow(out,factor):
    # The proximal joints carry the bow while the narrower middle
    # and distal joints close around its far side.
    for finger,bend,spread,mid,tip in [
        ('Little',39.7,-3.5,40.5,20.1),('Ring',36.2,-1.7,48.6,24.3),
        ('Middle',36.7,1.1,43.3,27.2),('Index',32.6,2.4,38.5,19.8),
        ('Thumb',38.4,11.7,0.,28.4)]:
        out[finger+'.L']=[bend*factor,spread*factor]
        if mid:out[finger+'Mid.L']=[mid*factor]
        out[finger+'Tip.L']=[tip*factor]
def body_action(p,which,t):
    out={}
    a=p.actor
    r=p.rabbit
    wave=sin(t*tau)
    envelope=arc(t)
    def hand(l,g):
        for i,k in enumerate(['Thumb','Index','Middle','Ring','Little']):
            out[k+l]=[(36+i*6)*g]
            if i:out[k+'Mid'+l]=[(39 if r else 73)*g]
            out[k+'Tip'+l]=[(18 if r else 37)*g]
    for s,l in ((1,'.L'),(-1,'.R')):
        if which=='turn':
            out['Radius'+l]=[78*wave]
        if which=='reach':
            e=arc(t,.425,.56)
            out['Forearm'+l]=[114*e]
            out['UpperArm'+l]=[0.,6*e,0.] if r and s==-1 else [-15*e,6*e,-9*e]
            out['Radius'+l]=[48*e]
            out['Hand'+l]=[8*e,-6*e]
            hand(l,arc(t,.54,.67))
        if which=='greeting':
            # Leave the watch hand free.
            e=envelope
            if s==-1:
                out['Clavicle'+l]=[7*e,-2*e]
                out['UpperArm'+l]=[27*e,14*e,49*e]
                out['Forearm'+l]=[93*e]
                out['Radius'+l]=[18*e]
                out['Hand'+l]=[7*e,sin(6*pi*t)*18*e]
                out['Head']=[-8*e,5*e,-13*e]
            else:out['UpperArm'+l]=[-10*e,2*e,0]
        if which=='bow':
            e=arc(t,.44,.53)
            out['Pelvis']=[7*e,0,0]
            # Rotate around the two hip sockets. Their midpoint is eight
            # units below the pelvis pivot, two units back on Alice.
            q=7*e*pi/180
            back=0. if r else 2.
            out['shift']=[0,8*sin(q)-back*(1-cos(q)),-8*(1-cos(q))-back*sin(q)]
            out['Thigh'+l]=[0,7*e,0]
            out['Spine']=[11*e]
            out['Chest']=[12*e]
            out['Neck']=[9*e];out['Head']=[6*e]
            out['UpperArm'+l]=[(-3 if r and s==-1 else -12)*e,-27*e,0]
            out['Forearm'+l]=[14*e]
            hand(l,e*.28)
        if which=='watch':
            e=envelope
            # Lead the nod from the base of the neck. The final few
            # degrees belong to the eyes so the mouth clears the silk.
            out['Head']=[(6 if r else 9)*e,4*e,(14 if r else 29)*e]
            if r:
                out['Neck']=[6*e]
                out['Eye'+l]=[0.,-7.*e]
            out['Chest']=[1*e,0,7*e]
            out['UpperArm'+l]=([4*e,23*e,31*e] if s==1 and r else [(1 if r else -11)*e,-3*e,3*e])
            out['Forearm'+l]=[(88 if s==1 and r else 8)*e]
            if s==1 and r:hold_bow(out,.837*arc(t,.136,.864))
            out['Radius'+l]=[(17 if s==1 else 2)*e]
        if which=='portrait':
            e=arc(t,.39,.61)
            breath=sin(t*tau*2.5)*e
            from stance import fit
            from portraits import figure
            fit(out,p.actor.spec,l,e,r)
            if s==1:figure(out,r,e,breath,t)
            hand(l,(.84 if r else .26)*e)
            if r and s==1:
                hold_bow(out,arc(t,.218,.782))
                # Bring the ring pad in beside the supporting little finger.
                # The watch transform stays attached to the palm.
                f=1.+192.*t
                def seat_ring(x):
                    x=min(1.,max(0.,x))
                    return x*x*(3.-2.*x)
                # Leave room for the bow while the watch turns into and out of the grip.
                away=max(0.,53.-f,f-142.)
                out['Little.L'][0]*=1.-.71*seat_ring(away)*seat_ring((abs(f-97.)-42.)/18.)
                curl=out['Ring.L'][0]
                out['Ring.L'][0]-=(.125*curl+.8*curl/(1.+curl))*seat_ring(away/9.)
                out['Ring.L'][0]+=19.9*seat_ring((f-53.)/24.)*seat_ring((142.-f)/22.)
                # Let both pads settle on the rounded upper rim while the wrist turns.
                def pulse(a,b,c,d):
                    return seat_ring((f-a)/(b-a))*seat_ring((d-f)/(d-c))
                out['Little.L'][0]-=1.08*pulse(52,53.35,116,124)+2.82*pulse(133,141,141.4,143)
                out['Ring.L'][0]+=1.94*pulse(52,54,141,143)+3.68*pulse(53,60,62,76)+3.12*pulse(123,134,136,143)
        if which=='guard':
            e=arc(t,.22,.78);punch=e*(.5+.5*cos(tau*(t-(.38 if s==-1 else .62))*2))**3
            # Keep the watch-side wrist off the brass buttons as it
            # comes across the placket, leaving a free line into the guide.
            if r and s==1:punch*=.60
            out['Chest']=[3*e,0,-12*sin(tau*t*2)*e]
            out['Head']=[3*e,0,10*sin(tau*t*2)*e]
            out['UpperArm'+l]=[(-32 if r else -13)*e,24*e+61*punch,(-24 if r else -6)*e]
            # Keep the bent right elbow outside the lining. At full reach
            # these angles coincide with the original extension.
            if r and s==-1:
                avoid=3*(e-punch)+52*punch*(1.-punch)
                out['UpperArm'+l]=[-10*e-22*punch+avoid,24*e+61*punch,-2*e-22*punch]
            out['Clavicle'+l]=[5*e,10*punch]
            out['Forearm'+l]=[108*e-97*punch]
            if r and s==1:
                out['UpperArm'+l][0]+=16*e
                out['UpperArm'+l][1]-=26*e
                out['Clavicle'+l][1]-=7*e
                out['Forearm'+l][0]-=22*e
            out['Radius'+l]=[-63*punch]
            hand(l,e)
        if which=='balance':
            # Transfer weight to the right foot before the left foot leaves the floor.
            e=arc(t,.37,.63)
            w=arc(t,.19,.81)
            lean=3.62*w if not r else 8.44*w
            out['Pelvis']=[0,-lean,0]
            # Derive the root arc from the planted ankle and the pelvis.
            # Both anchors are read from the finished neutral skeleton.
            offset=np.array(p.actor.spec['Foot.R'][1])-np.array(p.actor.spec['Pelvis'][1])
            width,height=-offset[0],-offset[2]
            q=lean*pi/180
            out['shift']=[width*(cos(q)-1)-height*sin(q),0,width*sin(q)-height*(1-cos(q))]
            out['Chest']=[3*e,lean*.71,12*e];out['Head']=[-8*e,6*e,18*e]
            out['UpperArm'+l]=[39*e,15*e,17*e]
            out['Forearm'+l]=[12*e];out['Hand'+l]=[-14*e]
            if s==1:
                out['Thigh.L']=[12*e,34*e,13*e]
                out['Shin.L']=[67*e]
                # Roll over the toe during the transfer before pointing it.
                out['Foot.L']=[e*(15-40*e) if r else -25*e+46*e*(1-e)**2]
            else:
                out['Thigh.R']=[0,0,0]
                out['Foot.R']=[0,-lean]
    return out

def secondary(p,which,t):
    e=arc(t)
    out={}
    k=sin(t*tau*2-.55)*e
    if 'Watch' in p.actor.spec:
        out['Watch']=[4.3*k,-1.7*k,6*sin(t*tau*2.5)*e]
        # Advance the sweep continuously, with a matching first and final orientation.
        out['Sweep']=[360*t]
    for s,l in ((1,'.L'),(-1,'.R')):
        if p.rabbit:
            out['Ear'+l]=[s*3.1*k+2*e,3*k-3*e,5.25*e*s]
            out['Tail']=[8*k]
            out['Panel'+l]=[s*1.12*k,.69*k,.41*k]
            out['Coattail'+l]=[e*(14 if which in ('bow','balance','guard') else 6)+s*6*k,4*e+s*2*k]
        else:
            out['Skirt'+l]=[(7 if which=='bow' else 0)*e+s*2.7*k,2.4*e-s*1.1*k]
            if which=='balance' and s==1:
                # The left panel follows the lifting thigh, then settles.
                lift=arc(t,.37,.63)
                out['Skirt.L'][0]+=5.*lift
                out['Skirt.L'][1]+=3.*lift
            if 'Hair' in p.actor.spec:out['Hair']=[(2.3 if which=='bow' else 0)*e+.55*k,.36*k,-.8*k]
    if which=='portrait':
        e=arc(t,.39,.61)
        if p.rabbit:
            from portraits import RABBIT
            for ear in ('Ear.R','Ear.L'):out[ear]=[a*e for a in RABBIT[ear]]
            if 'Watch' in p.actor.spec:out['Watch']=[1.57*k,-1.7*k,-34*e]
            out['Coattail.L']=[4.5*e,1.02*e]
            out['Coattail.R']=[4.5*e,1.58*e]
            out['Panel.R']=[-24.76*e,16.9*e,-2.83*e]
            out['Panel.L']=[-14.64*e,2.1*e,-3.36*e]
        else:
            out['Skirt.L']=[-2.61*e,.16*e]
            out['Skirt.R']=[-5.08*e,1.20*e]
    return out

def expression(p,which,t):
    # Gaze leads the head. Lids follow the orbit, independent of eyeball roll.
    def blink(t0,duration):
        v=(t-t0)*CLIPS[which][1]
        return ease(v/(.37*duration))*ease((duration-v)/(.47*duration))
    r=p.rabbit
    out={}
    if which not in ('curiosity','portrait','greeting','watch','count'):return out
    if which=='curiosity':
        start=arc(t,.19,.72)
        a=ease((t-.05)/.085)*ease((.424-t)/.10)
        b=ease((t-.41)/.067)*ease((.911-t)/.086)
        left=ease((t-.109)/.162)*ease((.474-t)/.142)
        right=ease((t-.461)/.198)*ease((.976-t)/.194)
        blinkval=blink(.121,.34)+blink(.378,.271)+blink(.713,.37)
        out['Chest']=[-1.6*start,-.45*start,5.1*right-4.1*left]
        out['Neck']=[-1.7*start,-2.61*left,4.52*right-5.31*left]
        out['Head']=[2.6*left-7.5*right,-4.76*right+5.61*left,20*right-20*left]
        for s,l in ((1,'.L'),(-1,'.R')):
            out['Eye'+l]=[s*(-13.4*a+11.22*b-7.18*right+7.61*left),5.41*b-3.1*a]
            out['UpperArm'+l]=[((0 if l=='.R' else -6) if r else -3.2)*start,-11.7*start,-31.8*start]
            out['Forearm'+l]=[11.8*start]
            if r:out['Ear'+l]=[s*(-11*left+18*right)+7*start,6*right+16*left,s*9*b]
            else:out['Brow'+l]=[1.2*left+right*(3.46 if s==1 else 2.19)-1.69*blinkval]
        out['Jaw']=[(7.23*b+1.76*a+.18*start) if r else 3.04*b+.3*start]
    else:
        blinkval=blink(.225,.318)+blink(.695,.357)
    resting=arc(t,.39,.61) if which=='portrait' else 0
    for l in ['.L','.R']:
        relax=(1-blinkval)*resting
        out['UpperLid'+l]=[(61.22 if r else 47.15)*blinkval+(4.2 if r else 7.85)*relax]
        out['LowerLid'+l]=[(36.76 if r else 19.61)*blinkval+(6.0 if r else 4.15)*relax]
        if which=='portrait' and not r:
            out['Brow'+l]=[(.77 if l=='.L' else .94)*relax]
    return out

def close_thumb(out,l):
    # Distribute a grip over the saddle and knuckle. The distal hinge
    # remains a separate control used by each independent nail socket.
    k='Thumb'+l
    if k not in out:return
    bend,opposition=(out[k]+[0.])[:2]
    out['ThumbBase'+l]=[.734*bend,opposition,.493*opposition+.096*bend]
    out[k]=[.409*bend]

def get_pose(p,which,t,follow=True):
    out=base_pose(p,which,t,follow)
    if p.rabbit and follow and 'Watch' in p.actor.spec:
        from seat import carry
        carry(out,which,t)
    if 'ThumbBase.L' in p.actor.spec:
        for l in ['.L','.R']:close_thumb(out,l)
    if follow and ('Curl.L' in p.actor.spec or 'EarTip.L' in p.actor.spec):
        from swing import sample
        out.update(sample(p,which,t,CLIPS[which][1],base_pose))
        if 'Curl.L' in out and which in ('bow','curiosity'):
            # Both cascades sweep behind the puffed sleeves when the head
            # dips. Keep the cached spring response immutable for resampling.
            def ramp(f,a,b,c,d):
                def soft(x):
                    x=min(1.,max(0.,x))
                    return x*x*(3.-2.*x)
                return soft((f-a)/(b-a))*soft((d-f)/(d-c))
            if which=='bow':
                left=right=4.*ramp(1+48*t,8,16,36,44)
            else:
                left=3.5*ramp(1+144*t,23,31,57,65)
                right=10.*ramp(1+144*t,70,81,127,139)
            for name,offset in [('Curl.L',left),('Curl.R',right)]:
                q=out[name]
                out[name]=[q[0]-offset,*q[1:]]
    return out

def base_pose(p,which,t,follow=True):
    out=body_action(p,which,t)
    if follow:out.update(secondary(p,which,t))
    out.update(expression(p,which,t))
    if which=='count':
        from gesture import count
        count(out,t,p.rabbit)
        if p.rabbit:
            grip=arc(t,.156,.844)
            hold_bow(out,.803*grip)
            out['Hand.L']=[3.78*grip,1.5*grip]
    if p.rabbit and which in ('turn','reach','greeting','bow','guard','curiosity'):
        # The watch hangs from the left paw even when the action is led
        # by the right one. Give the carrier room for the rigid case.
        roll=out.setdefault('UpperArm.L',[0.,0.,0.])
        e=arc(t,.19,.81)
        lift,forward,twist=dict(turn=(6.1,5.2,0.),reach=(15.,9.,10.4),
            greeting=(15.,3.8,0.),bow=(16.2,22.8,0.),guard=(26.1,14.4,22.64),
            curiosity=(14.8,11.8,0.))[which]
        for i,v in enumerate((lift,forward,twist)):roll[i]+=e*v
        if which=='guard' and 'Revers.L' in p.actor.spec:
            from revers import open_guard
            open_guard(out,follow,carrying=True)
    return out
