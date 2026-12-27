"""Folds for the standing collar, silk stock and tied ribbon."""
from forms import *
from wardrobe import trim,table
def neckwear(p,clothing,silk,garnet,border):
    collar=clothing('Collar','Shirt',('stock',0))
    def edge(z,t,h=0):
        rise=float(smooth((z-399)/19.))
        # A shallow V keeps the ivory band visible between the two wings.
        notch=float(smooth((cos(t)-.94)/.057))*float(smooth((z-396.)/25.))
        q=p.trunk_pt(z,t,5.1+(2.33+1.22*cos(4*t))*rise+.18*cos(15*t)+h)
        q[1]-=.48*notch
        q[2]-=2.06*notch
        # Lift the low side seam over each shoulder, tapering within two rows.
        shoulder=float(smooth((abs(sin(t))-.936)/.052))
        q[2]+=.68*shoulder*float(smooth((393.7-z)/2.7))
        return q
    collar.surface(table(np.linspace(391,421,23),104,edge),silk)
    trim(collar,lambda t:edge(421,t,.1),.816,silk,104)
    for s in (-1,1):
        block=spline([(413.76,.295,1.126,13.68),(412.64,.271,1.132,13.64),(408,.187,1.139,13.57),
                      (403,.066,1.055,12.17),(394,.039,.614,11.38),(389,.129,.421,9.43)],4)
        rows=[]
        for z,lo,hi,h in block:
            row=[]
            for a in np.linspace(0,1,16):
                q=p.trunk_pt(z,(lo+(hi-lo)*a)*s,h+2.81*sin(pi*a)+.52*cos(5.5*pi*a+.078*z))
                fall=float(smooth((z-403.)/9.93))
                q[2]-=fall*(.11+2.44*sin(pi*a)-3.36*a)
                # Catch the outside corner into the standing band.
                seat=float(smooth((a-.76)/.24)*smooth((z-404.)/7.))
                q+=seat*(edge(q[2],hi*s)-q)
                row.append(q)
            rows.append(row)
        collar.surface(rows,silk,around=False)
        collar.tube([r[0] for r in rows],1.22,silk,n=8)
        collar.tube(rows[0],.702,silk,n=8)
    # The stand and the rolled upper piping share a garnet back facing.
    # Preserve the shirt's two pale wings and the existing collar surface.
    ivory=np.array(silk.diffuse_color)
    dye=np.array(garnet.diffuse_color)
    rear=np.minimum(np.arange(104),104-np.arange(104))>=21
    band=np.r_[np.tile(rear,23),np.repeat(rear,6)]
    collar.colors=np.tile(ivory,(len(collar.v),1))
    collar.colors[np.flatnonzero(band)]=dye
    # Keep one skinned primitive. Preserve the linen weave by multiplying
    # the existing base-colour shader by the relative change in dye.
    facing=silk.copy()
    facing.name='W • Two-tone standing collar'
    collar.slots[0]=facing
    nt=facing.node_tree
    bs=nt.nodes.get('Principled BSDF')
    target=bs.inputs['Base Color']
    weave=target.links[0].from_socket
    paint=nt.nodes.new('ShaderNodeVertexColor')
    paint.layer_name='Blush'
    paint.location=(-722,700)
    ratio=nt.nodes.new('ShaderNodeVectorMath')
    ratio.operation='DIVIDE'
    ratio.inputs[1].default_value=tuple(ivory[:3])
    ratio.location=(-479,700)
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.location=(-192,540)
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1.
    nt.links.new(paint.outputs['Color'],ratio.inputs[0])
    nt.links.new(weave,mix.inputs[1])
    nt.links.new(ratio.outputs['Vector'],mix.inputs[2])
    nt.links.new(mix.outputs['Color'],target)
    from finish_cloth import falloff
    falloff(facing,.046,.383,1.029)
    stock=clothing('Neck ribbon','Shirt')
    def wrapped(z,t,h=0):
        v=(z-391)/10.
        # Let the upper gathers clear the turning collar wings. Keep
        # the lower seam and taper the centre under the existing knot.
        fold=float(smooth((abs(sin(t))-.092)/.125))
        centre=2.17*smooth((v-.76)/.29)*smooth((1.49-v)/.24)
        wing=2.04*smooth((v-.46)/.51)
        ease=float(smooth((cos(t)-.36)/.36)*((1.-fold)*centre+fold*wing))
        q=p.trunk_pt(z,t,13.73+ease+5.47*max(cos(t),0)**1.37+h+.88*cos(12*v+2.22*cos(2*t))+.6*sin(3*t)**2)
        # Thread the front beneath the knot without lifting the jaw.
        drop=(2.5+2.81*v)*max(cos(t),0.)**8*float(smooth((cos(t)-.64)/.2))
        q[2]+=1.47*(1-cos(t)**12)-drop
        return q
    stock.surface(table(np.linspace(392.82,404.6,26),108,wrapped),garnet)
    for z in [392.88,404.55]:trim(stock,lambda t:wrapped(z,t,.31),.71,garnet)
    # A loop is a folded strip of silk. The folded edge stays rounded,
    # while the inside edge returns behind the knot. The cut ends are free.
    bow=clothing('Cravat','Shirt')
    for s in (-1,1):
        def ribbon(guide,tail):
            rows=[]
            for i,(x,f,z,w) in enumerate(guide):
                theta=i/(len(guide)-1)
                row=[]
                for b in np.linspace(-1,1,24):
                    ripple=.99*cos(4.25*b+3*theta)+.32*cos(7.5*b+1.93*theta)
                    if tail:
                        row.append([s*(x+w*b),f+ripple*(1.-.56*theta**2)-.63*b,z+(.62+theta*.94)*b+theta**2*(.46*b*b)])
                    else:
                        # Roll the edge into the turned end of each loop.
                        turn=np.exp(-((theta-.57)/.218)**2)
                        row.append([s*(x+w*b*(.741-.07*turn)),
                                    f+ripple*(1.09-.35*turn)+.68*b+0.07*turn*b,
                                    z+b*w*(.676-0.405*turn)+0.37*turn*b*b])
                rows.append(row)
            bow.surface(rows,garnet,around=False)
            for k in (0,-1):bow.tube([r[k] for r in rows],.672,garnet,n=8)
            if tail:bow.tube(rows[-1],.418,garnet,n=8)
        # Turn the loops down around the short free ends.
        ribbon(spline([(4.13,56.6,391,2.04),(10.92,57.53,389.11,4.87),(17.66,58.2,380.11,7.16),
            (21.09,60.61,370.36,8.35),(21.26,64.89,364.81,7.86),(18.95,69.13,370.12,8.36),
            (12.72,66.59,386.44,6.03),(3.8,62.47,392,2.32)],4),False)
        ribbon(spline([(2.65,60.1,391,1.57),(3.35,61.25,387,1.87),(5.4,62.88,383,2.54),
            (5.24,63.48,378.18,2.52),(4.91,65.27,369.99,2.75)],6),True)
    def knot(v,t):
        r=7.28-1.19*cos(2.83*v)+.66*cos(t*5-1.6*v)-1.44*v**4
        return [1.124*r*sin(t)+1.04*v,60.59+1.031*r*cos(t)-.52*v,390.42+6.97*v+.74*sin(t*4)]
    bow.surface(table(np.linspace(-1.,1.,18),40,knot),garnet,cap=True)
    for v in [-1,1]:trim(bow,lambda t:knot(v,t),.62,garnet,44)
