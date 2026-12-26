"""Sweep the 20 toe cords against the cast foot meshes and CAD solids.
Run with the full Alice GLB, study-04 directory and a JSON report path.
Linear skinning and a single transverse hinge per side. Distances are mm.
"""
from pathlib import Path
import numpy as np
import sys,json,time,math,hashlib
from snapshot import unpack,SW,U
from forefoot import TOES,BALL_RADII
from toe_cords import toe_cords
raw,study,dest=map(Path,sys.argv[1:4])
g,get=unpack(raw)
sfile=study/'bones.json'
rawstudy=study/'frames.json'
cad={p['name']:p for p in json.loads(sfile.read_text())}
names=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
M=1.75;K=np.array([35.,39.,14.])
def side(s):return '.L' if s>0 else '.R'
def solid(name,s=1):
 data=cad[name+side(s)]
 return np.array(data['points'])*[s,1,1],np.array(data['faces'],dtype=int)
def skin(s=1):
 key='Foot'+side(s)
 n=next(n for n in g['nodes'] if n.get('extras',{}).get('piece')==key)
 mesh=g['meshes'][n['mesh']];assert len(mesh['primitives'])==1
 prim=mesh['primitives'][0];a=prim['attributes'];p=get(a['POSITION'])@SW/U*[s,1,1]
 j=get(a['JOINTS_0']);w=get(a['WEIGHTS_0']);f=get(prim['indices']).reshape(-1,3)
 W=np.column_stack([(w*(j==names.index(b+side(s)))).sum(1) for b in ('Foot','Toes')])
 assert abs(W.sum(1)-1.).max()<.000001
 return p,f,W[:,1]
def ray(p,f,x,y):
 a,b,c=p[f].transpose(1,0,2);v=b-a;w=c-a
 det=v[:,0]*w[:,1]-v[:,1]*w[:,0];det[abs(det)<1e-10]=np.nan
 dx=x-a[:,0];dy=y-a[:,1]
 u=(dx*w[:,1]-dy*w[:,0])/det;t=(v[:,0]*dy-v[:,1]*dx)/det
 mask=(t>=-1.e-6)&(u>=-1.e-6)&(u+t<=1.+1.e-6)
 return np.sort((a[:,2]+u*v[:,2]+t*w[:,2])[mask])
def spin(a):
 c=np.cos(np.deg2rad(a));s=np.sin(np.deg2rad(a));z=np.zeros_like(c)
 return np.stack((z+1,z,z,z,c,-s,z,s,c),-1).reshape(c.shape+(3,3))
def dot(x,y):return np.einsum('...i,...i->...',x,y)
def len3(x):return np.sqrt(dot(x,x))
def dist(point,t):
 o,b,c=t.transpose(1,0,2);u=b-o;v=c-o;h=np.cross(u,v)
 n=dot(h,h);n=np.where(n<1e-16,np.nan,n)
 r=point-o
 x=dot(h,np.cross(r,v))/n;y=dot(h,np.cross(u,r))/n
 best=np.where((x>=0)&(y>=0)&(x+y<=1),dot(r,h)**2/n,np.inf)
 for q,w in ((o,u),(o,v),(b,c-b)):
  r=point-q
  r-=w*np.clip(dot(r,w)/np.maximum(1e-18,dot(w,w)),0.,1.)[:,None]
  best=np.minimum(best,dot(r,r))
 return np.sqrt(best)

def dseg(P,Q,T):
 # Signed intersection parameters for each tested segment vs corresponding triangle
 a,b,c=T.transpose(1,0,2);u=b-a;v=c-a;w=Q-P
 h=np.cross(w,v);r=np.cross(P-a,u);det=dot(u,h);d=np.where(abs(det)<1.e-13,np.nan,det)
 i=dot(P-a,h)/d;k=dot(w,r)/d;t=dot(v,r)/d
 contact=(i>=0)&(k>=0)&(i+k<=1)&(t>=0)&(t<=1)
 best=np.minimum(dist(P,T),dist(Q,T))
 for x,y in ((a,u),(c,-v),(b,c-b)):
  # Triangle vertex to line
  z=np.clip(dot(x-P,w)/dot(w,w),0.,1.)
  best=np.minimum(best,len3(P+z[:,None]*w-x))
  # Interior line against edge
  n=np.cross(w,y);e=dot(n,n);e=np.where(e<1.e-18,np.nan,e)
  i=dot(np.cross(x-P,y),n)/e;k=dot(np.cross(x-P,w),n)/e
  a2=np.where((i>0)&(i<1)&(k>0)&(k<1),abs(dot(x-P,n))/np.sqrt(e),np.inf)
  best=np.minimum(best,a2)
 return np.where(contact,0,best),np.where(contact,t,-1)
