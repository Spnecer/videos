"""Blender headless acceptance test. Run only on a fresh factory scene.

blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 \
    -P check_import.py -- Rabbit.glb Alice.glb
"""
from pathlib import Path
import math
import runpy
import sys
import bpy

helper = runpy.run_path(str(Path(__file__).with_name('select_clip.py')))
switch = helper['select_clip']
env = switch.__globals__
scene = bpy.context.scene


def check(ok, why):
    if not ok:
        raise AssertionError(why)


def import_actor(path):
    was = set(bpy.data.objects)
    result = bpy.ops.import_scene.gltf(filepath=str(Path(path).resolve()))
    check('FINISHED' in result, 'glTF import failed')
    added = set(bpy.data.objects) - was
    rigs = [o for o in added if o.type == 'ARMATURE']
    check(len(rigs) == 1, 'Expected one imported armature')
    rig = rigs[0]
    pieces = {o.get('piece'): o for o in added if o.get('piece')}
    animated = [o for o in added if o.animation_data and o.animation_data.nla_tracks]
    check(set(animated) <= {rig, *rig.children_recursive}, 'Animated owner outside its armature')
    print('IMPORTED', Path(path).name, rig.name, len(pieces), 'pieces', len(animated),
          'NLA owners', len(rig.animation_data.nla_tracks), 'clips', flush=True)
    return rig, pieces, animated


def ptr(item):
    return item.as_pointer() if item is not None else 0


def pair(data):
    return ptr(data.action), ptr(getattr(data, 'action_slot', None))


def signature(actor, include_state=True):
    def entry(o):
        d = o.animation_data
        return (ptr(o), pair(d) if include_state else (), d.use_nla,
                tuple((ptr(t), t.name, t.mute if include_state else None, t.lock, t.is_solo,
                       tuple((ptr(s), pair(s), s.frame_start, s.frame_end) for s in t.strips))
                      for t in d.nla_tracks))
    return sorted(map(entry, actor[2]))


def select(o):
    for other in bpy.context.selected_objects:
        other.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def frame(at):
    scene.frame_set(math.floor(at), subframe=at - math.floor(at))


def positions(actor):
    dg = bpy.context.evaluated_depsgraph_get()
    rig = actor[0].evaluated_get(dg)
    return [(rig.matrix_world @ b.head).copy() for b in rig.pose.bones] + [
        o.evaluated_get(dg).matrix_world.translation.copy() for o in actor[2]]


def error(before, after):
    return max((a-b).length for a,b in zip(before, after))


def active(actor, name):
    for o in actor[2]:
        d = o.animation_data
        check(not d.action and d.use_nla and [t.name for t in d.nla_tracks if not t.mute] == [name],
              f'Mismatched switch {o.name} {name}')


def reject(call, exc=ValueError):
    old = [signature(a) for a in actors]
    try:
        call()
    except exc as e:
        print('EXPECTED', type(e).__name__, str(e), flush=True)
    else:
        raise AssertionError('Expected refusal')
    check([signature(a) for a in actors] == old, 'Failure changed another state')


def bad_inputs():
    # Deliberately break a single hardware track, never its attached action.
    obj = r1[1]['Chain link 17']
    t = obj.animation_data.nla_tracks['portrait']
    select(obj)
    reject(lambda: switch('does-not-exist'))
    reject(lambda: switch('portrait', bpy.data.objects['Cube']))
    old = t.name
    try:
        t.name = 'portrait_split'
        reject(lambda: switch('portrait'))
    finally:
        t.name = old
    try:
        t.lock = False
        reject(lambda: switch('portrait'))
    finally:
        t.lock = True
    # Deliberately fail after several writes, exercising slot-aware rollback.
    real = env['_activate']
    calls = []
    def fail(ad, name):
        real(ad, name)
        calls.append(True)
        if len(calls) == 4:
            raise RuntimeError('Test failure after four switches')
    try:
        env['_activate'] = fail
        reject(lambda: switch('portrait'), RuntimeError)
        check(len(calls) == 4, 'Failed before injected exception')
    finally:
        env['_activate'] = real


