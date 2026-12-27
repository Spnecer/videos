"""Manual shoulder range, raw Humerus triangle soups against the study 09 socket.

Run: python check_socket.py <folder containing frames.json and bones.json>
Optionally use --out <new JSON> and --allowance <mm>. Python 3 and NumPy.
Mesh coordinates and signed axes use design [x,forward,up]. No world pose needed.
"""
import argparse,hashlib,json,math,os
from pathlib import Path
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np

INNER,OUTER,HALF,START,END,STAY=10.46,13.10,math.radians(13.),12.8,20.37,1.
rad,deg=math.radians,math.degrees

def length(x):return np.sqrt(np.einsum('...j,...j->...',x,x))
def unit(x):return np.asarray(x)/length(np.asarray(x))
def rotation(k,t):
    x,y,z=k
    W=np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
    return np.eye(3)+np.sin(t)*W+(1-np.cos(t))*(W@W)

def stationary(a,b,lo,hi):
    # All endpoints and extrema of a cos(q)+b sin(q) on this interval.
    x=math.atan2(b,a)
    return [lo,hi]+[x+i*math.pi for i in range(math.ceil((lo-x)/math.pi),math.floor((hi-x)/math.pi)+1)]

def tilt(n,roll_reference,axes,limits):
    e,h,k=axes
    assert max(abs(e@h),abs(h@k),abs(e@k))<1e-10
    sign=float(np.cross(h,roll_reference)@e)
    assert abs(abs(sign)-1)<1e-10
    # n dot Rot(e,L) Rot(h,P) r = (A cos L + B sin L) cos P + C sin P.
    # Roll leaves r unchanged, including on the side where r = -k.
    a,b,c=n@roll_reference,n@np.cross(e,roll_reference),sign*(n@e)
    trials=[]
    for lift in stationary(a,b,*limits[0]):
        f=a*math.cos(lift)+b*math.sin(lift)
        for reach in stationary(f,c,*limits[1]):
            u=rotation(e,lift)@rotation(h,reach)@roll_reference
            value=f*math.cos(reach)+c*math.sin(reach)
            assert abs(value-n@u)<1e-10
            trials.append((value,lift,reach))
    value,lift,reach=min(trials)
    return math.acos(np.clip(value,-1,1)),lift,reach

def witness(P,n,axes,limits,lift,reach):
    # A realizable mesh-vertex upper bound. Optimal signed roll for the chosen Lift and Reach.
    e,h,k=axes
    v=rotation(h,-reach)@rotation(e,-lift)@n
    x=P@v-(P@k)*(k@v)
    y=P@np.cross(v,k)
    lo,hi=limits[2]
    choices=np.stack([np.clip(np.arctan2(y,x),lo,hi),np.full(len(P),lo),np.full(len(P),hi)])
    toward=x*np.cos(choices)+y*np.sin(choices)
    r=choices[toward.argmax(0),np.arange(len(P))]
    axial=toward.max(0)+(P@k)*(k@v)
    radius=length(P)
    radial=np.sqrt(np.maximum(0.,radius**2-axial**2))
    t=np.maximum(0.,np.arctan2(radial,axial)-HALF)
    near=np.clip(radius*np.cos(t),INNER,OUTER)
    cap=np.hypot(radius-near,2*np.sqrt(radius*near)*np.sin(.5*t))
    brace=np.hypot(axial-np.clip(axial,START,END),np.maximum(0.,radial-STAY))
    def row(dist):
        i=int(dist.argmin())
        w=rotation(e,lift)@rotation(h,reach)@rotation(k,r[i])@P[i]
        assert abs(n@w-axial[i])<1e-8
        return dict(mm=float(dist[i]),vertex=i,anglesDeg=[deg(lift),deg(reach),deg(r[i])],
                    axialMM=float(axial[i]),radialMM=float(radial[i]),bindRelativeMM=P[i].tolist())
    return {'cap':row(cap),'stay':row(brace)}

def bound(P,T,r,alpha,inner,theta,allowance,upper,radial):
    # At ANY pose tilt the normal n by psi towards the moved proximal axis
    # r, stopping at that axis if reached. Call this unit direction w.
    # Then angle(w,r) <= alpha-psi, and angle(w,n) <= psi.
    # Project cap/stay vertices onto w. Every projection is at least
    # inner*cos(theta+psi), including all convex combinations of vertices.
    # For each arm vertex, its polar angle beta about r cannot change.
    # Its projection is at most R*cos(max(0,beta-alpha+psi)).
    # Use ONE direction per triangle, so the bound includes every interior point.
    R=length(P)
    beta=np.arccos(np.clip((P@r)/R,-1.,1.))
    psiMax=min(alpha,np.pi/2-theta)
    # A sphere around the joint bounds each arm triangle independently
    # of rotation. The radial bound needs the actual shell's least radius,
    # including triangle interiors, not just vertices or a convex hull.
    floors=np.maximum(0.,radial-np.max(R[T],axis=1)-1.e-7)
    counts=[]
    for slices in (24,192,1536):
        ids=np.flatnonzero(floors<=upper+.00001)
        if slices>24 and len(ids)>1000:break
        indices,inv=np.unique(T[ids].ravel(),return_inverse=True)
        inv=inv.reshape(-1,3)
        a=R[indices];b=beta[indices]-alpha-1.e-10
        g=floors[ids]
        for psi in np.linspace(0.,psiMax,slices+1):
            d=inner*math.cos(theta+psi)-a*np.cos(np.maximum(0.,b+psi))
            g=np.maximum(g,d[inv].min(axis=1)-1.e-8)
        floors[ids]=g
        counts.append([len(ids),float(floors.min())])
    i=int(floors.argmin());floor=float(floors[i])
    return dict(boundMM=floor,reservedMM=floor-allowance,limitingTriangle=i,
                vertices=T[i].tolist(),projectionStages=counts)

