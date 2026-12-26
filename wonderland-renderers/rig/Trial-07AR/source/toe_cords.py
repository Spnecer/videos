"""Mirrored toe cable routes for study 04. All coordinates in design units."""
def toe_cords(link, end):
    # Lateral stations of the metatarsal seat, common hinge and distal shaft.
    # Last four ordinates put each end just inside its own solid.
    seats = (
        ('Hallux', 26.26, 23.84, 24.67, 54.52, 19.89, 17.65, 16.14, 13.51),
        ('Toe II', 30.77, 29.57, 29.92, 56.26, 19.66, 17.84, 15.76, 14.20),
        ('Toe III',35.18, 35.10, 35.09, 55.55, 19.66, 17.84, 15.73, 14.24),
        ('Toe IV', 39.66, 40.63, 40.27, 54.83, 19.66, 17.84, 15.72, 14.30),
        ('Toe V',  44.04, 45.97, 45.27, 54.12, 19.65, 17.84, 15.67, 14.29),
    )
    for i, (name, rear, hinge, tip, reach, top, base, nail, pad) in enumerate(seats):
        # The plantar path runs slightly inboard of the two outer joints
        # where the sole curves upwards. Guides on opposite sides of the
        # hinge belong to different frames so the span changes with flexion.
        lane = hinge + (1.45, 0., 0., 0., -.65)[i]
        link(name+' dorsal cord', 'Lower limb', [
            end('Foot', [rear, 28.5, top]),
            end('Foot', [.66*rear+.34*hinge, 31.7, 20.5]),
            end('Foot', [hinge, 37.2, 17.85 if not i else 17.25]),
            end('Toes', [hinge, 42., 17.30 if not i else 16.75]),
            end('Toes', [tip, reach-2.2, 18.0 if not i else 17.25]),
            end('Toes', [tip, reach, nail]),
        ], .30 if not i else .26, 'Tendon')
        link(name+' plantar cord', 'Lower limb', [
            end('Foot', [rear, 28.5, base]),
            end('Foot', [.55*rear+.45*lane, 31.7, 14.45]),
            end('Foot', [lane, 37.65, 11.96 if i == 4 else 11.8]),
            end('Foot', [lane, 39.35, 11.75 if i == 4 else 11.5]),
            end('Toes', [lane, 43.1, 12.10 if not i else 11.98]),
            end('Toes', [tip, reach-2.2, 12.28 if not i else 12.62]),
            end('Toes', [tip, reach, pad]),
        ], .27 if not i else .24, 'Tendon')
