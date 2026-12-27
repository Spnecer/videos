"""Switch one imported Wonderland 07 actor in Blender 4.3 or 5.1.

Select the imported armature or one of its meshes. Open this file in Blender's
Text Editor, change CLIP below and choose Run Script. See the system console for
the playback range. This leaves the current scene frame and preview range alone.
Use a complete 07 performance GLB with the original imported NLA tracks.
Earlier studies without explicit rest keys are rejected before anything moves.
"""
CLIP = "portrait"  # e.g. "watch", "count", "turn" or "guard"

import re

import bpy


_BASE = set("turn reach greeting bow watch portrait guard balance curiosity count".split())
_LINKS = {i: f"Chain link {i:02}" for i in range(1, 40)}
_LINKS.update({40: "Chain stop", 41: "Jump ring"})


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _parent(obj):
    obj = obj.parent
    while obj and obj.type != 'ARMATURE':
        obj = obj.parent
    return obj


def _armature(obj):
    if obj and obj.type == 'ARMATURE':
        return obj
    _require(obj and obj.type == 'MESH' and obj.get("piece"),
             "Select the imported Wonderland armature or a piece on it.")
    rigs = {m.object for m in obj.modifiers if m.type == 'ARMATURE' and m.object}
    if _parent(obj):
        rigs.add(_parent(obj))
    _require(len(rigs) == 1, "The selected mesh needs one unambiguous armature.")
    return rigs.pop()


def _owners(rig):
    bones = set(rig.data.bones.keys())
    rabbit = {"Watch", "Sweep", "EarTip.L", "Revers.R"} <= bones
    alice = {"Hair", "CurlTip.L", "Brow.R", "HalfRoll.L"} <= bones
    _require(rabbit != alice and {"Root", "Head", "Pelvis", "Radius.R"} <= bones,
             "Choose an imported Wonderland 07 actor.")
    parts = [o for o in rig.children_recursive
             if o.type == 'MESH' and o.get("piece") and _parent(o) == rig]
    found = {}
    owners = [rig]
    for obj in parts:
        name = obj["piece"]
        _require(name not in found, f"Duplicate part {name}. Check this import.")
        found[name] = obj
        if rabbit and name in _LINKS.values():
            _require(_LINKS.get(obj.get("link")) == name, f"Invalid link metadata on {name}.")
            owners.append(obj)
        elif rabbit and name == "Waistcoat clasp" and obj.animation_data:
            owners.append(obj)
        else:
            ad = obj.animation_data
            _require(not ad or not (ad.action or ad.nla_tracks),
                     f"{obj.name} has extra animation. Use a clean import.")
    if rabbit:
        required = {"Waistcoat clasp", "Pocket watch", "Winding bow", *_LINKS.values()}
    else:
        required = {"Hair clip"}
    _require(required <= found.keys(), "Incomplete actor. Import the full character GLB.")
    return owners, rabbit


def _check(obj, ok):
    _require(ok, f"{obj.name} has missing, split or edited animation. Use a clean import.")


def _pair(data):
    return data.action, getattr(data, "action_slot", None)


def _channels(strip):
    """Read the curves for just this owner, even in a multi-slot action."""
    if hasattr(strip, 'action_slot'):
        curves = (f for layer in strip.action.layers for action_strip in layer.strips
                  for bag in [action_strip.channelbag(strip.action_slot)] if bag
                  for f in bag.fcurves)
    else:
        curves = strip.action.fcurves
    return {(f.data_path, f.array_index) for f in curves}


def _stack(obj, names):
    ad = obj.animation_data
    _check(obj, ad and obj.is_editable and not obj.override_library and ad.use_nla
           and not ad.use_tweak_mode and not ad.drivers)
    tracks = tuple(ad.nla_tracks)
    _check(obj, len(tracks) == len(names) and {t.name for t in tracks} == names)
    strips = {}
    for t in tracks:
        _check(obj, t.lock and not t.is_solo and len(t.strips) == 1)
        s = t.strips[0]
        _check(obj, s.type == 'CLIP' and s.action and not s.mute and not s.use_reverse
               and not s.use_animated_time and not s.use_animated_influence
               and s.blend_type == 'REPLACE' and s.repeat == 1 and abs(s.scale - 1) < 1e-5)
        if hasattr(s, "action_slot"):  # 5.1 shares one Action across the actor
            slot = s.action_slot
            _check(obj, slot and slot.identifier[2:] == obj.name
                   and re.sub(r"\.\d{3,}$", "", s.action.name) == t.name)
        else:  # 4.3 makes one Action per animated object
            _check(obj, s.action.name.startswith(t.name + "_"))
        strips[t.name] = s
    # A muted track can leave a transform on its previous key. A mere
    # track-name match is therefore insufficient for older sparse GLBs.
    targets = [_channels(s) for s in strips.values()]
    _require(targets and targets[0] and all(c == targets[0] for c in targets),
             f"{obj.name} has incomplete reset keys. Import the complete 07 performance GLB.")
    live = [t for t in tracks if not t.mute]
    _check(obj, len(live) <= 1 and (not ad.action or (
        not live and any(_pair(ad) == _pair(s) for s in strips.values()))))
    return ad, strips


def _activate(ad, name):
    if ad.action:
        ad.action = None
    for t in ad.nla_tracks:
        t.mute = t.name != name


def select_clip(name, active=None):
    """Select one exact imported clip. Return its scene frame range."""
    scene = bpy.context.scene
    _require(not scene.is_nla_tweakmode, "Exit NLA tweak mode first.")
    rig = _armature(active if active is not None else bpy.context.active_object)
    owners, rabbit = _owners(rig)
    _check(rig, rig.animation_data)
    names = {t.name for t in rig.animation_data.nla_tracks}
    extra = {"steps", "drill"} if rabbit else {"steps", "drill", "rise", "suspension"}
    _check(rig, names == _BASE or names == _BASE | extra)
    _require(name in names, "Choose one of " + ", ".join(sorted(names)))

    # Plan the entire change before detaching even the first active Action.
    stacks = [_stack(obj, names) for obj in owners]
    master = stacks[0][1]
    if rabbit and "drill" in names:
        _check(rig, len(owners) == 43)  # stow also keys the clasp
    for obj, (_, strips) in zip(owners[1:], stacks[1:]):
        for key, s in strips.items():
            ref = master[key]
            _check(obj, abs(s.frame_start - ref.frame_start) < .001)
            if hasattr(s, "action_slot"):
                _check(obj, s.action == ref.action)
            if key in {"watch", "portrait", "count"} and obj.get("link"):
                _check(obj, abs(s.frame_end - ref.frame_end) < .001)

    saved = []
    try:
        for ad, _ in stacks:
            saved.append((ad, *_pair(ad), [(t, t.mute) for t in ad.nla_tracks]))
            _activate(ad, name)
        bpy.context.view_layer.update()
    except Exception:
        for ad, action, slot, tracks in reversed(saved):
            for t, muted in tracks:
                t.mute = muted
            ad.action = action
            if slot is not None:
                ad.action_slot = slot
        bpy.context.view_layer.update()
        raise
    a, b = master[name].frame_start, master[name].frame_end
    print(f"{rig.name} / {name} / frames {a:g} to {b:g} / {len(owners)} animated objects")
    return a, b


if __name__ == "__main__":
    select_clip(CLIP)
