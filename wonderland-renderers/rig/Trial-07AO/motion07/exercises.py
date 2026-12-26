"""Rebuild the two additional Rabbit performances from the joint table."""
from pathlib import Path
import argparse
import json
import numpy as np
from performances import clip, steps, drill

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', nargs='?', help='Optional path for a new JSON file')
    options = parser.parse_args()
    actor = json.loads((Path(__file__).resolve().parents[1] / 'Rabbit.json').read_bytes())
    joints = {k: (p, np.asarray(h), np.asarray(t)) for k, (p, h, t) in actor['joints'].items()}
    rebuilt = {}
    for name, seconds, make in [('steps', 8, steps), ('drill', 6, drill)]:
        result = clip('Rabbit', name, seconds, make, (joints, actor['controls'], None))
        assert not result['clipping']
        source = actor['exercises'][name]
        assert source['seconds'] == seconds
        assert len(result['poses']) == len(source['poses']) == seconds * 24 + 1
        worst = 0.
        for x, y in zip(result['poses'], source['poses']):
            assert x.keys() == y.keys()
            for bone in x:
                worst = max(worst, float(np.max(np.abs(np.asarray(x[bone]) - y[bone]))))
        print(name, len(result['poses']), 'frames, largest control deviation', worst)
        assert worst < .00002
        rebuilt[name] = dict(seconds=seconds, poses=result['poses'])
    if options.out:
        with open(options.out, 'x', encoding='utf-8') as out:
            json.dump(rebuilt, out, separators=(',', ':'), allow_nan=False)
            out.write('\n')

if __name__ == '__main__':
    main()
