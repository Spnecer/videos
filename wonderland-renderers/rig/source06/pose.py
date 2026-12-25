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
    'curiosity':('A second glance',6)
}
def ease(t):return .5-.5*cos(pi*min(1,max(0,t)))
def arc(t,up=.26,down=.74):return ease(t/up)*ease((1-t)/(1-down))
def body_action(p,which,t):
    out={}
    a=p.actor
    r=p.rabbit
    wave=sin(t*tau)
    envelope=arc(t)
    def hand(l,g):
        for i,k in enumerate(['Thumb','Index','Middle','Ring','Little']):
            out[k+l]=[(36+i*6)*g]
            if not r:
                if i:out[k+'Mid'+l]=[73*g]
                out[k+'Tip'+l]=[37*g]
    for s,l in ((1,'.L'),(-1,'.R')):
        if which=='turn':
            out['Radius'+l]=[78*wave]
        if which=='reach':
            e=arc(t,.425,.56)
            out['Forearm'+l]=[114*e]
            out['UpperArm'+l]=[-15*e,6*e,-9*e]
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
            out['Thigh'+l]=[0,7*e,0]
            out['Spine']=[11*e]
            out['Chest']=[12*e]
            out['Neck']=[9*e];out['Head']=[6*e]
            out['UpperArm'+l]=[-12*e,-27*e,0]
            out['Forearm'+l]=[14*e]
            hand(l,e*.28)
        if which=='watch':
            e=envelope
            out['Head']=[(19 if r else 9)*e,4*e,(14 if r else 29)*e]
            out['Chest']=[1*e,0,7*e]
            out['UpperArm'+l]=([4*e,23*e,31*e] if s==1 and r else [-11*e,-3*e,3*e])
            out['Forearm'+l]=[(88 if s==1 and r else 8)*e]
            if s==1 and r:hand(l,.52*e)
            out['Radius'+l]=[(17 if s==1 else 2)*e]
        if which=='portrait':
            e=arc(t,.39,.61)
            breath=sin(t*tau*2.5)*e
            from stance import fit
            from portraits import figure
            fit(out,p.actor.spec,l,e,r)
            if s==1:figure(out,r,e,breath)
            hand(l,(.84 if r else .26)*e)
            if r and s==1:
                for finger,amount in zip(['Little','Ring','Middle','Index','Thumb'],[54.1,56.9,61.1,58.3,36.4]):
                    out[finger+l]=[amount*e]
        if which=='guard':
            e=arc(t,.22,.78);punch=e*(.5+.5*cos(tau*(t-(.38 if s==-1 else .62))*2))**3
            out['Chest']=[3*e,0,-12*sin(tau*t*2)*e]
            out['Head']=[3*e,0,10*sin(tau*t*2)*e]
            out['UpperArm'+l]=[(-32 if r else -13)*e,24*e+61*punch,(-24 if r else -6)*e]
            out['Clavicle'+l]=[5*e,10*punch]
            out['Forearm'+l]=[108*e-97*punch]
            out['Radius'+l]=[-63*punch]
            hand(l,e)
        if which=='balance':
            # Transfer weight to the right foot before the left foot leaves the floor.
            e=arc(t,.37,.63)
            w=arc(t,.19,.81)
            lean=3.62*w if not r else 8.44*w
            out['Pelvis']=[0,-lean,0]
            out['shift']=[-28*w if not r else -30*w,0,-.91*w if not r else -2.05*w]
            out['Chest']=[3*e,lean*.71,12*e];out['Head']=[-8*e,6*e,18*e]
            out['UpperArm'+l]=[39*e,15*e,17*e]
            out['Forearm'+l]=[12*e];out['Hand'+l]=[-14*e]
            if s==1:
                out['Thigh.L']=[12*e,34*e,13*e]
                out['Shin.L']=[67*e]
                out['Foot.L']=[-25*e]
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
            out['Coattail'+l]=[e*(14 if which in ('bow','balance','guard') else 6)+s*6*k,4*e+s*2*k]
        else:
            out['Skirt'+l]=[(7 if which=='bow' else 0)*e+s*2.7*k,2.4*e-s*1.1*k]
            if 'Hair' in p.actor.spec:out['Hair']=[(2.3 if which=='bow' else 0)*e+.55*k,.36*k,-.8*k]
    if which=='portrait':
        e=arc(t,.39,.61)
        if p.rabbit:
            from portraits import RABBIT
            for ear in ('Ear.R','Ear.L'):out[ear]=[a*e for a in RABBIT[ear]]
            if 'Watch' in p.actor.spec:out['Watch']=[1.57*k,-1.7*k,-34*e]
            out['Coattail.L']=[4.5*e,1.02*e]
            out['Coattail.R']=[3.78*e,1.02*e]
        else:
            out['Skirt.L']=[-2.61*e,.16*e]
            out['Skirt.R']=[-2.61*e,2.38*e]
    return out

def expression(p,which,t):
    # Gaze leads the head. Lids follow the orbit, independent of eyeball roll.
    def blink(t0,duration):
        v=(t-t0)*CLIPS[which][1]
        return ease(v/(.37*duration))*ease((duration-v)/(.47*duration))
    r=p.rabbit
    out={}
    if which not in ('curiosity','portrait','greeting','watch'):return out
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
            out['UpperArm'+l]=[(-6 if r else -3.2)*start,-11.7*start,-31.8*start]
            out['Forearm'+l]=[11.8*start]
            if r:out['Ear'+l]=[s*(-11*left+18*right)+7*start,6*right+16*left,s*9*b]
            else:out['Brow'+l]=[1.2*left+right*(3.46 if s==1 else 2.19)-1.69*blinkval]
        if not r:out['Jaw']=[3.04*b+.3*start]
    else:
        blinkval=blink(.225,.318)+blink(.695,.357)
    for l in ['.L','.R']:
        out['UpperLid'+l]=[(61.22 if r else 47.15)*blinkval]
        out['LowerLid'+l]=[(36.76 if r else 19.61)*blinkval]
    return out

def get_pose(p,which,t,follow=True):
    out=body_action(p,which,t)
    if follow:out.update(secondary(p,which,t))
    out.update(expression(p,which,t))
    return out
