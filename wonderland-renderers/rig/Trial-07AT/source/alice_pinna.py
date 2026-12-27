"""One continuous, closed auricle on Alice's stationary head mount."""
from math import cos, exp, pi, radians, sin, sqrt

def fit_ear(ear, s, complexion):
    angle=radians(50.6)
    n,m=64,32
    vertices,colors,faces=[],[],[]
    def smooth(x):
        return 0. if x<=0 else 1. if x>=1 else x*x*(3-2*x)
    def bump(x,y):
        return exp(-x*x-y*y)
    def sample(u,v,r,back):
        # The lobe rolls under the bowl. Turn the upper rim toward the temple.
        x=15.84*u*(1+.149*v-.078*u*v)+2.83*v-.08*exp(-((v+.71)/.28)**2)
        z=725.94+16.65*v
        roll=2.7*smooth((v-.09)/.54)*smooth((u+.04)/.47)
        roll+=2.*smooth((v+.17)/.55)*smooth((u+.39)/.89)
        roll+=1.75*bump((u-.106)/.327,(v-.53)/.237)
        edge=sqrt(max(0.,1-r*r))
        lobe=bump((u+.017)/.535,(v+.622)/.352)
        helix=smooth((v+.845)/.497)*exp(-((r-.81)/.146)**2)
        bowl=bump((u+.065)/.35,(v+.132)/.426)
        stem=bump((u-.301+.92*(v-.055)**2)/.134,(v+.008)/.524)
        fork=bump((u-.232+.68*(v-.37))/.131,(v-.397)/.243)
        tragus=bump((u+.35)/.17,(v+.136)/.188)
        root=bump((u+.45)/.43,(v+.12)/.5)
        turn=bump((u-.084)/.208,(v+.332)/.146)
        bridge=bump((u-.02)/.33,(v-.4)/.265)
        relief=(3.51*lobe+4.12*helix-3.72*bowl+3.16*stem+2.32*fork+
                2.94*tragus+2.3*root+1.72*turn+1.61*bridge)
        h=-4.86*edge if back else 4.87*edge+smooth((1-r)/.077)*relief
        vertices.append([s*(50.33+x*cos(angle)+h*sin(angle)),13.21-x*sin(angle)+h*cos(angle)+roll,z])
        # Blend toward the cheek at the attachment, with colour inside the bowl.
        warm=smooth((u+.53)/.58)
        shadow=0. if back else bowl*smooth((1-r)/.12)
        light=(.638*helix+.875*lobe+.45*tragus+.29*stem)*smooth((1-r)/.12) if not back else 0.
        # Ease the bowl pigment as it turns into the rising antihelix.
        # A subtle darker groove separates this ridge from the outer rim.
        if not back:
            inner=smooth((u+.32)/.29)*smooth((.73-r)/.17)*smooth((v+.57)/.24)
            groove=bump((u-.504+.63*(v-.078)**2)/.136,(v-.085)/.416)
            shadow*=1.-.90*inner*smooth((.063-v)/.206)*smooth((u+.248)/.23)
            light+=inner*(1.19*turn-.91*groove-.91*bridge-.55*fork)
        colors.append([.412-.071*warm-.128*shadow+.045*light,
                       .225-.059*warm-.075*shadow+.031*light,
                       .133-.04*warm-.043*shadow+.017*light,1.])
    for j in range(2*m-1):
        r=sin(pi/2*(min(j,2*m-2-j)+1)/m)
        for i in range(n):
            t=2*pi*i/n
            sample(r*cos(t),r*sin(t),r,j>=m)
            a=j*n+i
            b=j*n+(i+1)%n
            if j:faces.append([a-n,b-n,b,a])
    for back in (False,True):
        pole=len(vertices)
        sample(0.,0.,0.,back)
        offset=(2*m-2)*n if back else 0
        for i in range(n):
            a=offset+i
            b=offset+(i+1)%n
            faces.append([pole,a,b] if back else [pole,b,a])
    ear.add(vertices,faces,complexion)
    ear.colors=colors