def face_sample(P,T,n,axes,limits,lift,reach,result,key):
    # A true point on the critical face gives an upper bound on the gap.
    bary=np.array([[i,j,128-i-j] for i in range(129) for j in range(129-i)])/128
    q=witness(bary@P[result['vertices']],n,axes,limits,lift,reach)[key]
    q['barycentric']=bary[q.pop('vertex')].tolist()
    q['triangle']=result['limitingTriangle']
    result['faceWitness']=q
    assert q['mm']>=result['boundMM']

def run(folder,allowance):
    fp=folder/'frames.json';bp=folder/'bones.json'
    schema=json.loads(fp.read_bytes());bones=json.loads(bp.read_bytes())
    report=dict(method='Radial and tangential bounds on the actual Humerus triangles versus the socket and stay',
          allowanceMM=allowance,shapeMM=dict(inner=INNER,outer=OUTER,angleDeg=13,stayStart=START,stayEnd=END,stayRadius=STAY),
          sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (fp,bp)})
    for s,mirror in (('.R',1),('.L',-1)):
        j='UpperArm'+s
        controls=schema['controls'][j]
        assert [x[0] for x in controls]==['Lift','Reach','Roll']
        schema_parent,S,E=schema['joints'][j]
        assert schema_parent=='Scapula'+s
        axes=np.asarray([unit(x[1]) for x in controls])
        limits=np.deg2rad([x[2:] for x in controls])
        r=axes[2]*np.sign(axes[2]@(np.array(S)-E))
        n=unit([15.9538*mirror,-11.9256,4.2643])
        alpha,lift,reach=tilt(n,r,axes,limits)
        m=next(x for x in bones if x['name']=='Humerus'+s)
        assert m['joint']==j
        P=(np.array(m['points'])-S)*schema['unitMM'];T=np.array(m['faces'],dtype=int)
        assert np.isfinite(P).all() and length(P).min()>1 and T.min()>=0 and T.max()<len(P)
        w=witness(P,n,axes,limits,lift,reach)
        report[s]=dict(vertices=len(P),faces=len(T),limitsDeg=[x[2:] for x in controls],normal=n.tolist(),proximal=r.tolist(),
                maxPolarDeg=deg(alpha),maxPolarAt=[deg(lift),deg(reach)],witness=w,
                rawArmSha256=hashlib.sha256(json.dumps(m,separators=(',',':')).encode('utf8')).hexdigest())
        from check_mounts import closest
        blade=next(x for x in bones if x['name']=='Scapula'+s)
        points=(np.asarray(blade['points'])-S)*schema['unitMM']
        faces=np.asarray(blade['faces'],dtype=int)
        rho,pt,normal,face,winding=closest(points[faces],np.zeros(3))
        assert 10.36<rho<10.47 and abs(winding)<.001
        report[s]['nearestBladeRadiusMM']=rho
        report[s]['nearestBladeFace']=int(face)
        for key,inner,theta in [('cap',INNER,HALF),('stay',math.hypot(START,STAY),math.atan2(STAY,START))]:
            section=bound(P,T,r,alpha,inner,theta,allowance,w[key]['mm'],min(rho,inner) if key=='cap' else 0.)
            face_sample(P,T,n,axes,limits,lift,reach,section,key)
            assert section['boundMM']<=w[key]['mm']
            report[s][key]=section
    report['minReservedMM']=min(report[s][part]['reservedMM'] for s in ('.L','.R') for part in ('cap','stay'))
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--allowance',type=float,default=.030)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if not math.isfinite(args.allowance) or args.allowance<0:parser.error('Invalid allowance')
    result=run(args.folder,args.allowance)
    if args.out:
        with args.out.open('x',encoding='utf8') as stream:json.dump(result,stream,indent=2,allow_nan=False)
    for s in ('.R','.L'):
        q=result[s]
        print(s,'axis',q['maxPolarDeg'],q['maxPolarAt'])
        for key in ('cap','stay'):
            p=q[key];w=q['witness'][key]
            best=min((w,p['faceWitness']),key=lambda t:t['mm'])
            print(key,'lower',round(p['boundMM'],7),'reserved',round(p['reservedMM'],7),'witness',round(best['mm'],7),best['anglesDeg'])
    if result['minReservedMM']<=.075:raise SystemExit('0.075 mm target not certified')
