"""Conservative continuous triangle test, humerus vs own clavicle.
Usage: python -B check_reach.py <09B folder> --law 130,.7 --target .22 --output local.json
Use --estimate only for a 09A triangular shaft with the proposed crown.
This check needs Python and NumPy.
"""
import argparse
from pathlib import Path
import math,sys,os,json
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import numpy as np
def norm(x):return np.sqrt(np.einsum('...i,...i->...',x,x))
def unit(x):return np.asarray(x)/norm(np.asarray(x))
def read(src):
 st=json.loads((src/'frames.json').read_bytes())
 text=(src/'bones.json').read_text(encoding='utf8')
 decoder=json.JSONDecoder();j=text.index('[')+1;out={}
 needed={k+s for k in ('Humerus','Clavicle') for s in ('.L','.R')}
 while needed:
    while text[j] in ' \t\r\n,':j+=1
    r,j=decoder.raw_decode(text,j)
    k=r['name']
    if k in needed:
        out[k]=(np.array(r['points'])*st['unitMM'],np.array(r['faces'],dtype=int))
        needed.remove(k)
    del r
 return st,out
def rot2(v,theta):
 c,s=np.cos(np.deg2rad(theta)),np.sin(np.deg2rad(theta));x,y=v
 return np.array([c*x+s*y,c*y-s*x])
class Shoulder:
 def __init__(self,data,side):
    st,meshes=data
    arm='UpperArm'+side;scap='Scapula'+side
    m=np.array([1. if side=='.R' else -1.,1.,1.])
    V,F=meshes['Humerus'+side];C,K=meshes['Clavicle'+side]
    self.side=side
    self.S=np.array(st['joints'][arm][1])[[0,2,1]]*m*st['unitMM']
    self.B=np.array(st['joints'][scap][1])[[0,2,1]]*m*st['unitMM']
    self.P=V[:,[0,2,1]]*m-self.S;self.F=F
    self.C=C[:,[0,2,1]]*m;self.K=K
    self.X=self.C[K]
    k=st['controls'][arm][2][1]
    self.D=unit(np.array(k)[[0,2,1]]*m)*(-m[0])
    self.t=self.P@self.D
    self.rho=norm(self.P-self.t[:,None]*self.D)
    self.md=norm(self.C-self.B).max()+norm(self.S-self.B)
 def S_at(self,s):
    return self.B+np.r_[rot2((self.S-self.B)[:2],s),self.S[2]-self.B[2]]
 def sample(self,s,reach):
    v=self.X-self.S_at(s)
    n=v.mean(axis=1)[:,:2]
    n=n/norm(n)[:,None]
    p=np.einsum('ijk,ik->ij',v[:,:,:2],n)
    beta=np.deg2rad(reach-90.)
    g=p*np.cos(beta)-v[:,:,2]*np.sin(beta)
    t=p*np.sin(beta)+v[:,:,2]*np.cos(beta)
    i,j=np.unravel_index(g.argmin(),g.shape)
    low=rot2(-self.D[:2],s+21.5)
    gl=(v[:,:,:2]@low).min()
    return float(g[i,j]),float(t[i,j]),int(i),int(self.K[i,j]),self.C[self.K[i,j]],gl
D2R=math.pi/180.
SLACK=.0004
DELTA=np.array([-40,-30,-24,-20,-16,-13,-10,-8,-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6,8,10,12,15,20,25,30,35,40,45,49],float)
SA=np.sin(DELTA*D2R)
CA=np.cos(DELTA*D2R)

def verify_frame(data,A):
 st=data[0]; side=A.side
 arm='UpperArm'+side;scap='Scapula'+side
 assert st['joints'][arm][0]==scap and st['joints'][scap][0]=='Clavicle'+side
 lift,reach,roll=st['controls'][arm]; turn,=st['controls'][scap]
 for control,name,limits in [(lift,'Lift',[-43,86]),(reach,'Reach',[-43,130]),(roll,'Roll',[-83,82]),(turn,'Upward rotation',[-8,36])]:
    assert control[0]==name and control[-2:]==limits
 # After Y-up conversion and L -> R reflection these are axial vectors.
 m=np.array([1. if side=='.R' else -1.,1.,1.])
 def axial(control):return unit(np.array(control[1])[[0,2,1]]*m*(-m[0]))
 for ctl in (turn,lift):
    assert norm(axial(ctl)-[0.,0.,-1.])<1.e-10
 assert norm(np.cross(axial(reach),A.D)-[0.,0.,1.])<1.e-10 and abs(axial(reach)@A.D)<1.e-10
 assert norm(A.D-axial(roll))<1.e-10
 assert abs(A.S[2])<1.e-9 and abs(A.D[2])<1.e-9

