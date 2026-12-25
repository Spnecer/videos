"""Write our original side-step clip to a Y-up, centimetre, XYZ BVH file."""
from kinematics import *
from pathlib import Path
src=ROOT/'Motion-lab-05'/'Library'
j,c,info=load()
clip=json.loads((src/'Alice.json').read_text())['steps']
labels={'Pelvis':'Hips','Spine':'Spine','Chest':'Chest','Neck':'Neck','Head':'Head'}
for l,side in [('.L','Left'),('.R','Right')]:
    labels.update({name+l:side+conventional for name,conventional in [
        ('Clavicle','Shoulder'),('Scapula','Scapula'),('UpperArm','Arm'),
        ('Forearm','ForeArm'),('Radius','ForeArmTwist'),('Hand','Hand'),
        ('Thigh','UpLeg'),('Shin','Leg'),('Foot','Foot'),('Toes','ToeBase')]})
    for finger in ('Thumb','Index','Middle','Ring','Little'):
        for index,suffix in enumerate(('','Mid','Tip')):
            if finger+suffix+l in j:
                labels[finger+suffix+l]=side+'Hand'+('Pinky' if finger=='Little' else finger)+str(index+1)
swap=np.eye(3)[[0,2,1]]
seq=[]
out=['HIERARCHY']
def fmt(q):return ' '.join(f'{v:.6f}' for v in q)
def tree(key,depth=0):
    parent,h,t=j[key]
    p='  '*depth
    out.extend([p+('JOINT ' if depth else 'ROOT ')+labels[key],p+'{'])
    pos=h-j[parent][1] if depth else np.zeros(3)
    out.append(p+'  OFFSET '+fmt(swap@pos*.175))
    out.append(p+'  CHANNELS '+('3 ' if depth else '6 Xposition Yposition Zposition ')+'Xrotation Yrotation Zrotation')
    seq.append(key)
    kids=[k for k in labels if j[k][0]==key]
    for k in kids:tree(k,depth+1)
    if not kids:out.extend([p+'  End Site',p+'  {',p+'    OFFSET '+fmt(swap@(t-h)*.175),p+'  }'])
    out.append(p+'}')
tree('Pelvis')
out.extend(['MOTION','Frames: '+str(len(clip['poses'])),'Frame Time: 0.041666666667'])
xyz=[(None,d,-180,180) for d in np.eye(3)]
for pose in clip['poses']:
    mats,local=evaluate(j,c,pose)
    line=list(swap@(j['Pelvis'][1]+pose['shift'])*.175)
    for k in seq:line.extend(angles(swap@local[k]@swap,xyz))
    out.append(fmt(line))
(src/'Side-steps.bvh').write_text('\n'.join(out)+'\n',encoding='ascii')
print('Joints',len(seq),'Frames',len(clip['poses']))