def nearestseg(P,Q,tri,cap):
 n=len(P)
 # Triangles may be dynamic or rigid
 lo=np.minimum(P,Q)-cap;hi=np.maximum(P,Q)+cap
 sel=None
 for i in (2,1,0):
  a=tri[...,i]
  mask=(a.max(-1)>=lo[:,i,None])&(a.min(-1)<=hi[:,i,None])
  sel=mask if sel is None else sel&mask
  if not sel.any():return
 j,k=np.nonzero(sel);T=tri[j,k] if tri.ndim==4 else tri[k]
 A=P[j];B=Q[j];d=B-A
 # Cull triangles outside cylinder
 C=T.mean(axis=1)
 h=np.clip(dot(C-A,d)/dot(d,d),0.,1.)
 keep=len3(C-A-h[:,None]*d)<=cap+len3(T-C[:,None]).max(1)
 if not keep.any():return
 val,t=dseg(A[keep],B[keep],T[keep])
 return j[keep],val,t

def routes(s):
 output=[]
 def end(j,p):return [j+side(s),(np.asarray(p)*[s,1,1]).round(6).tolist()]
 def link(name,region,pts,width,kind='Muscle',belly=0):
  output.append(dict(name=name+side(s),region=region,anchors=pts,r=width,kind=kind,belly=belly))
 toe_cords(link,end)
 return output
def closest(A,B,T,cap):
 n=len(A)
 best=cap;angle=None;ts=[]
 for i in range(0,n,40):
  r=slice(i,i+40)
  tris=T[r] if T.ndim==4 else T
  hit=nearestseg(A[r],B[r],tris,cap)
  if hit is None:continue
  j,d,t=hit
  u=d.argmin()
  if d[u]<best:best=float(d[u]);angle=i+j[u]
  for k in np.flatnonzero(t>=0):ts.append((i+j[k],float(t[k])))
 return best,angle,ts
def linepoint(A,B,point):
 u=B-A;v=point-A
 return len3(v-u*np.clip(dot(v,u)/dot(u,u),0.,1.)[:,None])
def gaps(A,B,C,D):
 a=B-A;b=D-C;n=np.cross(a,b)
 d=dot(n,n);d=np.where(d<1e-18,np.nan,d)
 v=C-A
 x=dot(np.cross(v,b),n)/d;y=dot(np.cross(v,a),n)/d
 exact=np.where((x>0)&(x<1)&(y>0)&(y<1),abs(dot(v,n))/np.sqrt(d),np.inf)
 return np.minimum.reduce([exact,linepoint(A,B,C),linepoint(A,B,D),linepoint(C,D,A),linepoint(C,D,B)])
