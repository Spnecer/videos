"""Count to five with an articulated palm. All angles use rest-space axes."""
from math import sin,cos,pi
def ease(t):return .5-.5*cos(pi*max(0.,min(1.,t)))
def window(t,begin,rise,hold,fall):return ease((t-begin)/rise)*ease((hold+fall-t)/fall)
def count(out,t,rabbit):
    # The tips, middle joints and palm settle at different times. The wrist
    # follows the arm up and leads on the return to rest.
    e=window(t,0,.196,.815,.185)
    fore=window(t,.023,.174,.806,.161)
    wrist=window(t,.034,.169,.797,.152)
    keys=('Clavicle.R','UpperArm.R','Forearm.R','Radius.R','Hand.R')
    values=([4.27,-.74],[27.65,9.29,65.84],[91.41],[-3.65],[-19.85,6.73]) if rabbit else (
         [6.19,-1.25],[17.42,22.11,67.21],[116.65],[-21.84],[-7.9,-13.51])
    for key,angles,v in zip(keys,values,(e,e,fore,wrist,wrist)):
        out[key]=[a*v for a in angles]
    out['Hand.R'][1]+=wrist*2.35*sin(10*pi*t-.53)
    # Start on a loose fist. Extend the index, middle, ring and little
    # fingers, then swing back the opposable thumb on the fifth beat.
    heights=[6.7,1.8,-2.16,-7.2]
    for i,k in enumerate(['Index','Middle','Ring','Little','Thumb']):
        release=.217+.101*i
        close=window(t,.031,.119,.753,.172)
        stretch=window(t,release,.066,.717+.013*i,.099)
        draw=max(0.,close-stretch)
        out[k+'.R']=[(33. if i==4 else 42.+3.7*i)*draw,
                    (8.448 if rabbit else 10.)*draw-9.08*stretch if i==4 else heights[i]*stretch]
        if i!=4:
            mid=window(t,.041,.107,release+.012,.066)
            out[k+'Mid.R']=[(39.6 if rabbit else 67.2)*mid]
        end=window(t,.049,.107,release+.026,.059)
        out[k+'Tip.R']=[(19.2 if rabbit else 32.6)*end]
    # The free arm holds its place and the watch keeps hanging.
    out['UpperArm.L']=[6.23*e if rabbit else -4.5*e,2.1*fore,-3.31*e]
    out['Forearm.L']=[8.5*e]
    follow=window(t,.076,.162,.598,.165)
    attention=window(t,.036,.129,.618,.074)
    out['Head']=[(-.8 if rabbit else 7.5)*follow,3.8*follow,-19.2*follow]
    out['Neck']=[.9*follow,1.32*follow,-4.13*follow]
    for s,l in ((1,'.L'),(-1,'.R')):
        out['Eye'+l]=[-s*9.98*attention,-3.44*attention-(7.5*follow if rabbit else 0.)]
        if rabbit:out['Ear'+l]=[s*5.26*e+3.16*follow,-7.01*e,7.36*follow]
        else:out['Brow'+l]=[2.55*follow]
    # Five syllables at slightly different amplitudes. Keep the upper
    # teeth on the cranium while the lower lip moves with the mandible.
    out['Jaw']=[sum((7.51 if rabbit else 3.23)*height*window(t,.171+.101*i,.038,.216+.101*i,.042)
                     for i,height in enumerate((.9,.76,1.,.79,.94)))]
    return out
