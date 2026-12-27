"""Cross sections and guides for the fifth study. All dimensions in rig units.

Guide corrections are measured from the neutral, left-side paths. Apply them
before mirroring. Widths at tendon transitions are fitted independently of the
contractile portion. Terminal seats are never moved by this pass.
"""


def large_guides(name,record,side,end,study=5):
    pts=record['anchors']
    def set_at(i,point):
        assert 0<i<len(pts)-1
        pts[i][1]=[round(v*(side if j==0 else 1),6) for j,v in enumerate(point)]
    def offset(i,dx,df,dz):
        x,f,z=pts[i][1]
        set_at(i,[x*side+dx,f+df,z+dz])
    def section(belly,cord):
        if belly:record['r']=belly
        if cord:record['cordRadius']=cord

    # Seat the long upper leg spans below the cloth and inside the bare
    # skin. Keep the two moving patellar insertions on the shin.
    if name=='Rectus femoris':
        section(7.8,.79)
        set_at(2,[32.35,12.9,301])
        pts.insert(3,end('Thigh',[33,16.9,276]))
        pts.insert(2,end('Thigh',[29.85,10.95,438]))
        record['belly']=2
    elif name=='Vastus lateralis':
        section(5.85,.94)
        set_at(1,[42.9,6.6,433])
        set_at(2,[40.98,7.99,359])
    elif name=='Biceps femoris':
        section(7.02,1.35)
        set_at(1,[19,-17.4,455.8])
        set_at(2,[36,-8.25,345])
        set_at(4,[43.3,-2.16,261.3])
    elif name=='Semitendinosus':
        section(5.25,None)
        set_at(1,[18.5,-16.92,456.3])
        set_at(2,[26.05,-6.47,345])
    elif name=='Tibialis anterior':
        section(None,.93)
        set_at(3,[31.6,12.58,34.02])
        set_at(4,[27.65,18.42,30.11])
    elif name=='Achilles tendon':
        section(1.76,None)
        set_at(1,[35,-7.55,52.3])

    # The upper arm and clavicle swing independently in the reaching
    # poses. Their final guides turn with the elbow and rotating radius.
    elif name=='Anterior deltoid':
        section(4.83,.49)
        offset(1,-.52,-.17,-.38)
        offset(3,-.42,-.015,.27)
        offset(4,-.68,.04,-.66)
        if study>=8:offset(2,-.20,.43,0)
    elif name=='Posterior deltoid':
        section(5.42,1.15)
        offset(5,-.31,1.66,-.81)
    elif name=='Biceps':
        section(None,.29)
        offset(2,-.41,-.09,-.03)
        offset(8,-.14,-.59,.055)
        offset(11,.14,-.27,-.23)
        offset(12,.02,-.147,.075)
        if study>=6:
            # Keep the rotating approach above the finer radial seat at both palm stops.
            offset(11,-0.405,0.469,-0.76)
            offset(12,-0.379,0.253,-0.26)
        if study>=7:
            # Pass in front of the elbow axle. Retain the rolling radial guides.
            offset(9,0,.697143,0)
            offset(10,1.744345,.774286,-.653184)
        if study>=8:offset(3,-.04,.08,-.015)
    elif name=='Brachialis':
        section(None,.36)
        offset(4,.004,-.027,-.02)
        offset(5,.03,-.079,-.04)
        if study>=7:
            offset(4,.742077,.594286,.344543)
            offset(5,1.439533,0,-.296161)
    elif name=='Pronator teres':
        if study>=7:
            offset(1,-.502648,.342857,-.09257)
            offset(2,1.002896,.691429,-.267438)
    elif name=='Triceps':
        section(None,1.19)
    elif name=='Pectoralis':
        section(5.85,.744 if study>=8 else .81)
        offset(1,-.31,-.9,-.21)
        offset(2,-.48,-.83,-.27)
        offset(4,-.99,.37,-.41)
        if study>=8:offset(4,-.30,.58,-.06)
