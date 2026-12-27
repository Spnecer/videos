"""Seat the guide straps in the palm and keep finger muscle roots close to
the surface of the turning forearm. All dimensions use the limb frame."""

def seat(name,rec,end,E,W,D,O,F):
    pts=rec['anchors']
    def seat_at(x):return W+D*x[0]+O*x[1]+F*x[2]
    def shaft(u,v,f):return E+D*u+O*v+F*f
    if name=='Opponens':
        pts.insert(1,end('ThumbBase',seat_at([9.84,-5.95,9.12])))
        pts.insert(2,end('ThumbBase',seat_at([13.65,-6.33,12.25])))
        rec['belly']=0
        rec['volumePath']=True
        return
    if name=='Short thumb abductor':
        pts.insert(1,end('ThumbBase',seat_at([7.94,-5.74,10.08])))
        rec['belly']=0
        return
    # The first short section attaches near the outside of its bone.
    # Its extended belly sits between two guides, with an extra return
    # on the pinky to avoid a second entry into the ulna on palm turn.
    k,side=name.split(' ',1)
    i=['Little','Ring','Middle','Index','Thumb'].index(k)
    if side=='flexor':
        joint='Forearm'
        a=[(16.92,-7.59,-3.78),(19.68,-8.13,-3.24),(22.39,-8.48,-2.45),
           (25.28,-8.39,-1.34),(27.87,-7.79,-.56)][i]
        g=[(19.94,-8.34,-4.88),(22.55,-8.99,-3.87),(25.86,-9.43,-2.22),
           (28.17,-9.39,-.44),(30.75,-8.76,.94)][i]
        if i==0:
            pts.insert(2,end(joint,shaft(68.5,-6.29,-3.16)))
    else:
        joint='Radius'
        a=[(14.16,6.45,.43),(16.84,6.75,1.25),(19.55,6.90,2.1),
           (22.23,6.97,2.92),(24.90,6.91,3.88)][i]
        g=[(17.2,7.54,-.54),(20,8.35,.24),(22.65,8.59,1.62),
           (25.74,7.83,3.08),(27.84,7.66,4.23)][i]
    pts[0]=end(joint,shaft(*a))
    pts.insert(1,end(joint,shaft(*g)))
    rec['cordRadius']=.354
    rec['r']=[1.29,1.19,1.50,1.53,1.49][i] if side=='flexor' else [1.71,1.55,1.56,1.34,1.12][i]
    rec['belly']=1
