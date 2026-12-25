"""Clip library. Angles are expressed exclusively in joint controls.
Keep the body action independent of responses such as cloth lag and ear motion.
"""
from math import sin,cos,pi,tau,exp
import numpy as np
from axes import evaluate,axes,manifest,rotation
from mathutils import Matrix,Vector,Quaternion
import bpy
from forms import world,U,AXIS
CLIPS={
    'turn': ('Palm turn',6),
    'reach':('Bend & grasp',5),
    'greeting':('Wave',5),
    'bow':('Court bow',6),
    'watch':('Check the time',6),
    'portrait':('The invitation',8),
    'guard':('Guard & reach',5),
    'balance':('Ballet balance',6)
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
            out['Root']=[0,0,(31 if r else 21)*e]
            out['Pelvis']=[0,0,(1 if r else -3)*e]
            out['Chest']=[(-4 if r else -1.45)*e-.42*breath,0,(0 if r else -2)*e]
            out['Neck']=[(-2 if r else -1.9)*e,0,3*e]
            out['Head']=[(-9 if r else .41)*e+1.3*breath,(-3 if r else 2.8)*e,(14 if r else 11)*e]
            out['Eye'+l]=[s*(1.7 if r else 1.5)*e,(-3.1 if r else -.86)*e]
            out['Foot'+l]=[0,0,(14 if s==1 else 15)*e]
            out['Thigh'+l]=[0,0,(-9 if s==1 else -6)*e]
            if r:
                # The hocks lower the centre of mass while both soles stay flat.
                pitch=(16 if s==1 else 12)*e
                knee=29*e
                out['shift']=[0,0,-(97*(1-cos(16*e*pi/180))+99*(1-cos(13*e*pi/180))+10*sin(16*e*pi/180)+16*sin(13*e*pi/180))]
                out['Thigh'+l]=[0,pitch,0]
                out['Shin'+l]=[knee]
                out['Foot'+l]=[knee-pitch,0,(27 if s==1 else 28)*e]
                out['Clavicle'+l]=([7.7*e,-.8*e] if s==1 else [-1.5*e,-11*e])
                out['UpperArm'+l]=([-27*e,51.4*e,2.1*e] if s==1 else [1.5*e,-42*e,-108*e])
                out['Forearm'+l]=[(71 if s==1 else 65)*e]
                out['Radius'+l]=[(66 if s==1 else -36)*e]
                out['Hand'+l]=[(21 if s==1 else -10)*e,0]
                hand(l,.72*e)
            else:
                out['UpperArm'+l]=[-28*e,-37*e,-65*e]
                out['Forearm'+l]=[(27 if s==1 else 25)*e]
                out['Radius'+l]=[(24 if s==1 else -25)*e]
                hand(l,.26*e)
        if which=='guard':
            e=arc(t,.22,.78);punch=e*(.5+.5*cos(tau*(t-(.38 if s==-1 else .62))*2))**3
            out['Chest']=[3*e,0,-12*sin(tau*t*2)*e]
            out['Head']=[3*e,0,10*sin(tau*t*2)*e]
            out['UpperArm'+l]=[-32*e,24*e+61*punch,-24*e]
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
            out['Ear.L']=[-27*e,2*e,-38*e]
            out['Ear.R']=[49*e,13*e,-15*e]
            if 'Watch' in p.actor.spec:out['Watch']=[1.57*k,-1.7*k,-25*e]
            out['Coattail.L']=[4.5*e,1.02*e]
            out['Coattail.R']=[3.78*e,1.02*e]
        else:
            out['Skirt.L']=[.86*e,1.08*e]
            out['Skirt.R']=[.86*e,1.08*e]
    return out

def get_pose(p,which,t,follow=True):
    out=body_action(p,which,t)
    if follow:out.update(secondary(p,which,t))
    return out

def basis(q):
    return Matrix((q*AXIS[:,None]*AXIS[None,:]).tolist()).to_quaternion()
def animate(a,which,start=1):
    """Key the actual rotation channels, never camera-facing offsets."""
    rig=a.rig
    duration=CLIPS[which][1]
    length=24*duration
    act=bpy.data.actions.new(a.name+' • '+CLIPS[which][0])
    act.use_fake_user=True
    rig.animation_data_create()
    rig.animation_data.action=act
    act.asset_mark()
    controls=axes(a.pattern)
    previous={}
    for i in range(0,length+1,3):
        pose=get_pose(a.pattern,which,i/length)
        mats,local=evaluate(a.spec,controls,pose)
        for key in a.spec:
            pb=rig.pose.bones[key]
            rot=rig.data.bones[key].matrix_local.to_quaternion()
            q=rot.inverted()@basis(mats[key][:3,:3] if key=='Watch' else local[key])@rot
            if key in previous and previous[key].dot(q)<0:q.negate()
            pb.rotation_quaternion=q
            previous[key]=q
            pb.keyframe_insert('rotation_quaternion',frame=start+i,group=key)
            if key=='Root':
                pb.location=rot.inverted()@world(pose.get('shift',[0]*3))
                pb.keyframe_insert('location',frame=start+i,group=key)
    return act