def world_chain(actor, clip, at, visible):
    frame(at)
    dg = bpy.context.evaluated_depsgraph_get()
    rig, pieces, _ = actor
    r = rig.evaluated_get(dg)
    inv = r.matrix_world.inverted()
    mm = scene.unit_settings.scale_length * 1000.
    local = lambda name: inv @ pieces[name].evaluated_get(dg).matrix_world
    ids = ['Chain stop', *(f'Chain link {i:02}' for i in range(1, 40)), 'Jump ring']
    rest = [local(name) for name in ids]
    scales = [max(abs(v) for v in m.to_scale()) for m in rest]
    for name in ('Pocket watch', 'Waistcoat clasp'):
        scales.append(max(abs(v) for v in local(name).to_scale()))
    if not visible:
        check(max(scales) < 1.e-4, f'{clip} f{at} failed stow, scale {max(scales)}')
        return
    check(min(scales) > .999, f'{clip} f{at} stale hidden scale {min(scales)}')
    p = [m.translation.copy() for m in rest]
    worst = max((abs((b-a).length * mm-10.22), j) for j,(a,b) in enumerate(zip(p,p[1:])))
    print('PITCH', clip, at, 'mm error/index', worst, flush=True)
    check(worst[0] < .05, f'{clip} f{at} pitch error {worst}')
    return p[-1]*mm


def play(actor, name, chosen, fixed):
    select(chosen)
    frame(97)
    state = [(signature(a), positions(a)) for a in fixed]
    stamp = scene.frame_current, scene.frame_subframe, scene.frame_start, scene.frame_end
    first, last = switch(name)
    check(stamp == (scene.frame_current, scene.frame_subframe, scene.frame_start, scene.frame_end),
          'Changed global playback controls')
    active(actor, name)
    for (sig,before), other in zip(state, fixed):
        check(signature(other) == sig and error(before, positions(other)) < .000002,
              f'Changed another actor during {name}')
    return first,last


def main():
    global actors, r1
    check(not any(o.type == 'ARMATURE' for o in scene.objects) and 'Cube' in bpy.data.objects,
          'Test only on a factory scene')
    paths = sys.argv[sys.argv.index('--')+1:]
    if len(paths) == 2 and paths[0] == '--sparse':
        scene.render.fps = 24
        actor = import_actor(paths[1])
        snapshot = signature(actor)
        try:
            switch('portrait', actor[0])
        except ValueError as ex:
            check('reset keys' in str(ex), str(ex))
            check(signature(actor) == snapshot, 'Sparse import changed state')
            print('PASS rejected old sparse import without changing playback', flush=True)
            return
        raise AssertionError('Sparse import accepted')
    check(len(paths) == 2, 'Supply Rabbit.glb then Alice.glb')
    scene.render.fps = 24
    scene.render.fps_base = 1.
    scene.frame_start = 1
    r1, r2, alice = actors = [import_actor(path) for path in (paths[0], paths[0], paths[1])]
    check(len(r1[2]) in (42,43) and len(r1[2]) == len(r2[2]) and len(alice[2]) == 1,
          'Unexpected animated owner count')
    original = [signature(a,False) for a in actors]
    action_ids = {ptr(a) for a in bpy.data.actions}
    bad_inputs()
    # The second instance has an independent object transform. Measure spacing
    # from evaluated world matrices relative to its own armature.
    r2[0].location.x += 2.25
    r2[0].scale *= .85
    frame(97)
    untouched = signature(r2), signature(alice)
    names = {t.name for t in r1[0].animation_data.nla_tracks}
    sequence = ['portrait','count','watch','guard','portrait','drill','count']
    for name in [k for k in sequence if k in names] + sorted(names-set(sequence)):
        a,b = play(r1,name,r1[1]['Chain link 01'] if name=='portrait' else r1[0],[r2,alice])
        visible = 'drill' not in names or name in ('portrait','watch','count')
        if name == 'portrait':
            check(abs(a-1)<.001 and abs(b-193)<.001, f'Unexpected portrait range {a}, {b}')
            left = world_chain(r1,name,a,True)
            right = world_chain(r1,name,a+96,True)
            check((left-right).length > 100., 'Jump ring did not travel with the paw')
        else:
            world_chain(r1,name,(a+b)*.5,visible)
    check((signature(r2),signature(alice))==untouched, 'Other imports changed')
    play(r2,'portrait',r2[1]['Body'],[r1,alice])
    world_chain(r2,'portrait',97,True)
    prior = signature(r1), signature(r2)
    for name in ['portrait','turn','count'] + sorted(
            {t.name for t in alice[0].animation_data.nla_tracks}-{'portrait','turn','count'}):
        a,b = play(alice,name,alice[1]['Hair clip'] if name=='portrait' else alice[0],[r1,r2])
        if name=='portrait':
            frame(a)
            start = positions(alice)
            frame((a+b)*.5)
            check(error(start, positions(alice)) > .01, 'Alice is static')
    check(prior == (signature(r1),signature(r2)), 'Rabbit changed with Alice')
    check([signature(a,False) for a in actors] == original, 'NLA structure changed')
    check({ptr(a) for a in bpy.data.actions} == action_ids, 'Action inventory changed')
    print('PASS', bpy.app.version_string, 'two isolated Rabbits and Alice', flush=True)


if __name__ == '__main__':
    main()
