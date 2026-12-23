"""Generate the port in an isolated Blender session. Coordinates below are Y-up."""
import bpy,math,random,os
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
random.seed(26)
bpy.ops.wm.read_factory_settings(use_empty=True)
V={};F={};M={}
navy='142f41';teal='137773';red='ed5028';cream='faf4e1';steel='597486';dark='213c48';gold='f9bd38'
def geo(group,points,faces,color):
 vs=V.setdefault(group,[]);base=len(vs);vs.extend((x,-z,y) for x,y,z in points)
 F.setdefault(group,[]).extend([tuple(base+n for n in f) for f in faces]);M.setdefault(group,[]).extend([color]*len(faces))
def box(g,x,y,z,w,h,d,c):
 geo(g,[(x+i*w/2,y+j*h/2,z+k*d/2) for i in [-1,1] for j in [-1,1] for k in [-1,1]],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],c)
def pipe(g,a,b,r,c,n=8):
 a,b=Vector(a),Vector(b);d=(b-a).normalized();v=d.orthogonal().normalized();w=d.cross(v)
 pts=[p+r*(v*cos(2*pi*i/n)+w*sin(2*pi*i/n)) for p in (a,b) for i in range(n)]
 geo(g,pts,[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,i+n) for i in range(n)],c)
def column(g,x,z,a,b,r,c,n=12):pipe(g,(x,a,z),(x,b,z),r,c,n)
def cargo(g,x,y,z,c):
 box(g,x,y+1.23,z,6,2.46,2.5,c)
 for m in [-1,1]:
  for i in range(-9,10):box(g,x+i*.299,y+1.23,z+m*1.26,.105,2.32,.08,c)
  for b in [-1,1]:
   box(g,x+m*3.01,y+1.23,z+b*.46,.075,2.36,.06,steel)
   box(g,x+m*2.9,y+1.23,z+b*1.26,.16,2.55,.14,c)
  box(g,x-2.37,y+1.9,z+m*1.31,.57,.27,.03,cream)
 for i in range(-9,10):box(g,x+i*.292,y+2.46,z,.14,.08,2.45,c)
g='Quay'
box(g,0,-1.3,1,68,2.6,32,'d8d9cf')
box(g,0,-.8,1,68.04,.45,32.04,steel)
box('Water',0,-2.14,-4,94,.65,61,'99d8d2')
for i in range(120):
 x,z=random.uniform(-45,45),random.uniform(-34,25)
 if abs(x)>34 or z<-15 or z>17:box('Water',x,-1.806,z,random.uniform(.32,1.8),.04,.085,'d8f3ec')
for x in range(-33,34,2):
 box(g,x,.011,-14.5,2,.02,.72,cream if x%4==1 else red)
 if (x+1)%6==0:
  for z in [-15,17]:box(g,x,-.89,z,.83,1.72,.46,navy)
  column(g,x,-13.6,0,.61,.27,gold)
for x in range(-30,34,6):box(g,x,.01,.95,.038,.02,30,'a3afa9')
for z in [-9,-3,3,9]:box(g,0,.015,z,68,.018,.042,'a3afa9')
box(g,0,.035,12,68,.045,6.6,'75868d')
for x in range(-32,33,4):box(g,x,.07,12,2,.03,.13,cream)
for z in [8.62,15.4]:box(g,0,.04,z,68,.04,.16,gold)
for i in range(6):
 for k in range(2):
  for m in range(1+((i+k*2)%3)):cargo('Stacks',-29+6.6*i,2.51*m,-11+3.1*k,[navy,cream,red,gold,teal][(i+2*m+3*k)%5])
g='Crane'
for x in [13,26]:
 box(g,x,.13,-2,.34,.21,24,steel)
 for z in [-10,4]:
  box(g,x,.94,z,1.36,1.04,4.74,navy)
  for k in [-1.4,-.54,.54,1.4]:pipe(g,(x-.74,.52,z+k),(x+.74,.52,z+k),.45,dark)
  box(g,x,10,z,.82,18,.91,red)
  for h in [2,3,16]:box(g,x,h,z,.91,.38,.99,cream)
 box(g,x,18.3,-8,1.08,1.26,32,red)
 for z in range(-24,8,2):
  for m in [0,1]:pipe(g,(x,18.8,z+m*2),(x,20.44,z+1),.115,red)
 box(g,x,20.43,-8,.22,.21,32,red)
 for z in [-10,4]:
  pipe(g,(x,18.6,z),(x,26,-4),.35,red)
  for x1 in [13,26]:pipe(g,(x,4,z),(19.5,17.8,z),.25,red)
 for z in [-23,-17,7]:pipe(g,(x,26,-4),(x,18.84,z),.081,navy)
 for z in [-10,4]:pipe(g,(x,4,z),(x,16,-6-z),.155,red)
