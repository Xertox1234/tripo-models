import bpy, json, math, sys
arm = bpy.data.objects["JoeRig"]; sc = bpy.context.scene; pbs = arm.pose.bones
LEG = ["hips","thigh.L","shin.L","foot.L","thigh.R","shin.R","foot.R"]
def sample(act, f):
    arm.animation_data.action = act; sc.frame_set(f)
    W = arm.matrix_world
    return {n: (W @ pbs[n].matrix).copy() for n in LEG}
J = sample(bpy.data.actions["idle"], int(bpy.data.actions["idle"].frame_range[0]))
out = {}
for name in ["idle_normal","walk_normal","fist_pump","peace_sign","heart_hands","dance_clap","dance_sway","flex_muscles"]:
    a = bpy.data.actions[name]; f0, f1 = map(int, a.frame_range)
    worst = {"rot_deg": 0, "pos_cm": 0}
    for f in range(f0, f1 + 1, 2):
        P = sample(a, f)
        for n in LEG:
            ang = math.degrees(P[n].to_quaternion().rotation_difference(J[n].to_quaternion()).angle)
            d = (P[n].translation - J[n].translation).length * 100
            if ang > worst["rot_deg"]: worst["rot_deg"] = round(ang, 1); worst["rot_bone"] = n; worst["rot_f"] = f
            if d > worst["pos_cm"]: worst["pos_cm"] = round(d, 1); worst["pos_bone"] = n
    out[name] = worst
json.dump(out, open(sys.argv[-1], "w"), indent=1)
