import bpy, json, sys, importlib, addon_utils
mod = addon_utils.enable("bl_ext.user_default.moveset", default_set=False)
rt = importlib.import_module("bl_ext.user_default.moveset.retarget")
a = [x for x in sys.argv[sys.argv.index("--")+1:] if not x.startswith("--")]
out_blend, out_glb = a[0], a[1]
arm = bpy.data.objects["JoeRig"]; vl = bpy.context.view_layer; sc = bpy.context.scene
for o in sc.objects: o.select_set(False)
arm.select_set(True); vl.objects.active = arm
bpy.ops.gait.map_guess()
mp = arm.gait_map
# Fix 1: Joe has no finger bones, so Moveset guesses the palm axis from the rest pose and gets it wrong
# (-x / x); -z on both hands matches Joe's own idle (measured: hands within 1 degree).
mp.palm_auto = False; mp.palm_L = mp.palm_R = "-z"
bpy.ops.gait.map_use(on=True)
bpy.ops.gait.create()
ch = mod.get_char(arm)
# Fix 2: Moveset places the ankles at its human stance width (scaled by leg length), so Joe's feet met.
# leg_gap widens the stance to Joe's own rest ankle spacing.
R = rt.Retarget(arm)
half = (R.wpos("foot.L") - R.wpos("foot.R")).length / 2
ch["build"]["leg_gap"] = half / R.scale - ch["states"]["normal"]["walk"]["width"]
if "--raw" in sys.argv:
    save = dict(rt.Retarget.PROP_RANGE)
    rt.Retarget.PROP_RANGE = {k: (-1e9, 1e9) for k in save}
    raw = rt.Retarget(arm).measure(); rt.Retarget.PROP_RANGE = save
    print("RAW", raw); ch["build"].update(raw)
mod.put_char(arm, ch)
ACTS = ["fist_pump", "peace_sign", "heart_hands", "dance_clap", "dance_sway", "flex_muscles"]
for a in ACTS: bpy.ops.gait.anim_add(item="act|" + a)
for m in ["idle", "walk"] + ACTS:
    sc.gait.mode = m; print("BAKE", m, bpy.ops.gait.bake_one())
print("ACTIONS", sorted(a.name for a in bpy.data.actions))
bpy.ops.wm.save_as_mainfile(filepath=out_blend, copy=True)
print("EXPORT", bpy.ops.gait.export_anim(filepath=out_glb, fmt="GLB"))
