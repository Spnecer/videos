"""Schematic lines of action. Origin, intermediate guides and insertion are each
specified in a rigid body's rest frame. This model does not simulate muscle forces.
"""
import numpy as np
from axes import unit
def attachments(schema):
    j=schema['joints']
    m={k:np.asarray(p) for k,p in schema['landmarks'].items()}
    output=[]
    D=m['down'];O=m['out'];F=np.array([0,1,0])
    S,E,W=m['shoulder'],m['elbow'],m['wrist']
    for s,l in ((1,'.L'),(-1,'.R')):
        mirror=np.array([s,1,1])
        def end(b,pt):return [b+l if b+l in j else b,(np.asarray(pt)*mirror).round(6).tolist()]
        def link(name,region,pts,width,kind='Muscle',belly=0):
            output.append(dict(name=name+l,region=region,anchors=pts,r=width,kind=kind,belly=belly))
        arm='Upper limb'
        link('Anterior deltoid',arm,[end('Clavicle',S-O*9+F*7-[0,0,-8]),end('UpperArm',S+D*43+O*6+F*1)],6.5)
        link('Posterior deltoid',arm,[end('Scapula',S-O*12-F*12+[0,0,1]),end('UpperArm',S+D*41+O*6-F*2)],6.4)
        link('Biceps',arm,[end('Scapula',S-O*5+F*9),end('Radius',E+D*13+O*4.5+F*4.25)],6)
        link('Brachialis',arm,[end('UpperArm',S+D*47-O*1.9+F*6),end('Forearm',E+D*11-O*4+F*2)],3.7)
        link('Triceps',arm,[end('UpperArm',S+D*12-F*7.9),end('Forearm',E-O*4-F*8.15)],5.65)
        link('Brachioradialis',arm,[end('UpperArm',E-D*25+O*5),end('Radius',E+D*53+O*7.6+F*7),
                                    end('Radius',W-D*4+F*6)],3.6)
        link('Pronator teres',arm,[end('UpperArm',E-D*4-O*7+F*4.3),end('Radius',E+D*46+O*6+F*7.5)],3.1)
        link('Pronator quadratus',arm,[end('Forearm',W-D*15-O*2-F*3.1),end('Radius',W-D*12+O*4+F*4.9)],2.8)
        link('Wrist flexor',arm,[end('UpperArm',E-D*6-O*7+F*2),end('Forearm',E+D*49-O*8+F*3.5),
                                 end('Radius',W-O*6+F*3),end('Hand',W+D*10-O*3+F*4)],3.65)
        link('Wrist extensor',arm,[end('UpperArm',E-D*5+O*7-F*1),end('Forearm',E+D*46+O*8-F*3.25),
                                   end('Radius',W+O*5.2+F*2),end('Hand',W+D*11+O*3+F*3)],3.15)
        for k,t in enumerate([20,28,36,44,52,60,68,76]):
            link(f'Interosseous band {k+1}',arm,[
                end('Radius',E+D*t+O*(5.2-.001*(t-42)**2)+F*4.6),
                end('Forearm',E+D*(t+7)-O*(5.1-.0017*(t-35)**2)-F*(2+t*.035))],.58,'Band')
        # Tendons, the fingertip and the wrist follow different rigid frames.
        for k,depth in zip(['Little','Ring','Middle','Index'],[-10,-4,3.5,10.6]):
            hooks=[end('Hand',W+D*8+F*depth*.57-O*3),end('Hand',W+D*24+F*depth-O*3)]
            for seg in [k,k+'Mid',k+'Tip']:
                hooks.append(end(seg,np.array(j[seg+'.L'][2])-O*2.15))
            link(k+' flexor tendon',arm,hooks,.54,'Tendon')
        leg='Lower limb'
        link('Rectus femoris',leg,[end('Pelvis',[28,10,494]),end('Shin',[33,16.3,273])],9.2)
        link('Vastus lateralis',leg,[end('Thigh',[40,-1,450]),end('Thigh',[44,8.5,359]),
                                      end('Shin',[37,16,272])],6.9)
        link('Patellar ligament',leg,[end('Shin',[33,16,265]),end('Shin',[33,12,249])],2.08,'Band')
        link('Biceps femoris',leg,[end('Pelvis',[17,-19,463]),end('Thigh',[36,-10,345]),end('Shin',[44,-3,253])],7.66)
        link('Semitendinosus',leg,[end('Pelvis',[16,-17,463]),end('Thigh',[24,-8,345]),end('Shin',[24,4,247])],5.63)
        link('Tibialis anterior',leg,[end('Shin',[39,9,248]),end('Shin',[39,8,105]),end('Shin',[34,9,50]),end('Foot',[29,23,21])],5.15)
        link('Gastrocnemius',leg,[end('Thigh',[34,-8,279]),end('Shin',[34,-14,116])],9.2)
        link('Achilles tendon',leg,[end('Shin',[34,-14,116]),end('Foot',[35,-12,21])],2.02,'Tendon')
        link('Sternocleidomastoid','Trunk',[end('Chest',[6,22,629]),end('Head',[34,-12,726])],3.05)
        link('Pectoralis','Trunk',[end('Chest',[5,25,613]),end('UpperArm',S+D*20+F*7)],6.74)
        link('Erector spinae','Trunk',[end('Pelvis',[9,-20,485]),end('Chest',[8,-22,623])],4.4)
    return output