def support(t,rho):
 # With a unit projection normal w and q the arm axis, the point
 # t*q + rho*e (where e perpendicular to q has arbitrary roll)
 # projects at most t*y + rho*sqrt(1-y*y), y=q.w <= -sin(delta).
 t=np.atleast_1d(t)[:,None];rho=np.atleast_1d(rho)[:,None]
 l=np.hypot(t,rho)
 y=np.minimum(-SA[None,:],np.divide(t,l,out=np.zeros_like(t),where=l!=0))
 return (t*y+rho*np.sqrt(np.maximum(0.,1.-y*y))).max(0)

def groups(A,estimate):
 # Triangle centers assign bins ONLY. Every vertex of every triangle
 # is included, even on a triangle spanning multiple axial bins.
 t=A.t[A.F]
 keep=t.min(1)<=A.md+2.
 # For prediction, any old shaft triangle on or above t=11.9296
 # retained in full, even though the cone removes some of it.
 if estimate:keep &= t.max(1)>=11.9296
 bins=np.floor(t.mean(1)/3.)
 out={};ranges={}
 for k in sorted(set(bins[keep])):
    ids=np.unique(A.F[keep & (bins==k)])
    out[str(int(3*k))]=support(A.t[ids],A.rho[ids])
    ranges[str(int(3*k))]=[float(A.t[ids].min()),float(A.t[ids].max())]
 if estimate:
    # Full bounding sphere, then a cylinder enclosing the filleted throat.
    # The clipped 09A triangular shaft is only a prediction of 09B mesh.
    out['sphere']=np.full(len(DELTA),10.20)
    out['throat']=support([8.0556,11.9298],[6.257,6.257])
    ranges.update(sphere=[-10.2,10.2],throat=[8.0556,11.9298])
 return list(out),np.array(list(out.values())),ranges

