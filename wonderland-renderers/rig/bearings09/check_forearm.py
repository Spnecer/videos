"""Independent forearm check on the two native lofts, in mm.

Use the FreeCAD Python with NumPy and SciPy, e.g.
  python -B check_forearm.py path/to/study-05 --json arm-check.json
The native document is copied to a temporary directory and never saved.
This is a numerical stationary-distance search for these particular smooth
lofts. It is not a general collision certificate for arbitrary CAD geometry.
"""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
             'NUMEXPR_NUM_THREADS', 'TBB_NUM_THREADS'):
    os.environ[name] = '1'
import sys
from pathlib import Path
if sys.platform == 'win32':
    bindir = str(Path(sys.executable).parent)
    dlls = os.add_dll_directory(bindir)
    sys.path.insert(0, bindir)
import FreeCAD as App
import Part
import argparse, hashlib, json, math, shutil, tempfile, sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares, brentq
from scipy.spatial import cKDTree

MIRROR = np.array([1., -1., 1.])


def xyz(vector):
    return np.array([vector.x, vector.y, vector.z])


def vector(a):
    return App.Vector(*(float(v) for v in a))


def absolute(obj):
    placement = obj.Placement
    while obj.getParentGeoFeatureGroup():
        obj = obj.getParentGeoFeatureGroup()
        placement = obj.Placement.multiply(placement)
    return placement


def world_shape(obj):
    shape = obj.Shape.copy()
    shape.Placement = absolute(obj)
    return shape


def lateral_face(body):
    if len(body.Faces) != 3 or len(body.Solids) != 1 or not body.isValid():
        raise ValueError('Expected a valid solid with one loft and two caps')
    face = max(body.Faces, key=lambda x: x.Area)
    if not np.allclose(face.ParameterRange, [0., 1., 0., 1.]):
        raise ValueError('Unexpected parameter domain on the shaft')
    return face


def evaluate(face, u, v):
    # Closed circumferential seam and bounded axial coordinate.
    u = float(u % 1.)
    v = float(np.clip(v, 0., 1.))
    return xyz(face.valueAt(u, v)), xyz(face.normalAt(u, v))


def cloud(face):
    # Sample the ends more densely. Use this only to initialize the solve.
    U = np.arange(48) / 48.
    V = np.unique(np.r_[np.linspace(.001, .14, 21), np.linspace(.14, .86, 51),
                        np.linspace(.86, .999, 21)])
    uv = np.stack(np.meshgrid(U, V), axis=-1).reshape(-1, 2)
    result = np.array([evaluate(face, *pair) for pair in uv])
    return uv, result[:, 0], result[:, 1]


def rotation_matrix(axis, angle):
    x, y, z = axis
    skew = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
    theta = math.radians(angle)
    return np.eye(3) + math.sin(theta)*skew + (1.-math.cos(theta))*(skew @ skew)


