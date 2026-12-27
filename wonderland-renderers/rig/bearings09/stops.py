"""Cross-channel stops shared by the engineering assembly and its player.

The neutral geometry of the collar moves relative to the arm whenever the
blade turns. The shoulder therefore has a travel limit driven by the blade.
"""
import math
INTERCEPT=130.
SLOPE=-.70


def shoulder_stops():
    return {'UpperArm.'+s:dict(axis=1,driver='Scapula.'+s,source=0,
            intercept=INTERCEPT,slope=SLOPE) for s in 'RL'}


def limit(moves,stop,controls,pose):
    _,_,lo,hi=controls[moves][stop['axis']]
    _,_,low,high=controls[stop['driver']][stop['source']]
    angles=pose.get(stop['driver'],[])
    v=float(angles[stop['source']]) if len(angles)>stop['source'] else 0.
    assert math.isfinite(v)
    return max(lo,min(hi,stop['intercept']+stop['slope']*max(low,min(high,v))))


def apply(stops,controls,pose):
    if not stops:return pose
    result=dict(pose)
    for k,item in stops.items():
        a=item['axis']
        if k not in pose or len(pose[k])<=a:continue
        hi=limit(k,item,controls,pose)
        vals=result[k]=list(pose[k])
        vals[a]=min(float(vals[a]),hi)
    return result


def expression(amount,stop,controls,params):
    k,i=stop['driver'],stop['source']
    _,_,lo,hi=controls[k][i]
    value=f'min({hi} deg;max({lo} deg;Motion.{params[k,i]}))'
    guard=str(stop['intercept'])+' deg - '+str(-stop['slope'])+' * '+value
    return 'min('+amount+';'+guard+')'