def prep(A,names,G,ranges):
 Z=A.X[:,:,2]
 P=A.X[:,:,:2]
 XY=P.mean(axis=1)
 K=np.arange(-3,47,3.)
 # For low reach, axis projects nonpositively on any n=-D rotated
 # by s_mid + k as long as |Lift - k + (s-s_mid)| <= 90 degrees.
 # No delta tilt is needed here. All roll angles still included.
 G0=G[:,DELTA==0].max()
 W=norm((A.S-A.B)[:2])
 def cell(a,b,intercept,slope):
    s=.5*(a+b)
    cap=min(130.,intercept-slope*a)
    beta=cap-90.
    S=A.S_at(s)[:2]
    shift=2.*W*math.sin(D2R*(b-a)/4)
    assert b-a<=1.01 and 5.<=beta<=40.
    low_n=rot2(-A.D[:2],s+K)
    low_P=(A.C[:,:2]-S)@low_n
    low_values=low_P.min(axis=0)-G0
    j=int(np.argmax(low_values))
    low={'mm':float(low_values[j])-shift-SLACK,'k':float(K[j]),'s':[a,b],'vertex':int(np.argmin(low_P[:,j]))}
    if low['mm']<.74:
        # A long distal group cannot meet a near-pivot obstacle,
        # even where its large roll radius weakens the plane bound.
        eligible=low_P[:,j][A.K].min(1) < G0+1.
        tri=A.K[eligible]
        best=low_P[tri].min(1).max(1)
        radii=norm(A.C-A.S_at(s))[tri].max(1)
        t0=np.array([ranges[name][0] for name in names])
        gap=np.maximum(best[:,None]-G[:,DELTA==0].T,t0-radii[:,None])
        row,col=np.unravel_index(gap.argmin(),gap.shape)
        low={'mm':min(1.,float(gap[row,col]))-shift-SLACK,'s':[a,b],
             'group':names[col],'triangle':int(np.where(eligible)[0][row])}
    # R>=90. q=(sin(R-90)*m, cos(R-90)), m arbitrary horizontal unit.
    # For each obstacle triangle pick horizontal unit n, then plane
    # w=(cos(phi)*n,-sin(phi)), phi=beta+delta. At |phi|<=90 and
    # 0<=R-90<=beta, q.w <= sin(beta-phi) = -sin(delta).
    # All R-90-phi are in [-90,90] by the chosen delta/beta grid.
    n=XY-S
    n/=norm(n)[:,None]
    p=np.einsum('ijk,ik->ij',P,n)-np.einsum('ij,j->i',n,S)[:,None]
    cb=math.cos(beta*D2R);sb=math.sin(beta*D2R)
    h=p*cb-Z*sb
    t=p*sb+Z*cb
    # Drop entire obstacle triangles ONLY if the zero-tilt plane has
    # already established >= 2.0 mm separation for every arm group.
    use=np.min(h,axis=1)<G0+2.01
    if not np.any(use):return low,{'mm':2.-shift-SLACK,'s':[a,b]}
    h=h[use]; t=t[use]
    # Per-obstacle planes, retaining all three projected vertices.
    # Combine per-obstacle minima for a cheap conservative first pass.
    projected=np.minimum.reduce([h[:,j,None]*CA-t[:,j,None]*SA for j in range(3)])
    best=(projected.min(axis=0)-G).max(axis=1)
    g=int(best.argmin())
    imin=int((projected.min(axis=0)-G[g]).argmax())
    tri=np.where(use)[0][int(projected[:,imin].argmin())]
    high={'mm':min(2.,float(best[g]))-shift-SLACK,'s':[a,b],'cap':cap,'dS':shift,'triangle':int(tri),
        'group':names[g],'t':ranges[names[g]],'tilt':float(DELTA[imin]),'remaining':int(use.sum())}
    return low,high
 return cell

def solve(A,estimate,intercept,slope,target):
 names,G,ranges=groups(A,estimate)
 cell=prep(A,names,G,ranges)
 # Adaptive cells split only around tight approaches. Use the maximum
 # allowed reach throughout each interval. Subtract worst pivot drift.
 count=0; result=[]
 def visit(a,b):
    nonlocal count
    low,high=cell(a,b,intercept,slope)
    count+=1
    if min(low['mm'],high['mm']) < target and b-a>.032:
        visit(a,(a+b)*.5);visit((a+b)*.5,b)
    else:result.append((low,high))
 for a in range(-8,36):visit(a,a+1)
 low,high=[min((x[j] for x in result),key=lambda p:p['mm']) for j in range(2)]
 return dict(side=A.side,estimate=estimate,intercept=intercept,slope=slope,cells=len(result),tests=count,
             low=low,high=high,margin=min(low['mm'],high['mm']),angles=[-8,36],
             ranges={str(k):round(min(record[1]['mm'] for record in result if k<=record[1]['s'][0]<k+4),6) for k in range(-8,36,4)})
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('folder',type=Path)
 parser.add_argument('--estimate',action='store_true',help='Use 09A retained triangular shaft plus 09B crown envelope.')
 parser.add_argument('--output',type=Path)
 parser.add_argument('--law',action='append',default=[],help='e.g. 125,.665 (repeatable), max Reach=min(130,a-b*scapula)')
 parser.add_argument('--target',type=float,default=.19,help='Refine cells below this gap, in mm.')
 parser.add_argument('--side',default='RL')
 args=parser.parse_args()
 db=read(args.folder); out=[]
 for side in args.side:
    A=Shoulder(db,'.'+side)
    verify_frame(db,A)
    for law in args.law or ['130,.7']:
        a,b=map(float,law.split(','))
        assert b>=0 and a-b*36>=95.
        rec=solve(A,args.estimate,a,b,args.target)
        out.append(rec)
        print(json.dumps(rec))
 if args.output:args.output.write_text(json.dumps(out,indent=2)+'\n')
 if min(x['margin'] for x in out)<=.12:sys.exit(1)
if __name__=='__main__':main()