class Forearm:
    def __init__(self, doc, schema, side):
        self.schema = schema
        self.side = side
        self.unit = float(schema['unitMM'])
        key = 'Radius.' + side
        self.pivot = self.unit * MIRROR * schema['joints'][key][1]
        name, axis, low, high = schema['controls'][key][0]
        if (name, low, high) != ('Palm turn', -78, 78):
            raise ValueError('Expected the study-04 palm control')
        # The design-to-CAD map is a reflection. Axial vectors change sign.
        axis = -MIRROR * axis
        self.axis = axis / np.linalg.norm(axis)
        radius = doc.getObject('BoneRadius' + side)
        ulna = doc.getObject('BoneUlna' + side)
        control = 'Radius' + side + 'Palmturn'
        setattr(doc.Motion, control, 0.)
        doc.recompute()
        self.a = world_shape(radius)
        self.b = world_shape(ulna)
        self.af = lateral_face(self.a)
        self.bf = lateral_face(self.b)
        self.uva, self.pa, self.na = cloud(self.af)
        self.uvb, self.pb, self.nb = cloud(self.bf)
        self.tree = cKDTree(self.pb)
        error = 0.
        for angle in (-78, 78, 0):
            setattr(doc.Motion, control, angle)
            doc.recompute()
            surface = lateral_face(world_shape(radius))
            fixed = lateral_face(world_shape(ulna))
            for u, v in ((.05, .02), (.32, .62), (.89, .97)):
                R = rotation_matrix(self.axis, angle)
                p = evaluate(self.af, u, v)[0]
                pred = self.pivot + R @ (p - self.pivot)
                error = max(error, np.linalg.norm(pred - evaluate(surface, u, v)[0]),
                            np.linalg.norm(evaluate(self.bf, u, v)[0] - evaluate(fixed, u, v)[0]))
        if error > 1.e-6:
            raise ValueError('Native placement does not match the analytic hinge')
        self.placement_error = float(error)

    def coordinates(self, p):
        # Shared rest-frame design units mirrored onto the left-arm convention.
        layout = self.schema['landmarks']
        q = p * MIRROR / self.unit
        if self.side == 'R':
            q[0] *= -1.
        return np.array([layout['down'], layout['out'], [0., 1., 0.]]) @ (q - layout['elbow'])

    def posed(self, angle):
        a = self.a.copy()
        a.rotate(vector(self.pivot), vector(self.axis), float(angle))
        return a

    def seeds(self, R):
        p = self.pivot + (self.pa - self.pivot) @ R.T
        n = self.na @ R.T
        dist, k = self.tree.query(p, workers=1)
        aligned = np.einsum('ij,ij->i', n, self.nb[k]) < -.45
        v = self.uva[:, 1]
        for lo, hi in ((0., .18), (.18, .86), (.86, 1.)):
            rows = np.flatnonzero(aligned & (v >= lo) & (v < hi))
            if not len(rows):
                continue
            i = rows[dist[rows].argmin()]
            j = k[i]
            yield np.r_[self.uva[i], self.uvb[j], (self.pb[j] - p[i]) @ n[i]]

    def stationary(self, R, seed):
        # Solve q-p = d*nA, nB = -nA. Negative d is local penetration.
        # This finds a facing interior extremum even if the kernel's
        # edge-based search selects a different part of a long spline.
        def residual(x):
            p, n = evaluate(self.af, x[0], x[1])
            q, m = evaluate(self.bf, x[2], x[3])
            p = self.pivot + R @ (p - self.pivot)
            n = R @ n
            return np.r_[q-p-x[4]*n, (n+m)*6.]
        fit = least_squares(residual, seed, method='lm', max_nfev=45,
                            xtol=2.e-11, gtol=2.e-11, ftol=2.e-11)
        x = fit.x
        if (np.linalg.norm(fit.fun) > 2.e-6 or
                not (0. < x[1] < 1. and 0. < x[3] < 1.)):
            return None
        x[0] %= 1.
        x[2] %= 1.
        return x

    def normal_record(self, angle, x):
        R = rotation_matrix(self.axis, angle)
        p = self.pivot + R @ (evaluate(self.af, x[0], x[1])[0] - self.pivot)
        q = evaluate(self.bf, x[2], x[3])[0]
        return dict(signedMM=float(x[4]), radiusUV=x[:2].tolist(), ulnaUV=x[2:4].tolist(),
                    radiusMM=p.tolist(), ulnaMM=q.tolist(), ulnaDownOutForward=self.coordinates(q).tolist())

    def at(self, angle):
        R = rotation_matrix(self.axis, angle)
        candidates = [self.stationary(R, seed) for seed in self.seeds(R)]
        valid = [x for x in candidates if x is not None]
        native = float(self.posed(angle).distToShape(self.b)[0])
        entry = dict(deg=angle, kernelMM=native, signedMM=native)
        if valid:
            x = min(valid, key=lambda y: y[4])
            entry['normal'] = self.normal_record(angle, x)
            entry['signedMM'] = min(native, float(x[4]))
        return entry

    def validate(self, row):
        a = self.posed(row['deg'])
        common = a.common(self.b)
        seam = a.section(self.b)
        result = dict(angle=row['deg'], sharedMM3=float(common.Volume),
                      solids=len(common.Solids), intersectionLengthMM=float(seam.Length))
        if row.get('normal') and row['normal']['signedMM'] < 0:
            witness = np.mean([row['normal']['radiusMM'], row['normal']['ulnaMM']], axis=0)
            result['sharedMidpoint'] = all(shape.isInside(vector(witness), 1.e-6, True)
                                            for shape in (a, self.b))
        return result

    def onset(self, lo, hi):
        data = lo['normal']
        seed = np.array(data['radiusUV'] + data['ulnaUV'] + [data['signedMM']])
        def gap(angle):
            val = self.stationary(rotation_matrix(self.axis, angle), seed)
            if val is None:
                raise RuntimeError('Lost opposing normals during contact refinement')
            return float(val[4])
        return brentq(gap, lo['deg'], hi['deg'], xtol=1.e-8)

    def run(self, step, quick=False):
        # Turn is six seconds at 24 keys/s plus the final closing key.
        frames = [round(78.*math.sin(math.tau*i/144.), 10) for i in range(145)]
        angles = sorted(set(frames + [float(d) for d in range(-78, 79, step)] + [78.]))
        if quick:
            angles = sorted({-78., frames[106], -76., -74., -72., -70., -60., -45., 0., 45., 78.})
        rows = [self.at(angle) for angle in angles]
        worst = min(rows, key=lambda r: r['signedMM'])
        lookup = {r['deg']: r['signedMM'] for r in rows}
        contacts = None if quick else [i+1 for i, d in enumerate(frames) if lookup[d] < -1.e-6]
        zeroes = [self.onset(a, b) for a, b in zip(rows, rows[1:])
                  if a['signedMM'] < -1.e-6 and b['signedMM'] > 1.e-6]
        confirmed = self.validate(worst)
        print(self.side, 'angle', worst['deg'], 'signed mm', round(worst['signedMM'], 7),
              'kernel mm', round(worst['kernelMM'], 7), 'boolean', confirmed,
              'turn hits', contacts, 'contact angle', zeroes, flush=True)
        return dict(placementErrorMM=self.placement_error, turnOverlapFrames=contacts,
                    minimum=worst, verification=confirmed, contactAtDeg=zeroes, sweep=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--json', type=Path, help='optional new output file')
    parser.add_argument('--quick', action='store_true', help='11 diagnostic angles only, omits complete Turn')
    parser.add_argument('--step', type=int, default=1, help='additional grid spacing in degrees for full runs')
    args = parser.parse_args()
    if not 1 <= args.step <= 156:
        parser.error('step must be in 1..156')
    folder = args.folder.resolve()
    model, schema_path = folder/'Mechanism-06.FCStd', folder/'frames.json'
    if not model.is_file():model=folder/'Mechanism-05.FCStd'
    if not model.is_file():model=folder/'Mechanism-04.FCStd'
    schema = json.loads(schema_path.read_bytes())
    report = dict(sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (model, schema_path)},
                  freecad=App.Version()[:3], step=args.step, quick=args.quick, sides={})
    with tempfile.TemporaryDirectory(prefix='arm-clearance-') as tmp:
        target = Path(tmp)/model.name
        shutil.copyfile(model, target)
        doc = App.openDocument(str(target))
        try:
            for side in ('L', 'R'):
                report['sides'][side] = Forearm(doc, schema, side).run(args.step, args.quick)
        finally:
            App.closeDocument(doc.Name)
    if args.json:
        with args.json.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, indent=1, allow_nan=False)
    return int(any(s['minimum']['signedMM'] <= 1.e-6 or
                   abs(s['verification']['sharedMM3']) > 1.e-6 or
                   s['verification']['intersectionLengthMM'] > 1.e-6 for s in report['sides'].values()))


if __name__ == '__main__':
    sys.exit(main())