for z in [-23,-10,4,7]:box(g,19.5,18.3,z,14,.9,.88,red)
box(g,19.5,26,-4,13.8,.74,.66,red)
for h in [4.1,14.4]:
 box(g,19.5,h,4,13,.44,1,red)
for h in [i*.5+1 for i in range(33)]:box(g,26,h,4.66,.74,.076,.1,navy)
for x in [25.64,26.36]:box(g,x,9,4.66,.085,16.3,.085,navy)
g='Cab'
box(g,11.86,14.52,4.35,3.3,3.56,3.25,gold)
box(g,11.86,14.93,4.35,3.39,1.62,3.31,navy)
for x in [10.26,11.8,13.46]:
 for z in [2.67,6.01]:box(g,x,14.92,z,.115,1.64,.12,cream)
box(g,11.86,16.33,4.35,3.7,.32,3.65,cream)
column(g,11,4.3,16.4,17.7,.08,navy)
box('Crane',19.5,17.4,-3,13,.47,3,gold)
cargo('Hoist',19.5,3,-3,gold)
box('Hoist',19.5,5.67,-3,6.4,.4,2.9,red)
for x in [16.8,22.2]:
 for z in [-4.1,-1.9]:column('Ropes',x,z,5.85,17.2,.054,navy)
def radio(g,x,z,h):
 box(g,x,.3,z,2.9,.55,2.9,steel)
 for a in [-1,1]:
  for b in [-1,1]:
   pipe(g,(x+a,0,z+b),(x+.36*a,h,z+.36*b),.105,navy)
   for i in range(6):
    y=h*i/6;p=1-.64*i/6
    pipe(g,(x+p*a,y,z+p*b),(x-(p-.107)*a,y+h/6,z+(p-.107)*b),.043,navy)
 box(g,x,h-1.6,z,2.3,.22,2.3,navy)
 for m in range(-1,2):
  box(g,x+m*.72,h,z,.53,2.54,.58,cream)
  box(g,x+m*.72,h-.91,z,.57,.2,.6,teal)
 column(g,x,z,h+1.3,h+1.6,.105,red)
radio('Radio',-24,4,9);radio('Relay',30,-10,7)
for n in [30,31]:
 x=-24+(n*n-49)**.5
 for h,H,r,c in [(0,.2,.36,steel),(.2,2,.192,navy),(1.4,1.65,.199,cream),(1.87,2.02,.216,red)]:
  column('Post'+str(n),x,4,h,H,r,c,24)
g='Truck'
cargo(g,0,1.1,13.63,teal)
box(g,1,.95,13.63,8.5,.4,2.55,navy)
box(g,4.4,2,13.63,2.34,2.3,2.42,red);box(g,4.4,2.49,13.63,2.39,.75,2.48,navy)
for x in [-2.4,-1.3,2.3,4.5]:
 for z in [12.42,14.85]:
  pipe(g,(x,.59,z-.23),(x,.59,z+.23),.53,navy,16)
  pipe(g,(x,.59,z-.24),(x,.59,z+.24),.23,cream,16)
def linear(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])+(1,)
for g,vs in V.items():
 mesh=bpy.data.meshes.new(g);mesh.from_pydata(vs,[],F[g]);mesh.update()
 ob=bpy.data.objects.new(g,mesh);bpy.context.scene.collection.objects.link(ob)
 colors=list(dict.fromkeys(M[g]))
 for c in colors:
  mat=bpy.data.materials.get(c) or bpy.data.materials.new(c)
  mat.diffuse_color=linear(c);mat.roughness=.86
  mesh.materials.append(mat)
 for f,c in zip(mesh.polygons,M[g]):f.material_index=colors.index(c)
bpy.ops.wm.save_as_mainfile(filepath=str(Path('Harbour.blend').resolve()))
bpy.ops.export_scene.gltf(filepath=str(Path('Harbour.glb').resolve()),export_format='GLB',export_yup=True)
