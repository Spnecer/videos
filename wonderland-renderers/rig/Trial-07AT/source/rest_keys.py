"""Explicit glTF rest channels for players retaining transforms between clips.

Only fill missing translation, rotation or scale tracks. Never replace authored
samples or the independent subframe clocks of the chain. Equal rest tracks use
one sampler in an action and share accessors between actions.
"""
import math
import struct

DEFAULT = {'translation': (0., 0., 0.), 'rotation': (0., 0., 0., 1.), 'scale': (1., 1., 1.)}


def keys(clip):
    targets = [(c['target']['node'], c['target']['path']) for c in clip['channels']]
    if len(set(targets)) != len(targets):
        raise ValueError(f"duplicate channel in {clip['name']}")
    return set(targets)


def rest(node, path):
    if 'matrix' in node or path not in DEFAULT:
        raise ValueError(f"unexpected animation target {node['name']}/{path}")
    values = tuple(node.get(path, DEFAULT[path]))
    if len(values) != len(DEFAULT[path]) or not all(map(math.isfinite, values)):
        raise ValueError(f"bad bind transform {node['name']}/{path}")
    if path == 'rotation' and abs(sum(x*x for x in values)-1.) > 1.e-5:
        raise ValueError(f"bad bind rotation {node['name']}")
    return values


def complete(g, buf, additional=()):
    """Fill omitted local channels in a self-contained, float-aligned GLB."""
    if len(buf) % 4:
        raise ValueError('unaligned GLB buffer')
    clips = g.get('animations', [])
    authored = [keys(a) for a in clips]
    required = set(additional).union(*authored)
    outputs = {}
    clocks = {}
    count = 0

    def append(values, dims):
        raw = struct.pack('<%df' % len(values), *values)
        index = len(g['accessors'])
        item = dict(bufferView=len(g['bufferViews']), componentType=5126,
                    type='SCALAR' if dims == 1 else 'VEC%d' % dims, count=len(values)//dims)
        if dims == 1:
            item.update(min=[min(values)], max=[max(values)])
        g['accessors'].append(item)
        g['bufferViews'].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(raw)))
        buf.extend(raw)
        return index

    for clip, present in zip(clips, authored):
        missing = sorted(required - present)
        if not missing:
            continue
        end = max(g['accessors'][s['input']]['max'][0] for s in clip['samplers'])
        if end <= 0 or not math.isfinite(end):
            raise ValueError('invalid duration')
        if end not in clocks:
            clocks[end] = append((0., end), 1)
        samplers = {}
        for node, path in missing:
            value = rest(g['nodes'][node], path)
            # Scale schedules are deliberately authored on every clip by props().
            if path == 'scale':
                raise ValueError('missing explicit prop scale')
            if value not in outputs:
                outputs[value] = append(value * 2, len(value))
            if value not in samplers:
                samplers[value] = len(clip['samplers'])
                clip['samplers'].append(dict(input=clocks[end], output=outputs[value], interpolation='LINEAR'))
            clip['channels'].append(dict(sampler=samplers[value], target=dict(node=node, path=path)))
            count += 1
        if keys(clip) != required:
            raise ValueError('incomplete reset')
    if g.get('buffers'):
        g['buffers'][0]['byteLength'] = len(buf)
    return count

def assembled(source, destination):
    """Prepare a separate browser copy after the adaptive chain pass.

    The refinement and fitting checks use the sparse source readers. The
    browser can change actions without an intermediate reset or re-import.
    Neither the Blender source file nor intermediate measurements are edited.
    """
    import json
    from pathlib import Path
    from shutil import copyfile
    source, destination = Path(source), Path(destination)
    if not source.is_dir():
        raise FileNotFoundError(source)
    destination.mkdir(parents=True, exist_ok=False)
    for name in ('Alice', 'Rabbit'):
        raw = (source / (name+'.glb')).read_bytes()
        magic, version, size, length, kind = struct.unpack_from('<4sIII4s', raw)
        if (magic, version, size, kind) != (b'glTF', 2, len(raw), b'JSON'):
            raise ValueError(f'{name} GLB header')
        g = json.loads(raw[20:20+length])
        payload, tag = struct.unpack_from('<I4s', raw, 20+length)
        buf = bytearray(raw[28+length:])
        if tag != b'BIN\0' or payload != len(buf) or g['buffers'] != [{'byteLength': payload}]:
            raise ValueError(f'{name} binary length')
        count = complete(g, buf)
        if complete(g, buf) or not buf.startswith(raw[28+length:]):
            raise ValueError(f'{name} non-idempotent reset pass or changed key data')
        header = json.dumps(g, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
        header += b' '*(-len(header) % 4)
        with (destination / (name+'.glb')).open('xb') as f:
            f.write(struct.pack('<4sIII4s', b'glTF', 2, 28+len(header)+len(buf), len(header), b'JSON'))
            f.write(header)
            f.write(struct.pack('<I4s', len(buf), b'BIN\0'))
            f.write(buf)
        copyfile(source / (name+'.json'), destination / (name+'.json'))
        print(name, count, 'rest channels,', len(buf)-payload, 'additional binary bytes')


if __name__ == '__main__':
    import sys
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python rest_keys.py <refined actor directory> <new directory>')
    assembled(*sys.argv[1:])
