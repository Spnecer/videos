"""Neck and trunk tendons in the three-axis mechanical puppet.
Each rest-space guide follows a named frame. All distances are in rig units.
"""
def cervical(link,end):
    link('Sternocleidomastoid','Trunk',[
        end('Chest',[5.697,22.58,629.025]),end('Chest',[3.31,20.08,635.19]),end('Chest',[4.93,15.92,641.83]),
        end('Neck',[8.46,10.48,648.2]),end('Neck',[10.77,2.52,678.3]),
        end('Neck',[11.35,1.31,686.84]),end('Head',[11.92,.17,692.2]),end('Head',[11.85,.35,699.2]),
        end('Head',[13.92,-1.1,704.5]),end('Head',[28.83,-10.7,718.7]),end('Head',[32.47,-11.58,727.61])],2.42,belly=3)
    # Anchor the restraints on the upper surface of the cup. Their upper
    # guides turn with the shaft and leave room for the retaining lip.
    for name,y in [('Anterior atlas band',1.),('Posterior atlas band',-1.)]:
        link(name,'Trunk',[
            end('Neck',[3.64,2.04*y,687.42]),end('Neck',[5.76,3.15*y,690.16]),
            end('Head',[5.61,3.11*y,696.54]),end('Head',[2.17,1.08*y-.23,697.65])],.32,'Band')
    link('Suboccipital','Trunk',[
        end('Neck',[3.81,-11.66,679.83]),end('Neck',[5.51,-10.04,685.74]),
        end('Head',[6.06,-8.93,698.47]),end('Head',[5.32,-8.49,710.48]),
        end('Head',[2.8,-6.71,713.18])],1.53,belly=1)
    link('Erector spinae','Trunk',[
        end('Pelvis',[9.,-22.38,485.]),end('Pelvis',[10.8,-23.9,489.]),end('Pelvis',[11.94,-19.77,528.]),
        end('Spine',[11.,-21.54,558.]),end('Chest',[11.5,-25.1,607.]),
        end('Chest',[8.67,-23.9,623.54]),end('Chest',[6.23,-20.6,624.73])],4.03,belly=3)
