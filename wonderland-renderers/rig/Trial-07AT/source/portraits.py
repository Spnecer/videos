"""Shared joint-space portrait targets. Positions are inherited from the leg solver.

These are channel angles in degrees at the end of the move. The same rest
model and axes are used in each pose, including when limbs pass the clothing.
"""
ALICE={
    'Spine':[-1.79,4.52,6.84],
    'Chest':[-2.81,-3.78,-.02],
    'Neck':[1.84,-7.26,-2.5],
    'Head':[3.23,1.38,-3.53],
    'Eye.R':[.7,-4.4],
    'Eye.L':[.7,-4.4],
    'Clavicle.R':[-2.21,22.06],
    'UpperArm.R':[-43,-40.12,-83],
    'Forearm.R':[39.6],
    'Radius.R':[18.39],
    'Hand.R':[-36.72,-5.98],
    'Clavicle.L':[4.04,18.16],
    'UpperArm.L':[-34.66,-43,-83],
    'Forearm.L':[37.46],
    'Radius.L':[21.62],
    'Hand.L':[11.51,-11.97],
}
RABBIT={
    'Spine':[-.54,-3.63,-1.32],
    'Chest':[-1.73,-1.22,-2.79],
    'Neck':[-.78,-8.92,-1.51],
    'Head':[-9.82,.20,7.13],
    'Eye.R':[-16.96,-.3],
    'Eye.L':[16.96,-.3],
    # Ease the tucked elbow past the waistcoat and fold the wrist behind the hip.
    'Clavicle.R':[-10,4.4],
    'UpperArm.R':[8.75,-41.,-113.],
    'Forearm.R':[51.],
    'Radius.R':[4.5],
    'Hand.R':[51.5,17.7],
    'Clavicle.L':[7.59,-5.96],
    'UpperArm.L':[-43,48.95,6.67],
    'Forearm.L':[91.83],
    'Radius.L':[-53.8],
    'Hand.L':[26.66,-18.66],
    'Ear.R':[38.81,-9.33,-27.1],
    'Ear.L':[-8.49,16.33,-66.43],
}
def figure(out,r,e,breath,t):
    for k,target in (RABBIT if r else ALICE).items():
        out[k]=[value*e for value in target]
    out['Chest'][0]-=.42*breath
    out['Head'][0]+=1.3*breath
    clear=4*e*(1-e)
    if r:
        out['UpperArm.R'][0]+=21.4*clear
        # Roll the tucked paw past the tail without displacing the elbow.
        def step(v):
            v=max(0.,min(1.,v))
            return v*v*(3.-2.*v)
        out['UpperArm.R'][2]-=6.*step((e-.72)/.155)*step((1.-e)/.062)
    else:
        out['UpperArm.L'][0]+=33.2*clear
        out['UpperArm.R'][0]+=(29.56+24*e)*clear
        out['Clavicle.R'][1]-=14.75*e*clear
        out['Forearm.R'][0]-=19.16*e*clear
        # Rearward arc clears the outer folds before bringing the fingers in.
        out['UpperArm.R'][1]-=min(43.+out['UpperArm.R'][1],42.1*e*clear)
        out['Hand.R'][0]+=20*clear
        # The shoulder rolls back only after the cuff has passed the skirt.
        # Counter-rotate the chest above the waist to level the top seam.
        u=max(0.,min(1.,(192*t-55.)/20.,(137.-192*t)/20.))
        w=u*u*(3.-2.*u)
        for k,delta in [('Spine',(-1.6,-3.3,0)),('Chest',(2.1,4.7,0)),
                        ('Clavicle.R',(1.1,-10)),('UpperArm.R',(1.6,0,2)),
                        ('UpperArm.L',(4.2,0,0))]:
            out[k]=[v+w*d for v,d in zip(out[k],delta)]
