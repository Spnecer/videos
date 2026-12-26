"""Fitted, turned armholes in the Rabbit's underlayers, in ungraded coordinates."""
from collections import Counter
import numpy as np


def cut(vertices, faces, vest=False):
    """Clip the two openings symmetrically. Keep the chain slot and trims intact."""
    c, h, r, exponent = (349., 45.5, 38., 2.8) if vest else (350., 46., 34., 2.7)
    v = list(np.asarray(vertices, dtype=float).reshape(-1, 3))

    def level(p):
        x, f, z = p
        # The vest is further out from the body than the undershirt.
        # Give the front arm extra travel when reaching across the chest.
        # Blend back into the original shape at the neck and underarm.
        extra = 17.1 if vest else 6.0
        reach = extra * np.exp(-1.6 * ((z - 355.) / 43.) ** 4) if f > 0 else 0.
        outline = abs((z - c) / h) ** exponent + abs(f / (r + reach)) ** exponent - 1.
        edge = ((28.8 if vest else 25.) - abs(x)) / 25.
        # A rounded transition where the cut turns back toward the neck.
        return .5 * (outline + edge + np.hypot(outline - edge, .086))

    field = [level(q) for q in v]
    # Snap the contour through very close mesh corners rather than cutting
    # a sliver of fabric on each incident edge.
    field = [x if abs(x) > .016 else 0. for x in field]
    rim = {i for i, d in enumerate(field) if not d}
    cache = {}

    def boundary(i, j):
        if not field[i]:
            return i
        if not field[j]:
            return j
        key = min(i, j), max(i, j)
        if key not in cache:
            a, b = (v[i], v[j]) if field[i] > 0 else (v[j], v[i])
            for _ in range(23):
                p = (a + b) * .5
                if level(p) > 0:
                    a = p
                else:
                    b = p
            cache[key] = len(v)
            rim.add(len(v))
            v.append((a + b) * .5)
        return cache[key]

    panels = []
    for face in faces:
        if max(field[k] for k in face) <= 0.:
            continue
        row = []
        for i, j in zip(face, face[1:] + face[:1]):
            if field[i] >= 0.:
                row.append(i)
            if field[i] * field[j] < 0.:
                row.append(boundary(i, j))
        assert len(row) >= 3 and len(row) == len(set(row))
        panels.append(row)
    # Each edge is shared and each folded rim is connected to its panel.
    counts = Counter(tuple(sorted((i, j))) for f in panels for i, j in zip(f, f[1:] + f[:1]))
    assert max(counts.values()) == 2
    border = [(i, j) for f in panels for i, j in zip(f, f[1:] + f[:1])
              if i in rim and j in rim and counts[tuple(sorted((i, j)))] == 1]
    ends = Counter(k for e in border for k in e)
    assert min(ends.values()) == max(ends.values()) == 2
    forward = dict(border)
    loops = []
    while forward:
        start = i = next(iter(forward))
        ring = []
        while True:
            ring.append(i)
            i = forward.pop(i)
            if i == start:
                break
        loops.append(ring)
    assert len(loops) == 2 and len(loops[0]) == len(loops[1]) > 50
    centers = [np.mean([v[i][0] for i in r]) for r in loops]
    assert abs(sum(centers)) < 1.e-4 and centers[0] * centers[1] < 0
    prev = {i: i for i in ends}
    turns = []
    for inset, lift in ((.46, .22), (.79, .04), (.66, -.41)):
        new = {}
        for i in ends:
            x, f, z = v[i]
            offset = np.array([0., f, z - c])
            offset *= -inset / np.linalg.norm(offset)
            offset[0] = np.sign(x) * lift
            new[i] = len(v)
            v.append(v[i] + offset)
        turns.extend([prev[j], prev[i], new[i], new[j]] for i, j in border)
        prev = new
    used = sorted({i for face in panels + turns for i in face})
    remap = {i: k for k, i in enumerate(used)}
    cells = [[remap[i] for i in face] for face in panels + turns]
    return np.array([v[i] for i in used]), cells, len(panels)


def fit(part, vertices, faces, fabric, binding):
    v, cells, split = cut(vertices, faces, part.name == 'Waistcoat')
    start = len(part.f)
    part.add(v, cells, fabric)
    if binding not in part.slots:
        part.slots.append(binding)
    slot = part.slots.index(binding)
    for i in range(start + split, len(part.f)):
        part.m[i] = slot