def test(s,angles):
 timer_start=time.monotonic();R=spin(angles);Rt=R.transpose(0,2,1)
 rods=routes(s)
 assert len(rods)==len(set(t['name'] for t in rods))==10
 assert all(t['kind']=='Tendon' and 5<=len(t['anchors'])<=7 for t in rods)
 solids=[]
 for name,m in cad.items():
  if not name.endswith(side(s)) or m['joint'].split('.')[0] not in ('Foot','Toes'): continue
  p,f=solid(name[:-2],s)
  solids.append((name[:-2],m['joint'].startswith('Toes'),p[f]))
 p,f,w=skin(s);P=p[None]+(((p-K)@Rt)+K-p)*w[None,:,None]
 fmin=P.min(0)[f].min(1);fmax=P.max(0)[f].max(1)
 result=[]
 allsegments=[]
 for i,path in enumerate(rods):
  j=i//2;name=path['name'];key=TOES[j];rad=path['r']
  origin='Metatarsal '+str(j+1);distal=key+' Distal'
  verts=[];parent=[]
  for k,q in path['anchors']:
   pt=np.asarray(q)*[s,1,1]
   if k.startswith('Foot'):verts.append(np.broadcast_to(pt,(len(angles),3)));parent.append(False)
   else:verts.append(R@(pt-K)+K);parent.append(True)
  # The first point stays under undeformed foot skin upstream of the hinge.
  # A ray here plus no surface crossing classifies the entire path.
  x0,y0,z0=verts[0][0]
  levels=ray(p,f,x0,y0)
  assert len(levels)==2 and levels[0]<z0<levels[1]
  assert not np.any(w[f][(p[f,1].min(1)<=y0)&(p[f,1].max(1)>=y0)])
  segs=list(zip(verts,verts[1:]));allsegments.append(segs)
  lens=np.array([len3(B-A) for A,B in segs]).sum(0)*M
  record={'name':name,'min':lens.min(),'max':lens.max(),'neutral':lens[np.argmin(abs(angles))],'radius_mm':rad*M,'bad':[]}
  def offer(k,d,it,seg,who):
   if k not in record or record[k]['gap']>d*M:
    record[k]=dict(gap=d*M,angle=float(angles[it]),seg=int(seg),other=who)
  for n,(A,B) in enumerate(segs):
   amin,amax=min(A[0,0],B[0,0]),max(A[0,0],B[0,0])
   # Dynamic skin triangles in the corridor of this cable. The ganged hinge never changes x.
   limit=1.1
   lo=np.minimum(A.min(0),B.min(0))-limit
   hi=np.maximum(A.max(0),B.max(0))+limit
   mask=((fmax>=lo)&(fmin<=hi)).all(axis=1)
   if mask.any():
    d,it,ts=closest(A,B,P[:,f[mask]],limit)
    if it is not None:offer('skin',d,it,n,'Foot')
    if ts:record['bad'].append(['skin',n,len(ts),float(angles[ts[0][0]])])
   for x,r in zip((23.84,29.57,35.10,40.63,45.97),BALL_RADII):
    d=linepoint(A,B,np.array([x,39.,14.]))-r
    offer('pivot',d.min(),d.argmin(),n,str(x))
   for who,moving,T in solids:
    if amin-limit>T[:,:,0].max() or amax+limit<T[:,:,0].min():continue
    V,W=(Rt@(A-K)[:,:,None])[:,:,0]+K,(Rt@(B-K)[:,:,None])[:,:,0]+K
    if not moving:V,W=A,B
    if moving==parent[n]==parent[n+1]:V=V[:1];W=W[:1]
    lo=np.minimum(V.min(0),W.min(0))-limit;hi=np.maximum(V.max(0),W.max(0))+limit
    t=T[((T.max(1)>=lo)&(T.min(1)<=hi)).all(axis=1)]
    if not len(t):continue
    d,it,ts=closest(V,W,t,limit)
    seat=(who==origin and n==0) or (who==distal and n==len(segs)-1)
    if seat:
     if len(ts)!=1:record['bad'].append(['seat',who,n,ts])
     else:
      # Test finite-radius stand-off after the cuff. Determine the
      # furthest overlap along each short seated segment as a tube bound.
      start,end=(V,W) if n==0 else (W,V)
      ell=float(len3(end[0]-start[0]))
      L=0.;H=1.
      for _ in range(14):
       mid=.5*(L+H)
       gap,_,_=closest(start+(end-start)*mid,end,t,rad)
       if gap<rad:L=mid
       else:H=mid
      record['cuff_origin' if n==0 else 'cuff_insertion']=H*ell*M
      u=ts[0][1] if n==0 else 1.-ts[0][1]
      record['start' if n==0 else 'end']=u*len3(V[0]-W[0])*M
    else:
     if it is not None:offer('bone',d,it,n,who)
     if ts:record['bad'].append(['bone',who,n,len(ts),float(angles[ts[0][0]])])
  for k in ('start','end'):
   if k not in record:record['bad'].append(['missing seat',k])
  for target in ('skin','bone','pivot'):
   record[target+'_bound']=record.get(target,{'gap':1.925})['gap']-rad*M
  record['angles']=[float(lens[0]),float(lens[-1])]
  record['shortestsegment']=min(float(len3(B-A).min()*M) for A,B in segs)
  result.append(record)
  print(name,*[(k,round(record[k]['gap'],3),record[k]['angle'],record[k]['seg']) if k in record else (k,'>1.925') for k in ('skin','bone','pivot')],record['bad'][:3],flush=True)
 wire=[np.inf]
 for i,segments in enumerate(allsegments):
  for j,others in enumerate(allsegments[:i+1]):
   for n,(A,B) in enumerate(segments):
    for m,(C,D) in enumerate(others):
     if i==j and n<=m+1:continue
     d=(gaps(A,B,C,D)-rods[i]['r']-rods[j]['r'])*M
     if d.min()<wire[0]:wire=[d.min(),rods[i]['name'],n,rods[j]['name'],m,float(angles[d.argmin()])]
 print('wire',wire,'seconds',round(time.monotonic()-timer_start,1),flush=True)
 return {'rods':result,'wire':wire}
