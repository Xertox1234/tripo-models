import bpy, sys, json, addon_utils
from mathutils import Matrix
addon_utils.enable("bl_ext.user_default.moveset", default_set=False)
a = sys.argv[sys.argv.index("--")+1:]
out_blend, out_glb = a[0], a[1]
arm = bpy.data.objects["JoeRig"]; sc = bpy.context.scene; pbs = arm.pose.bones
names = [b.name for b in arm.data.bones]
LEGS = ["hips"] + [n for n in names if n.split(".")[0] in ("thigh","shin","foot","toe")]
ARMS = [n for n in names if n.split(".")[0] in ("shoulder","upper_arm","forearm","hand")]
STILL_LEGS = ["idle_normal","fist_pump","peace_sign","heart_hands","flex_muscles"]   # no footwork: Joe's own legs
MOVING_LEGS = ["walk_normal","dance_clap","dance_sway"]                               # footwork kept, from Joe's stance
JOE = bpy.data.actions["idle"]; MV0 = bpy.data.actions["idle_normal"]
def basis(act, f):
    arm.animation_data.action = act; sc.frame_set(f)
    return {n: pbs[n].matrix_basis.copy() for n in names}
j0, j1 = map(int, JOE.frame_range)
joe_base = basis(JOE, j0)
mv_base = basis(MV0, int(MV0.frame_range[0]))
report = {}
for name in STILL_LEGS + MOVING_LEGS:
    src = bpy.data.actions[name]; f0, f1 = map(int, src.frame_range)
    frames = {f: basis(src, f) for f in range(f0, f1 + 1)}
    joe = {f: basis(JOE, j0 + (f - f0) % (j1 - j0 + 1)) for f in range(f0, f1 + 1)}
    arm.animation_data.action = src
    for f in range(f0, f1 + 1):
        P = frames[f]
        for n in LEGS:
            if name in STILL_LEGS:
                M = joe[f][n]                                        # his own stance, breathing included
            else:                                                    # Moveset's leg motion on top of his stance
                M = joe_base[n] @ mv_base[n].inverted() @ P[n]
                if n == "hips": M.translation = joe_base[n].translation + (P[n].translation - mv_base[n].translation)
            pbs[n].matrix_basis = M
        for n in ARMS:                                               # arm motion on top of his own idle arms
            pbs[n].matrix_basis = joe_base[n] @ mv_base[n].inverted() @ P[n]
        for n in LEGS + ARMS:
            pb = pbs[n]
            if pb.rotation_mode != 'QUATERNION':
                pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = pb.matrix_basis.to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if n == "hips": pb.keyframe_insert("location", frame=f)
    report[name] = (f0, f1)
print("FIXED", json.dumps(report))
bpy.ops.wm.save_as_mainfile(filepath=out_blend, copy=True)
for o in sc.objects: o.select_set(False)
arm.select_set(True); bpy.context.view_layer.objects.active = arm
print("EXPORT", bpy.ops.gait.export_anim(filepath=out_glb, fmt="GLB"))
