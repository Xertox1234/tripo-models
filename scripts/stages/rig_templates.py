"""Landmark-placed rig templates (numpy only, so it runs in Blender's Python).

probe(G, lo, r, H) reads a solid voxel grid of the body (x right, y back, z up; the character
faces -y) and returns landmarks; biped(lm) / quadruped(lm) turn landmarks into the same bone list
the [[rig.bones]] config uses (name, head, tail, parent, connect, side, chain).
Ratios below were fitted on Joe, Alto2, Orb2 (bipeds) and Shard2 (quadruped), 2026-12-14.
"""
from __future__ import annotations

import numpy as np  # pyright: ignore[reportMissingImports]

Vec = list[float]


def label2d(m: np.ndarray) -> np.ndarray:
    """4-connected components of a bool 2D array. Returns labels 0..n-1, -1 where empty."""
    big = m.size + 1
    L = np.where(m, np.arange(m.size).reshape(m.shape), big)
    while True:
        P = np.pad(L, 1, constant_values=big)
        N = np.minimum.reduce([L, P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
        N = np.where(m, N, big)
        flat = N.ravel()
        idx = np.nonzero(flat < big)[0]
        flat[idx] = np.minimum(flat[idx], flat[flat[idx]])
        if (N == L).all():
            break
        L = N
    out = np.full(m.shape, -1)
    u = np.unique(L[m])
    out[m] = np.searchsorted(u, L[m])
    return out


class Grid:
    def __init__(self, G: np.ndarray, lo: np.ndarray, r: float, H: float) -> None:
        self.G, self.lo, self.r, self.H = G, np.asarray(lo, float), float(r), float(H)
        self.nz = G.shape[2]
        self._cache: dict[int, list[dict[str, float]]] = {}

    def z(self, k: int) -> float:
        return float(self.lo[2] + (k + 0.5) * self.r)

    def k(self, z: float) -> int:
        return int(np.clip(round((z - self.lo[2]) / self.r - 0.5), 0, self.nz - 1))

    def comps(self, k: int, min_cells: int = 4) -> list[dict[str, float]]:
        """Connected parts of horizontal slice k: cell count, centroid, bounds."""
        if k in self._cache:
            return self._cache[k]
        lab = label2d(self.G[:, :, k])
        res: list[dict[str, float]] = []
        for c in range(int(lab.max()) + 1):
            ii, jj = np.nonzero(lab == c)
            if len(ii) < min_cells:
                continue
            x = self.lo[0] + (ii + 0.5) * self.r
            y = self.lo[1] + (jj + 0.5) * self.r
            res.append(dict(n=len(ii), cx=x.mean(), cy=y.mean(), xmin=x.min(), xmax=x.max(),
                            ymin=y.min(), ymax=y.max(), z=self.z(k)))
        self._cache[k] = res
        return res

    def central(self, k: int) -> dict[str, float] | None:
        """The part that crosses x = 0 (torso, neck, head), if any."""
        cs = [c for c in self.comps(k) if c["xmin"] < 0 < c["xmax"]]
        return max(cs, key=lambda c: c["n"]) if cs else None

    def side(self, k: int, ymin: float = -9, ymax: float = 9) -> list[dict[str, float]]:
        """Parts wholly on +x (limbs, ears), optionally inside a y band."""
        return [c for c in self.comps(k) if c["xmin"] > 0 and ymin <= c["cy"] <= ymax]


def _arc(points: list[np.ndarray], f: float) -> np.ndarray:
    """Point at fraction f of the length of a polyline."""
    p = np.array(points)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = f * s[-1]
    i = int(np.clip(np.searchsorted(s, t) - 1, 0, len(seg) - 1))
    u = (t - s[i]) / seg[i] if seg[i] > 0 else 0.0
    return p[i] + u * (p[i + 1] - p[i])


def r3(v) -> Vec:
    return [round(float(a), 3) for a in v]


# ---------------------------------------------------------------- biped
def probe_biped(g: Grid) -> dict[str, object]:
    H = g.H
    ks = range(g.nz)
    # crotch: first slice from the bottom with a part crossing x = 0
    k_crotch = next(k for k in ks if g.central(k) is not None)
    crotch = g.z(k_crotch)
    legs = [g.side(k)[0] for k in range(k_crotch) if g.side(k)]
    leg_x = float(np.mean([c["cx"] for c in legs if 0.3 * crotch <= c["z"] <= 0.9 * crotch]))
    leg_y_at = lambda z: float(min(legs, key=lambda c: abs(c["z"] - z))["cy"])  # noqa: E731
    toe_y = float(min(c["ymin"] for c in legs if c["z"] <= 0.05 * H))
    # arms: side parts above the crotch, outside the leg line; armpit = top of the separated run
    arm = []
    for k in range(k_crotch, g.nz):
        s = [c for c in g.side(k) if c["n"] >= 8 and c["xmin"] > 0.5 * leg_x]
        if s:
            arm.append(max(s, key=lambda c: c["n"]))
        elif arm and g.z(k) > arm[-1]["z"] + 3 * g.r:
            break
    armpit = arm[-1]["z"] + g.r
    hw = {k: g.central(k) for k in range(g.k(armpit), g.nz)}
    W = max(-c["xmin"] for c in [hw[g.k(armpit) + 1]] if c)  # half-width just above the armpit
    W = max(W, max(c["xmax"] for c in hw.values() if c and c["z"] < armpit + 0.05 * H))
    # head start: first slice narrower than 0.65 W, then up while it keeps narrowing
    kk = sorted(k for k, c in hw.items() if c)
    k0 = next(k for k in kk if hw[k]["xmax"] < 0.65 * W)  # type: ignore[index]
    while k0 + 1 in hw and hw[k0 + 1] and hw[k0 + 1]["xmax"] < hw[k0]["xmax"] - 0.25 * g.r:  # type: ignore[index]
        k0 += 1
    head0 = g.z(k0)
    top = g.z(max(k for k in kk))
    shoulder_z = armpit + 0.6 * (head0 - armpit)
    sc = g.central(g.k(shoulder_z))
    assert sc is not None
    shoulder = np.array([0.8 * sc["xmax"], arm[-1]["cy"], shoulder_z])
    path = [shoulder] + [np.array([c["cx"], c["cy"], c["z"]]) for c in reversed(arm)]
    tip = path[-1].copy()
    tip[2] = arm[0]["z"] - 0.5 * g.r  # bottom of the hand
    path[-1] = tip
    # extras: ears = two side parts above the head's widest point; tail = small part behind the hips
    ears = [c for k in kk if g.z(k) > head0 + 0.6 * (top - head0) for c in g.side(k) if c["n"] >= 4]
    lm: dict[str, object] = dict(
        H=H, crotch=crotch, leg_x=leg_x, toe_y=toe_y, armpit=armpit, head0=head0, top=top,
        shoulder=shoulder, elbow=_arc(path, 0.40), wrist=_arc(path, 0.75), hand_tip=tip,
        leg_y=leg_y_at, torso_y=lambda z: float(g.central(g.k(z))["cy"]),  # type: ignore[index]
    )
    # tail: the rearmost point of the lower torso (only used when the config asks for a tail)
    back = []
    for k in range(k_crotch, g.k(crotch + 0.6 * (armpit - crotch))):
        cs = [c for c in g.comps(k, 1) if c["xmin"] <= 0.01 * H and c["xmax"] >= -0.01 * H]
        if cs:
            back.append((max(c["ymax"] for c in cs), g.z(k)))
    ym = max(b[0] for b in back)
    zt = next(z for y, z in back if y >= ym - 0.25 * g.r)
    lm["tail"] = (np.array([0, ym - 0.04 * H, zt]), np.array([0, ym + 0.02 * H, zt]))
    if ears:
        e0 = min(ears, key=lambda c: c["z"])
        e1 = max(ears, key=lambda c: c["z"])
        lm["ear"] = (np.array([e0["cx"], e0["cy"], e0["z"] - 0.06 * H]), np.array([e1["cx"], e1["cy"], e1["z"]]))
    return lm


def biped(lm: dict, ears: bool = False, tail: bool = False) -> list[dict]:
    H = lm["H"]
    hip_z = lm["crotch"] + 0.02 * H
    knee_z = 0.5 * hip_z
    ankle_z = 0.05 * H
    neck_z = max(lm["head0"] - 0.06 * H, lm["shoulder"][2] + 0.01 * H)
    lx = lm["leg_x"]
    ty = lm["torso_y"]
    sp1 = hip_z + 0.30 * (neck_z - hip_z)
    sp2 = hip_z + 0.64 * (neck_z - hip_z)
    head_tail = [0, ty(0.9 * H), 0.975 * H]
    hy = 0.5 * (ty(neck_z) + head_tail[1])  # the neck slice can be lopsided (face plate, collar)
    S, E, W, T = lm["shoulder"], lm["elbow"], lm["wrist"], lm["hand_tip"]
    b = [
        dict(name="root", head=[0, 0, 0], tail=[0, 0.15 * H, 0]),
        dict(name="hips", head=[0, ty(hip_z), hip_z], tail=[0, ty(sp1), sp1], parent="root"),
        dict(name="spine", head=[0, ty(sp1), sp1], tail=[0, ty(sp2), sp2], parent="hips", connect=True),
        dict(name="chest", head=[0, ty(sp2), sp2], tail=[0, ty(neck_z), neck_z], parent="spine", connect=True),
        dict(name="neck", head=[0, ty(neck_z), neck_z], tail=[0, hy, lm["head0"]], parent="chest", connect=True),
        dict(name="head", head=[0, hy, lm["head0"]], tail=head_tail, parent="neck", connect=True),
        dict(name="shoulder.{s}", head=[0.3 * S[0], S[1], S[2] + 0.02 * H], tail=S, parent="chest", side=True),
        dict(name="upper_arm.{s}", head=S, tail=E, parent="shoulder.{s}", connect=True, side=True),
        dict(name="forearm.{s}", head=E, tail=W, parent="upper_arm.{s}", connect=True, side=True),
        dict(name="hand.{s}", head=W, tail=T, parent="forearm.{s}", connect=True, side=True),
        dict(name="thigh.{s}", head=[lx, lm["leg_y"](hip_z), hip_z], tail=[lx, lm["leg_y"](knee_z), knee_z], parent="hips", side=True),
        dict(name="shin.{s}", head=[lx, lm["leg_y"](knee_z), knee_z], tail=[lx, lm["leg_y"](ankle_z), ankle_z], parent="thigh.{s}", connect=True, side=True),
        dict(name="foot.{s}", head=[lx, lm["leg_y"](ankle_z), ankle_z], tail=[lx, lm["toe_y"], 0.025 * H], parent="shin.{s}", connect=True, side=True),
    ]
    if tail:
        t0, t1 = lm["tail"]
        b.append(dict(name="tail", head=t0, tail=t1, parent="hips"))
    if ears and "ear" in lm:
        e0, e1 = lm["ear"]
        b.append(dict(name="ear.{s}", head=e0, tail=e1, parent="head", side=True))
    for x in b:
        x["head"], x["tail"] = r3(x["head"]), r3(x["tail"])
    return b


# ---------------------------------------------------------------- quadruped
def _yslab_central(g: Grid, y: float) -> dict[str, float] | None:
    """Largest part crossing x = 0 in the vertical slab at y (x-z section)."""
    j = int(np.clip(round((y - g.lo[1]) / g.r - 0.5), 0, g.G.shape[1] - 1))
    lab = label2d(g.G[:, j, :])
    best = None
    for c in range(int(lab.max()) + 1):
        ii, kk = np.nonzero(lab == c)
        x = g.lo[0] + (ii + 0.5) * g.r
        if len(ii) < 4 or not (x.min() < 0 < x.max()):
            continue
        z = g.lo[2] + (kk + 0.5) * g.r
        if best is None or len(ii) > best["n"]:
            best = dict(n=float(len(ii)), cz=float(z.mean()), zmin=float(z.min()), zmax=float(z.max()))
    return best


def _track(g: Grid, start: dict[str, float], k0: int) -> list[dict[str, float]]:
    """Follow one +x leg part upward slice by slice until it merges into the body."""
    path = [start]
    for k in range(k0 + 1, g.nz):
        s = g.side(k)
        if not s:
            break
        c = min(s, key=lambda c: np.hypot(c["cx"] - path[-1]["cx"], c["cy"] - path[-1]["cy"]))
        if np.hypot(c["cx"] - path[-1]["cx"], c["cy"] - path[-1]["cy"]) > 4 * g.r:
            break
        path.append(c)
    return path


def probe_quadruped(g: Grid) -> dict[str, object]:
    H = g.H
    feet = sorted(g.side(0), key=lambda c: c["cy"])
    assert len(feet) >= 2, "quadruped: expected a front and a back foot on +x"
    front, back = _track(g, feet[0], 0), _track(g, feet[-1], 0)
    at = lambda path, z: min(path, key=lambda c: abs(c["z"] - z))  # noqa: E731
    mid = _yslab_central(g, 0.5 * (feet[0]["cy"] + feet[-1]["cy"]))
    assert mid is not None
    half = 0.5 * (mid["zmax"] - mid["zmin"])  # half the body's thickness between the legs
    cz = lambda y: float(_yslab_central(g, y)["zmax"] - half)  # type: ignore[index]  # noqa: E731
    # ears: two parts on top of the head
    kk = [k for k in range(g.nz) if g.comps(k)]
    ear_ks = []
    for k in reversed(kk):
        if g.central(k) is not None:
            break
        if g.side(k):
            ear_ks.append(k)
    cc = lambda y: float(_yslab_central(g, y)["cz"])  # type: ignore[index]  # noqa: E731
    lm: dict[str, object] = dict(H=H, front=front, back=back, at=at, cz=cz, cc=cc)
    if ear_ks:
        e0 = g.side(min(ear_ks))[0]
        e1 = g.side(max(ear_ks))[0]
        lm["ear"] = (np.array([e0["cx"], e0["cy"], e0["z"] - 0.06 * H]), np.array([e1["cx"], e1["cy"], e1["z"] + 0.5 * g.r]))
        lm["head_top"] = e0["z"] - 0.02 * H
        lm["head_top_y"] = float(g.central(min(ear_ks) - 1)["cy"])  # type: ignore[index]
    else:
        lm["head_top"] = g.z(kk[-1]) - 0.02 * H
        lm["head_top_y"] = float(g.central(kk[-1])["cy"])  # type: ignore[index]
    ys = np.nonzero(g.G.any(axis=(0, 2)))[0]
    lm["y_back_end"] = float(g.lo[1] + (ys.max() + 0.5) * g.r)
    lm["head_y_at"] = lambda z: float(g.central(g.k(z))["cy"])  # type: ignore[index]
    return lm


def quadruped(lm: dict, ears: bool = True, tail_bones: int = 6) -> list[dict]:
    H, F, B, at, cz = lm["H"], lm["front"], lm["back"], lm["at"], lm["cz"]
    fx = float(np.mean([c["cx"] for c in F]))
    bx = float(np.mean([c["cx"] for c in B]))
    # front leg: shoulder at body centre height, elbow at the top of the free leg, wrist, paw tip
    elbow = F[-1]
    yf = elbow["cy"] + 0.06 * H
    S = [fx, yf, cz(yf)]
    E = [elbow["cx"], elbow["cy"], elbow["z"]]
    w = at(F, 0.09 * H)
    Wr = [w["cx"], w["cy"], w["z"]]
    Tf = [F[0]["cx"], F[0]["ymin"], 0.016 * H]
    # back leg: hip, knee (top of the free leg), hock (rearmost point of the leg), ankle, toe
    knee = at(B, B[-1]["z"] - 0.05 * H)
    yb = knee["cy"] + 0.03 * H
    Hh = [bx, yb, cz(yb)]
    K = [knee["cx"], knee["cy"], knee["z"]]
    hock = max(B, key=lambda c: c["cy"])
    Ho = [hock["cx"], hock["cy"], hock["z"]]
    a = at(B, 0.04 * H)
    A = [a["cx"], a["cy"], a["z"]]
    Tb = [B[0]["cx"], B[0]["ymin"], 0.013 * H]
    # spine from behind the hips to the shoulders, then neck and head
    y0, y3 = yb + 0.02 * H, yf - 0.02 * H
    ysp = [y0 + f * (y3 - y0) for f in (0.0, 0.33, 0.72, 1.0)]
    sp = [[0, y, cz(y)] for y in ysp]
    ht = lm["head_top"]
    hz = sp[3][2] + 0.42 * (ht - sp[3][2])
    head0 = [0, lm["head_y_at"](hz), hz]
    head1 = [0, lm["head_top_y"], ht]
    ty0 = yb + 0.06 * H
    t0 = [0, ty0, lm["cc"](ty0)]
    yt = lm["y_back_end"] - 0.01 * H
    t1 = [0, yt, lm["cc"](yt)]
    b = [
        dict(name="root", head=[0, 0, 0], tail=[0, 0.15, 0]),
        dict(name="hips", head=sp[0], tail=sp[1], parent="root"),
        dict(name="spine", head=sp[1], tail=sp[2], parent="hips", connect=True),
        dict(name="chest", head=sp[2], tail=sp[3], parent="spine", connect=True),
        dict(name="neck", head=sp[3], tail=head0, parent="chest", connect=True),
        dict(name="head", head=head0, tail=head1, parent="neck", connect=True),
        dict(name="upper_arm.{s}", head=S, tail=E, parent="chest", side=True),
        dict(name="forearm.{s}", head=E, tail=Wr, parent="upper_arm.{s}", connect=True, side=True),
        dict(name="front_paw.{s}", head=Wr, tail=Tf, parent="forearm.{s}", connect=True, side=True),
        dict(name="thigh.{s}", head=Hh, tail=K, parent="hips", side=True),
        dict(name="shin.{s}", head=K, tail=Ho, parent="thigh.{s}", connect=True, side=True),
        dict(name="hock.{s}", head=Ho, tail=A, parent="shin.{s}", connect=True, side=True),
        dict(name="back_paw.{s}", head=A, tail=Tb, parent="hock.{s}", connect=True, side=True),
    ]
    if tail_bones:
        b.append(dict(name="tail_{i:02d}", head=t0, tail=t1, parent="hips", chain=tail_bones))
    if ears and "ear" in lm:
        e0, e1 = lm["ear"]
        m = (e0 + e1) / 2
        b += [dict(name="ear_01.{s}", head=e0, tail=m, parent="head", side=True),
              dict(name="ear_02.{s}", head=m, tail=e1, parent="ear_01.{s}", connect=True, side=True)]
    for x in b:
        x["head"], x["tail"] = r3(x["head"]), r3(x["tail"])
    return b


# ---------------------------------------------------------------- Blender side
def voxel_grid(obj, res: int = 128):  # obj: bpy.types.Object
    """Solid voxel grid of a mesh object (world space): voxel-remesh a copy so it is closed, then
    cast rays up every grid column and fill between entry and exit hits. ~res cells over the height."""
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    bm.from_object(obj, dg)
    bm.transform(obj.matrix_world)
    me = bpy.data.meshes.new("_lm_proxy")
    bm.to_mesh(me)
    bm.free()
    H = max(v.co.z for v in me.vertices)
    p = bpy.data.objects.new("_lm_proxy", me)
    bpy.context.scene.collection.objects.link(p)
    mod = p.modifiers.new("r", "REMESH")  # type: bpy.types.RemeshModifier  # pyright: ignore
    mod.mode = "VOXEL"
    mod.voxel_size = H / 150
    bm2 = bmesh.new()
    bm2.from_object(p, bpy.context.evaluated_depsgraph_get())
    tree = BVHTree.FromBMesh(bm2)
    co = np.array([v.co[:] for v in bm2.verts])
    bm2.free()
    bpy.data.objects.remove(p, do_unlink=True)
    bpy.data.meshes.remove(me)
    lo, hi = co.min(axis=0), co.max(axis=0)
    r = H / res
    n = np.ceil((hi - lo) / r).astype(int) + 1
    G = np.zeros(n, bool)
    zs = lo[2] + (np.arange(n[2]) + 0.5) * r
    up = Vector((0, 0, 1))
    for i in range(n[0]):
        x = lo[0] + (i + 0.5) * r
        for j in range(n[1]):
            y = lo[1] + (j + 0.5) * r
            hits: list[float] = []
            z0 = lo[2] - r
            while True:
                loc = tree.ray_cast(Vector((x, y, z0)), up)[0]
                if loc is None:
                    break
                hits.append(loc.z)
                z0 = loc.z + 1e-5
            for a, b in zip(hits[0::2], hits[1::2]):
                G[i, j, (zs > a) & (zs < b)] = True
    return Grid(G, lo, r, H)


def template_bones(template: str, obj, opts: dict) -> list[dict]:
    """Bones for [rig] template = biped | quadruped on a body object. opts: ears, tail (biped),
    tail_bones (quadruped, 0 = none), adjust = {bone: {head=[dx,dy,dz], tail=[...]}} (offsets for the
    .L side or a centre bone; .R mirrors)."""
    g = voxel_grid(obj)
    if template == "biped":
        bones = biped(probe_biped(g), ears=bool(opts.get("ears", False)), tail=bool(opts.get("tail", False)))
    elif template == "quadruped":
        bones = quadruped(probe_quadruped(g), ears=bool(opts.get("ears", True)),
                          tail_bones=int(opts.get("tail_bones", 6)))
    else:
        raise ValueError(f"unknown rig template {template!r} (biped | quadruped)")
    adj = opts.get("adjust", {})
    by_name = {b["name"].replace("{s}", "L").format(i=1) if "{i" in b["name"] else b["name"].replace("{s}", "L"): b
               for b in bones}
    for name, d in adj.items():
        b = by_name.get(name)
        if b is None:
            raise KeyError(f"[rig.adjust] {name}: no such template bone ({', '.join(by_name)})")
        for end in ("head", "tail"):
            if end in d:
                b[end] = r3(np.array(b[end]) + np.array(d[end], float))
                # keep connected children attached
                for c in bones:
                    if end == "tail" and c.get("parent") == b["name"] and c.get("connect"):
                        c["head"] = b["tail"]
    return bones


def bones_toml(bones: list[dict]) -> str:
    """The bones as [[rig.bones]] tables, to freeze a template rig into character.toml."""
    out = []
    for b in bones:
        out.append("[[rig.bones]]")
        out.append(f'name = "{b["name"]}"')
        out.append(f"head = {list(b['head'])}")
        out.append(f"tail = {list(b['tail'])}")
        if b.get("parent"):
            out.append(f'parent = "{b["parent"]}"')
        for k in ("connect", "side"):
            if b.get(k):
                out.append(f"{k} = true")
        if b.get("chain"):
            out.append(f"chain = {b['chain']}")
        out.append("")
    return "\n".join(out)
