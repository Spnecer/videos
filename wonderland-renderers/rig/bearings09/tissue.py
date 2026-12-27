"""Schematic lines of action. Origin, intermediate guides and insertion are each
specified in a rigid body's rest frame. This model does not simulate muscle forces.
"""
import numpy as np
from axes import unit
def attachments(schema,study=4):
    j=schema['joints']
    m={k:np.asarray(p) for k,p in schema['landmarks'].items()}
    output=[]
    D=m['down'];O=m['out'];F=np.array([0,1,0])
    S,E,W=m['shoulder'],m['elbow'],m['wrist']
    for s,l in ((1,'.L'),(-1,'.R')):
        mirror=np.array([s,1,1])
        def end(b,pt):return [b+l if b+l in j else b,(np.asarray(pt)*mirror).round(6).tolist()]
        def link(name,region,pts,width,kind='Muscle',belly=0):
            record=dict(name=name+l,region=region,anchors=pts,r=width,kind=kind,belly=belly)
            # If a muscle wraps around a moving joint, the visible belly
            # responds to the whole guided path between insertion points.
            if study>=4 and kind=='Muscle' and len(pts)>2:
                record['volumePath']=True
            if study>=5:
                from guide_cuts import large_guides
                large_guides(name,record,s,end,study)
                if study>=8:
                    from sections import fitted_section
                    fitted_section(name,record,s)
                if (name in ('Opponens','Short thumb abductor') or
                     (name.endswith((' flexor',' extensor')) and not name.startswith('Wrist'))):
                    from hand_beds import seat
                    seat(name,record,end,E,W,D,O,F)
            output.append(record)
        arm='Upper limb'
        if study>=4:
            # Origins on the clavicle and scapula move separately. Route
            # the two deltoid heads around the shoulder on opposite sides.
            link('Anterior deltoid',arm,[end('Clavicle',[35,6.29,634]),end('Clavicle',[36,8.65,631.55]),
                end('UpperArm',S+D*3+O*.5+F*7.71),end('UpperArm',S+D*10+O*4.5+F*4.1),
                end('UpperArm',S+D*20+O*9+F*3.1),end('UpperArm',S+D*43+O*6+F*2.97)],6.5,belly=3)
            link('Posterior deltoid',arm,[end('Scapula',[34,-12.74,627]),end('Scapula',[35,-15,628]),
                # Leave room for the glenoid rim and its stay during arm roll.
                end('Scapula',[44.451429,-12.365714,629.251429] if study>=8 else [43,-11,630]),
                end('UpperArm',[45.565714,-9.125714,627.045714] if study>=8 else S-D*4-O*5-F*6),
                end('UpperArm',S+D*4+O*2-F*7),
                end('UpperArm',S+D*27+O*9-F*8),
                end('UpperArm',S+D*41+O*5-F*4.8)],6.4,belly=4)
            # The forearm guide follows elbow flexion. The final guide and
            # insertion turn together on the radius during pronation.
            link('Biceps',arm,[end('Scapula',[37 if study>=9 else 35,-5.91,627]),
                end('Scapula',[36.5 if study>=9 else 36,2,628]),
                end('Clavicle',[36.5,8.68,630.42]),
                end('UpperArm',S+D*3-O*.25+F*7.31),end('UpperArm',S+D*10+O*4.35+F*4),
                end('UpperArm',S+D*25+O*6.9+F*3.1),end('UpperArm',S+D*35+O*7.9+F*3.12),
                end('UpperArm',S+D*43+O*5+F*6.05),end('UpperArm',E-D*17+F*5),
                end('UpperArm',E-D*7+F*1.3),end('Forearm',E+D*1.6-O*.4+F*.28),
                end('Forearm',E+D*7.8+O*4.22+F*2.55),end('Radius',E+D*7+O*4.5+F*2.38),
                end('Radius',E+D*7+O*4.5+F*1.55)],6,belly=7)
            link('Brachialis',arm,[end('UpperArm',S+D*47-O*1.9+F*3.47),end('UpperArm',S+D*57-O*3+F*5.4),
                end('UpperArm',E-D*18-O*4+F*3.95),end('UpperArm',E-D*8-O*3+F*1.65),
                end('Forearm',E+D*2.55-O*2.15+F*.78),end('Forearm',E+D*9-O*3.4+F*2.89),
                end('Forearm',E+D*11-O*4+F*2.28)],3.7,belly=1)
            link('Triceps',arm,[end('UpperArm',S+D*12-F*4.59),end('UpperArm',E-D*11-F*9-O*2),
                end('UpperArm',E-D*7-F*8.69-O*3.35),end('UpperArm',E-D*0.5-F*6.4-O*2.4 if study>=7 else E-D*3.4-F*7.29-O*3.2),
                end('Forearm',E-D*.11-O*3.15-F*5.56)],5.65)
        else:
            link('Anterior deltoid',arm,[end('Clavicle',S-O*9+F*7-[0,0,-8]),
                end('UpperArm',S-D*4+O*2+F*14),end('UpperArm',S+D*18+O*14+F*7),
                end('UpperArm',S+D*43+O*6+F*1)],6.5)
            link('Posterior deltoid',arm,[end('Scapula',S-O*12-F*12+[0,0,1]),
                end('UpperArm',S+D*13-O*11-F*7),end('UpperArm',S+D*29+O*9-F*13),
                end('UpperArm',S+D*41+O*6-F*2)],6.4)
            # The muscle belly spans the elbow. The segments above it travel
            # around the humeral head, and the final one attaches to the radius.
            link('Biceps',arm,[end('Scapula',S-O*5+F*9),end('UpperArm',S+D*13-O*5+F*17),
                end('UpperArm',S+D*21+O*7+F*9),end('Forearm',E+D*14+O*10+F*10),
                end('Radius',E+D*13+O*4.5+F*4.25)],6,belly=2)
            link('Brachialis',arm,[end('UpperArm',S+D*47-O*1.9+F*6),end('Forearm',E+D*11-O*4+F*2)],3.7)
            link('Triceps',arm,[end('UpperArm',S+D*12-F*7.9),end('UpperArm',E-D*2-F*10-O*4),
                                end('Forearm',E-O*4-F*8.15)],5.65)
        def mount(joint,old,new):
            return end(joint,new if study>=5 else old)
        radial=[mount('UpperArm',E-D*25+O*5,E-D*24.93+O*3.49-F*.23),
                end('Forearm',E+D*4+O*11+F*4),end('Radius',E+D*53+O*11.1+F*8.2),
                end('Radius',W-D*4+F*6.6+O*4.9)]
        if study>=5:
            # Separate the short hinge spans from the fleshy forearm runs.
            radial[1:3]=[end('UpperArm',E-D*13+O*6.8+F*2),
                end('UpperArm',E-D*5+O*6.1-F*.5),end('Radius',E+D*.1+O*6.15+F*.2),
                end('Radius',E+D*4+O*6.65-F*.52),end('Radius',E+D*15+O*7.26+F*1.47),
                end('Radius',E+D*49+O*7.52+F*2.46)]
            radial[-1:]=[end('Radius',W-D*18+O*5.77+F*4.13),
                end('Radius',W-D*9+O*4.98+F*2.48),end('Radius',W-D*5.35+O*4.41+F*2.75),
                end('Radius',W-D*3.7+O*3.64+F*3.86)]
            radial.append(end('Radius',W-D*4.74+O*3.52+F*5.67))
        link('Brachioradialis',arm,radial,3.25 if study>=5 else 3.6,belly=5 if study>=5 else 1)
        # Shared humeral stud. The next pronator guide stays on the upper
        # arm so the cable wraps the side of the folded hinge.
        medial=E-D*7.82-O*5.51-F*1.87
        pronator=[mount('UpperArm',E-D*4-O*7+F*4.3,E-D*4-O*9+F*4.3),
            mount('Forearm',E+D*11-O*4.8+F*10,E+D*11-O*6.1+F*10),
            end('Radius',E+D*34+O+F*10.4),
            mount('Radius',E+D*46+O*6+F*7.5,E+D*45.96+O*5.78+F*6.804)]
        if study>=5:
            pronator[:3]=[end('UpperArm',medial),end('UpperArm',E-D*4-O*5.3+F*1.2),
                end('Forearm',E+D*3-O*1.1+F*1.35),end('Forearm',E+D*10+F*1.35),
                end('Forearm',E+D*16-O*1.17-F*.8),
                end('Radius',E+D*33+O*1.3+F*2),end('Radius',E+D*39+O*2.2+F*5.45),
                end('Radius',E+D*42+O*3.65+F*6.89),end('Radius',E+D*44.5+O*5.28+F*7.19)]
        link('Pronator teres',arm,pronator,3 if study>=5 else 3.1,belly=4 if study>=5 else 1)
        link('Pronator quadratus',arm,[end('Forearm',W-D*15-O*2-F*3.1),end('Radius',W-D*12+O*4+F*4.9)],2.8)
        flexor=[end('UpperArm',E-D*6-O*7+F*2),
            end('Forearm',E+D*49-O*8+F*3.5),end('Radius',W-O*6+F*3),
            mount('Hand',W+D*10-O*3+F*4,W+D*10.43-O*1.32+F*3.17)]
        extensor=[end('UpperArm',E-D*5+O*7-F*1),
            end('Forearm',E+D*46+O*8-F*3.25),end('Radius',W+O*5.2+F*2),
            mount('Hand',W+D*11+O*3+F*3,W+D*10.92+O*1.52+F*2.52)]
        if study>=5:
            flexor.insert(0,end('UpperArm',medial))
            extensor.insert(0,end('UpperArm',E-D*6.48+O*6.19-F*2.91))
            flexor[1:2]=[end('UpperArm',E-D*5-O*8.15-F*.7),
                end('Forearm',E+D*3-O*7.85-F*1.1),end('Forearm',E+D*16-O*8.25+F*1.45)]
            flexor[4:5]=[end('Forearm',E+D*49-O*6.8+F*3.2),end('Radius',W-D*10-O*4+F*2.24)]
            extensor[2:3]=[end('Forearm',E+D+O*6.9-F*1.7),end('Radius',E+D*8+O*7.1-F*1.8),
                end('Radius',E+D*46+O*7.55-F*2.8)]
        link('Wrist flexor',arm,flexor,3.65,belly=3 if study>=5 else 0)
        link('Wrist extensor',arm,extensor,3.15,belly=3 if study>=5 else 0)
        for k,t in enumerate([20,28,36,44,52,60,68,76]):
            link(f'Interosseous band {k+1}',arm,[
                end('Radius',E+D*t+O*(5.2-.001*(t-42)**2)+F*4.6),
                end('Forearm',E+D*(t+7)-O*(5.1-.0017*(t-35)**2)-F*(2+t*.035))],.58,'Band')
        # Opposed, separate guide paths. Each terminal seat is on the
        # distal phalanx itself. Derive them from the same section axes
        # as the rigid links, so the fingertip never slides off a guide.
        def span(key,t,normal=0.):
            a,b=np.asarray(j[key+'.L'][1:])
            ray=unit(b-a)
            out=unit(O-ray*(O@ray))
            return a+(b-a)*t+out*normal
        for k in ['Little','Ring','Middle','Index','Thumb']:
            thumb=k=='Thumb'
            start='ThumbBase' if thumb else k
            depth=span(start,0.)@F
            digits=[start,'Thumb','ThumbTip'] if thumb else [k,k+'Mid',k+'Tip']
            for side,label in [(-1.,'flexor'),(1.,'extensor')]:
                wide=k=='Little' and side<0
                # Keep the five shared wrist guides inside the forearm
                # on palm turn and wrist flexion. The little-finger flexor
                # passes farther round the pisiform on the palm side.
                guided=study>=5 and side<0 and not thumb
                if study>=5:
                    offset=5.12 if k=='Little' else (5.31 if k=='Index' and side<0 else 5.6)
                    hooks=[end('Radius',W-D*9+F*(.296*depth)+O*(side*offset)),
                           end('Radius',W-D*1.7-O*5.2-F*2.4 if wide else W+O*side*5.21+F*(depth*.305)),
                           end('Hand',W+D*(6.3 if wide else 5.17)+F*(depth*.55)+O*((5.66 if wide else 3.52)*side))]
                    if wide:
                        hooks.insert(2,end('Hand',W+D*3-O*5.82-F*3.23))
                else:
                    hooks=[end('Radius',W-D*9+F*(.394*depth)+O*(side*5.6)),
                           end('Radius',W+O*side*(8.1 if wide else 6.35)+F*(depth*.48)),
                           end('Hand',W+D*5.17+F*(depth*.58)+O*((6.8 if wide else 3.52)*side))]
                if guided:
                    # Follow the inside of both bends when the fist closes.
                    if wide:
                        hooks.extend([end('Hand',span(k,0.)-D*4.85-O*1.9+F*.45),
                                      end('Hand',span(k,0.)-D*2.02-O*1.47-F*1.04)])
                    else:
                        hooks.append(end('Hand',span(k,0.)-D*1.52-O*1.74))
                    hooks.append(end(k,span(k,.11,-1.48)))
                elif not thumb:
                    hooks.append(end('Hand',span(k,0.)-D*2.21+O*(2.08*side)))
                # The dorsal cable passes over the knuckles instead of
                # pulling straight through the shaft when the hand closes.
                if thumb and side>0:hooks.append(end('Hand',W+D*6+O*2.35+F*10.7))
                for i,seg in enumerate(digits):
                    if side>0:hooks.append(end(seg,span(seg,.12,2.1 if not i else 1.8)))
                    if guided and i==0:
                        hooks.extend([end(seg,span(seg,.52,-1.27 if wide else -1.64)-F*(.54 if wide else 0.)),
                                      end(seg,span(seg,.91,-1.31 if wide else -1.62)),
                                      end(digits[1],span(digits[1],.13,-1.06 if wide else -1.4)-F*(.41 if wide else 0.))])
                    elif guided and i==1:
                        hooks.append(end(seg,span(seg,.52,-1.03 if wide else -1.45)-F*(.54 if wide else 0.)))
                    elif i<2:
                        hooks.append(end(seg,span(seg,.53,side*(1.9 if i==0 else 1.64))))
                        if side>0:hooks.append(end(seg,span(seg,.88,1.8)))
                    else:
                        # Carry each flexor over the distal head before it
                        # enters its fixed insertion. Little has a separate fit.
                        if study>=5 and side<0 and not wide:
                            hooks.append(end(seg,span(seg,.30,-1.62)))
                        hooks.append(end(seg,span(seg,.666,side*.686)))
                link(k+' '+label+' tendon',arm,hooks,.381 if side<0 else .312,'Tendon')
                # A forearm actuator terminates exactly where this tendon
                # starts. The routing guide turns with the rotating radius.
                i=['Little','Ring','Middle','Index','Thumb'].index(k)
                if side<0:
                    joint='Forearm'
                    startpt=E+D*(17.+i*2.71)-O*7.82+F*(-3.86+i*.794)
                else:
                    joint='Radius'
                    startpt=E+D*(14.15+i*2.69)+O*(6.303+.172*i)+F*(.47+i*.835)
                if study>=4:
                    # Inset the roots in the shallower forearm sections.
                    # These local attachments remain fixed through the turn.
                    if wide:startpt+=O*.548+F*.435
                    if thumb:startpt+=O*(.152 if side<0 else -.431)
                lane=E+D*(51+i*1.25)+O*side*(8.7+.56*np.sin(.8*i))+F*(-5.82+3.19*i)
                if study>=5:
                    if wide:lane+=O*1.04+F*.32
                    if thumb:
                        if side<0:lane+=O*1.12-F*.72
                        else:lane-=O*.86+F*2.3
                link(k+' '+label,arm,[end(joint,startpt),end(joint,lane),hooks[0]],1.54 if thumb else 1.76)
        link('Opponens',arm,[mount('Hand',W+D*5.21-O*1.98+F*5.8,W+D*4.62-O*1.36+F*5.79),
                 end('ThumbBase',span('ThumbBase',.78,-1.15))],1.53)
        link('Short thumb abductor',arm,[mount('Hand',W+D*5.6-O*4.57+F*6.92,W+D*6.23-O*1.71+F*6.93),
                 end('ThumbBase',span('ThumbBase',.67,-2.14)+F*1.8),end('Thumb',span('Thumb',.15,-1.01 if study>=5 else -1.16))],1.31)
        # Route the insertion over the second metacarpal head when the
        # index curls. The proximal belly retains its thumb attachment.
        dorsal=[end('ThumbBase',span('ThumbBase',.48,.73 if study>=5 else .8))]
        if study>=5:
            dorsal.extend([end('Hand',span('Index',0.)-D*6.65+F*.085+O*1.50),
                           end('Hand',span('Index',0.)-D*.8-F*.19+O*2.30)])
        else:
            dorsal.append(end('Hand',span('Index',0.)-D*4+F*.2+O*2.))
        dorsal.append(end('Index',span('Index',.167,1.207 if study>=5 else 1.3)))
        link('First dorsal interosseous',arm,dorsal,1.71)
        leg='Lower limb'
        if study>=4:
            # Guide the cords over the moving condyles and ankle. The two
            # anterior thigh insertions share the shin-mounted kneecap.
            link('Rectus femoris',leg,[end('Pelvis',[28,8.70,494]),end('Thigh',[31,14,450]),
                                        end('Thigh',[33,16.9,276]),end('Shin',[33,16.39,271.68])],9.2,belly=1)
            link('Vastus lateralis',leg,[end('Thigh',[42.5,3.47,450]),end('Thigh',[44.5,7,433]),
                                          end('Thigh',[44,8.5,359]),
                                          end('Thigh',[39,15.7,276]),end('Shin',[37,16.42,270.15])],6.9,belly=1)
            link('Patellar ligament',leg,[end('Shin',[33,17.19,258.2]),end('Shin',[33,11.93,249])],2.08,'Band')
            link('Biceps femoris',leg,[end('Pelvis',[17,-16.3,463]),end('Pelvis',[18,-19,454]),
                                        end('Thigh',[36,-10,345]),end('Thigh',[42,-3,273]),
                                        end('Shin',[44,-2.5,261]),end('Shin',[45,-3.14,249])],7.66,belly=1)
            link('Semitendinosus',leg,[end('Pelvis',[16,-16.82,463]),end('Pelvis',[16,-18,454]),
                                        end('Thigh',[24,-8,345]),end('Thigh',[22,-2.6,273]),
                                        end('Shin',[22,-1.5,256]),end('Shin',[24,1.10,247])],5.63,belly=1)
            link('Tibialis anterior',leg,[end('Shin',[39,9.05,248]),end('Shin',[39,8,105]),
                                          end('Shin',[34,9,50]),end('Foot',[31,13,35]),
                                          end('Foot',[27.2,18.55,30.8]),end('Foot',[28,22.17,25.99])],5.15)
            link('Gastrocnemius',leg,[end('Thigh',[34,-2.14,279]),end('Thigh',[34,-4,271]),
                                       end('Shin',[34,-5.7,261]),end('Shin',[34,-14,116])],9.2,belly=2)
            link('Achilles tendon',leg,[end('Shin',[34,-14,116]),end('Shin',[35,-9,54]),
                                          end('Foot',[35,-11.2,25.85])],2.02,'Tendon')
            from toe_cords import toe_cords
            toe_cords(link,end)
        else:
            link('Rectus femoris',leg,[end('Pelvis',[28,10,494]),end('Shin',[33,20.78,273])],9.2)
            link('Vastus lateralis',leg,[end('Thigh',[40,-1,450]),end('Thigh',[44,8.5,359]),
                                          end('Shin',[37,20.15,272])],6.9)
            link('Patellar ligament',leg,[end('Shin',[33,20.36,265]),end('Shin',[33,12,249])],2.08,'Band')
            link('Biceps femoris',leg,[end('Pelvis',[17,-19,463]),end('Thigh',[36,-10,345]),end('Shin',[44,-3,253])],7.66)
            link('Semitendinosus',leg,[end('Pelvis',[16,-17,463]),end('Thigh',[24,-8,345]),end('Shin',[24,4,247])],5.63)
            link('Tibialis anterior',leg,[end('Shin',[39,9,248]),end('Shin',[39,8,105]),end('Shin',[34,9,50]),end('Foot',[29,23,21])],5.15)
            link('Gastrocnemius',leg,[end('Thigh',[34,-8,279]),end('Shin',[34,-14,116])],9.2)
            link('Achilles tendon',leg,[end('Shin',[34,-14,116]),end('Foot',[35,-12,21])],2.02,'Tendon')
        if study>=5:
            from cervical import cervical
            cervical(link,end)
        else:
            link('Sternocleidomastoid','Trunk',[end('Chest',[6,22,629]),end('Head',[34,-12,726])],3.05)
        if study>=4:
            link('Pectoralis','Trunk',[end('Chest',[3,25.67,615]),end('Chest',[12,26,616]),
                end('Chest',[30,17,615]),end('Clavicle',[36.25,8.35,630.65]),
                end('UpperArm',S+D*3+O*1.1+F*7.4),end('UpperArm',S+D*10+O*4.25+F*3.96),
                end('UpperArm',S+D*14+O*2.85+F*4.67),end('UpperArm',S+D*20+O+F*4.43)],6.74,belly=1)
        else:
            link('Pectoralis','Trunk',[end('Chest',[5,25,613]),end('UpperArm',S+D*20+F*7)],6.74)
        if study<5:link('Erector spinae','Trunk',[end('Pelvis',[9,-20,485]),end('Chest',[8,-22,623])],4.4)
    return output