schema=json.loads(rawstudy.read_text())
entries=routes(1)+routes(-1)
mounted={e['name']:e for e in json.loads((study/'routes.json').read_text())}
for e in entries:
 r=mounted[e['name']]
 assert r['r']==e['r'] and r['kind']==e['kind'] and len(r['anchors'])==len(e['anchors'])
 for (k,a),(l,b) in zip(r['anchors'],e['anchors']):
  assert k==l and np.allclose(a,b,rtol=0.,atol=.000001)
angles=np.linspace(-12,28,321)
out={side(s):test(s,angles) for s in [1,-1]}
records=[q for d in out.values() for q in d['rods']]
assert len(records)==20 and len(set(t['name'] for t in records))==20
assert {r['name'] for r in records}=={r['name'] for r in entries}
assert all(not q['bad'] and q['start']>0 and q['end']>0 for q in records)
assert all(all(name in schema['joints'] for name,pt in entry['anchors']) for entry in entries)
assert all((q['angles'][0]>q['neutral']>q['angles'][1]) if 'dorsal' in q['name'] else (q['angles'][0]<q['neutral']<q['angles'][1]) for q in records)
print('paths',len(entries),'segments',sum(len(e['anchors'])-1 for e in entries),'names unique')
print('anchor through mesh mm',min(min(r['start'],r['end']) for r in records),max(max(r['start'],r['end']) for r in records))
print('max depth of sleeve contact mm',max(r['cuff_origin'] for r in records),max(r['cuff_insertion'] for r in records))
def lever(p):
 return np.linalg.norm((np.asarray(p)-K)[...,1:],axis=-1)
dcord=max(lever(p) for e in entries for key,p in e['anchors'] if key.startswith('Toes'))
dbone=max(lever(p['points']).max() for p in cad.values() if p['joint'].startswith('Toes'))
dsurf=max((lever(skin(s)[0])*skin(s)[2]).max() for s in (1,-1))
delta=2.*math.sin(math.radians(.125/4))*M
print('max design-unit pivot distances',dcord,dbone,dsurf)
minima={}
for k,other in [('skin',dsurf),('bone',dbone),('pivot',0.)]:
 q=min(records,key=lambda q:q[k+'_bound'])
 minmm=q[k+'_bound']
 print(k,q['name'],q[k],'after width mm',minmm,'minus nearest sample arc mm',minmm-delta*(dcord+other))
 minima[k]=dict(name=q['name'],sample=q[k],gapMM=minmm,boundMM=minmm-delta*(dcord+other))
 assert minmm>delta*(dcord+other)
mwire=min(d['wire'][0] for d in out.values())
print('other cords after width mm',mwire,'minus nearest sample arc mm',mwire-delta*dcord*2.)
for q in records[:10]:
 print(q['name'],*(round(x,3) for x in (q['angles'][0],q['neutral'],q['angles'][1],q['angles'][1]-q['angles'][0])))

minima['cord']=dict(gapMM=mwire,boundMM=mwire-delta*dcord*2.)
assert minima['cord']['boundMM']>0
result=dict(inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (raw,sfile,rawstudy,study/'routes.json',Path(__file__))},
 scope='Meshes and nominal cable radii. Distance searches capped at 1.925 mm before radius. Terminal seats intentionally overlap.',
 degrees=[-12,28],step=.125,count=len(angles),paths=len(entries),segments=sum(len(e['anchors'])-1 for e in entries),minima=minima,details=out)
dest.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
