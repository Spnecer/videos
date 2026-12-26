"""Paired Guard and Drill. Preserve the arm path relative to the coat."""
from math import sin,cos,radians

def roll(value):
    t=min(1.,max(0.,value))
    return t*t*(3.-2.*t)

def open_guard(pose,follow=True,carrying=False):
    """Counter the shift in the shoulder centre from the two torso hinges."""
    turn=0.
    pressure=[]
    for sign,key in ((1,'.L'),(-1,'.R')):
        reach=pose['UpperArm'+key][1]
        prev=pose['Clavicle'+key]
        new=max(-14.,prev[1]-24.*roll((reach-26.)/52.))
        turn+=sign*(new-prev[1])
        pressure.append((reach,sign,(prev[1]-new)/24.))
        pose['Clavicle'+key]=[prev[0],new]
        if follow:
            pose['Revers'+key]=[20.*roll((reach-29.)/43.)]
    # Keep the watch-side guide stable during the standing exercise.
    # Footwork can share more of the turn with the lower back.
    share=.0442 if carrying else .442
    for name,gain in [('Spine',share),('Chest',1.-share),('Head',-.916)]:
        pose.setdefault(name,[0.,0.,0.])[2]+=turn*gain

    # Load the leading side progressively. At a crossover both corrections
    # and their slopes vanish. The trailing arm sets the remaining bias.
    (reach,side,load),(back,_,counter)=sorted(pressure,reverse=True)
    gate=roll((reach-back)/14.)
    if not gate or not load:return
    q=gate*load
    b=16.*gate*counter*(1.-q)
    spine,chest,head=pose['Spine'],pose['Chest'],pose['Head']
    lean=roll(spine[0]/4.)
    pitch=q*(-3.42+.26*lean+side*(-.26+.54*lean))+1.34*b
    tilt=q*(.34+1.10*lean+side*(2.66-3.52*lean-3.35*(1.-reach/85.)))+3.07*b
    bend=q*(5.31-1.18*lean)-.57*b
    bank=q*(.45-.59*lean+side*(-.98+1.81*lean))-2.69*b
    spine[0]+=pitch
    spine[1]+=tilt
    chest[0]+=bend
    chest[1]+=bank

    # Bring the new pitch and tilt back through the existing yaw angles.
    # This leaves the original gaze and the head-turn follow-through intact.
    u=radians(spine[2]+chest[2])
    v=radians(chest[2])
    head[0]-=pitch*cos(u)+tilt*sin(u)+bend*cos(v)+bank*sin(v)
    head[1]+=pitch*sin(u)-tilt*cos(u)+bend*sin(v)-bank*cos(v)
