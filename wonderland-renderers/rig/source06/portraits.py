"""Shared joint-space portrait targets. Positions are inherited from the leg solver.

These are channel angles in degrees at the end of the move. The same rest
model and axes are used in each pose, including when limbs pass the clothing.
"""
ALICE={
    'Spine':[-1.79,4.52,6.84],
    'Chest':[-2.81,-3.78,-.02],
    'Neck':[1.47,-1.13,1.42],
    'Head':[-1.28,-2.14,-5.11],
    'Eye.R':[2.78,-5.56],
    'Eye.L':[-2.78,-5.56],
    'Clavicle.R':[4.88,12.76],
    'UpperArm.R':[-42.21,-42.65,-82.49],
    'Forearm.R':[36.62],
    'Radius.R':[16.46],
    'Hand.R':[-34.71,11.84],
    'Clavicle.L':[4.04,18.16],
    'UpperArm.L':[-34.66,-43,-83],
    'Forearm.L':[37.46],
    'Radius.L':[22.87],
    'Hand.L':[6.79,-12.23],
}
RABBIT={
    'Spine':[-.54,-3.63,-1.32],
    'Chest':[-1.73,-1.22,-2.79],
    'Neck':[2.15,-3.56,1.98],
    'Head':[-15.77,-3.46,4.55],
    'Eye.R':[-16.1,-4.2],
    'Eye.L':[16.1,-4.2],
    'Clavicle.R':[-10,-8.42],
    'UpperArm.R':[6.3,-38.57,-114],
    'Forearm.R':[49.28],
    'Radius.R':[-62.09],
    'Hand.R':[-29.7,4.17],
    'Clavicle.L':[5.79,-4.28],
    'UpperArm.L':[-33.87,51.68,16.46],
    'Forearm.L':[89.28],
    'Radius.L':[-52.37],
    'Hand.L':[46.91,-13.64],
    'Ear.R':[40.72,-6.10,-6.21],
    'Ear.L':[-12.78,19.34,-62.12],
}
def figure(out,r,e,breath):
    for k,target in (RABBIT if r else ALICE).items():
        out[k]=[value*e for value in target]
    out['Chest'][0]-=.42*breath
    out['Head'][0]+=1.3*breath
    clear=4*e*(1-e)
    if r:
        out['UpperArm.R'][0]+=21.4*clear
    else:
        out['UpperArm.L'][0]+=33.2*clear
        out['UpperArm.R'][0]+=(29.56+24*e)*clear
        out['Clavicle.R'][1]-=14.75*e*clear
        out['Forearm.R'][0]-=19.16*e*clear
        # Rearward arc clears the outer folds before bringing the fingers in.
        out['UpperArm.R'][1]-=min(43.+out['UpperArm.R'][1],42.1*e*clear)
        out['Hand.R'][0]+=20*clear
