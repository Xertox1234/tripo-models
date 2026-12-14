"""Bake Wiggle Bones (Hans_Xwh 1.1.2, loaded from /tmp, not installed) follow-through into Shard2's clips.

  Blender -b --factory-startup SRC.blend -P wiggle_bake.py -- OUT.blend [tail_stiff ear_stiff damp]

For each clip: pass 1 records the authored pose of the tail/ear bones, pass 2 runs the spring sim on
them (target = authored pose, gravity 0). The sim result replaces those bones' keys, blended back to
the authored pose over the last frames so clips still end at rest and idle still loops.
"""
import sys, json
import bpy
from mathutils import Quaternion

argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
tail_stiff = float(argv[1]) if len(argv) > 1 else 150.0
ear_stiff = float(argv[2]) if len(argv) > 2 else 300.0
damp = float(argv[3]) if len(argv) > 3 else 1.0
SKIP = set(argv[4].split(",")) if len(argv) > 4 and argv[4] else set()  # clips left as authored (ground contact)
BLEND_OUT = 8  # frames to ease back to the authored pose at the end

sys.path.insert(0, "/tmp/addon_probe/pkg_wiggle_bones")
import wiggle_bones  # noqa: E402
wiggle_bones.register()
from wiggle_bones import wiggle_core as W  # noqa: E402

scene = bpy.context.scene
rig = bpy.data.objects["ShardRig"]
bpy.context.view_layer.objects.active = rig
names = [f"tail_{i:02d}" for i in range(1, 7)] + [f"ear_0{i}.{s}" for s in "LR" for i in (1, 2)]
for n in names:
    w = rig.pose.bones[n].wiggle
    w.tail = True
    w.stiff = ear_stiff if n.startswith("ear") else tail_stiff
    w.damp = damp
    w.mass = 1.0
    w.gravity = 0.0
scene.wiggle.enable = True
W.build_list()
scene.wiggle.iterations = 6
parents = {n: rig.pose.bones[n].parent.name for n in names}
need = sorted(set(names) | set(parents.values()))
print("wiggle list", [(wo.name, [b.name for b in wo.list]) for wo in scene.wiggle.list])

ad = rig.animation_data
for t in ad.nla_tracks:
    t.mute = True
clips = [t.strips[0].action for t in ad.nla_tracks]


def sample(action, on):
    ad.action = action
    if ad.action_slot is None and action.slots:
        ad.action_slot = action.slots[0]
    f0, f1 = (int(x) for x in action.frame_range)
    scene.frame_start, scene.frame_end = f0, f1
    scene.wiggle.enable = on
    scene.wiggle.lastframe = -10
    frames = []
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        M = {n: rig.pose.bones[n].matrix.copy() for n in need}
        row = {}
        for n in names:  # pose-space matrix -> local rotation (the sim writes matrices, not channels)
            b, p = rig.data.bones[n], rig.data.bones[parents[n]]
            basis = (M[p.name] @ p.matrix_local.inverted() @ b.matrix_local).inverted() @ M[n]
            row[n] = basis.to_quaternion()
            if not on:
                SAN[0] = max(SAN[0], rig.pose.bones[n].rotation_quaternion.rotation_difference(row[n]).angle * 57.2958)
        frames.append(row)
    return f0, frames


report = {}
SAN = [0.0]
FLOOR = {}
for act in clips:
    if act.name in SKIP:
        print(f"clip {act.name}: skipped (authored tail kept)")
        continue
    f0, orig = sample(act, False)
    _, sim = sample(act, True)
    print(f"sanity so far: authored vs reconstructed max {SAN[0]:.3f} deg")
    n_fr = len(orig)
    maxdev = 0.0
    out_frames = []
    for i in range(n_fr):
        w = 0.0 if i < n_fr - BLEND_OUT else (i - (n_fr - BLEND_OUT) + 1) / BLEND_OUT
        if i == 0:
            w = 1.0
        row = {}
        for n in names:
            q = sim[i][n].slerp(orig[i][n], w) if w > 0 else sim[i][n]
            row[n] = q
            maxdev = max(maxdev, q.rotation_difference(orig[i][n]).angle * 57.2958)
        out_frames.append(row)
    # replace the keys of those bones in the clip's channelbag
    cb = act.layers[0].strips[0].channelbags[0]
    for fc in [fc for fc in cb.fcurves if any(f'["{n}"]' in fc.data_path for n in names)]:
        cb.fcurves.remove(fc)
    for n in names:
        for idx in range(4):
            fc = cb.fcurves.new(f'pose.bones["{n}"].rotation_quaternion', index=idx)
            fc.group = cb.groups.get(n) or cb.groups.new(n)
            fc.keyframe_points.add(n_fr)
            co = []
            for i in range(n_fr):
                co += [f0 + i, out_frames[i][n][idx]]
            fc.keyframe_points.foreach_set("co", co)
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
            fc.update()
    report[act.name] = round(maxdev, 1)
    # floor check: lowest tail tip over the clip, with the baked keys
    ad.action = act
    scene.wiggle.enable = False
    lo = min((scene.frame_set(f), (rig.matrix_world @ rig.pose.bones["tail_06"].tail).z)[1] for f in range(f0, f0 + n_fr))
    FLOOR[act.name] = round(lo * 1000)
    print(f"clip {act.name}: frames {n_fr}, max follow-through {maxdev:.1f} deg, tail tip min z {FLOOR[act.name]} mm")

ad.action = bpy.data.actions["idle"]
scene.wiggle.enable = False
for n in names:
    rig.pose.bones[n].wiggle.tail = False
W.build_list()
wiggle_bones.unregister()
json.dump({"tail_stiff": tail_stiff, "ear_stiff": ear_stiff, "damp": damp, "max_deg": report, "tail_tip_min_z_mm": FLOOR},
          open(out.replace(".blend", "_report.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=out)
print("saved", out)
