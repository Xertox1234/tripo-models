"""Classify a Blender add-on's operators as execute / invoke-only / modal by reading its source (no import).

Usage: python3 -I classify_ops.py <addon_dir> [--list]
Resolves base classes defined inside the same add-on by name.
"""
import ast, os, re, sys

root = sys.argv[1]
show = "--list" in sys.argv
classes = {}  # name -> (bases, methods, idname, label, desc)

for dp, _, fs in os.walk(root):
    for f in fs:
        if not f.endswith(".py"):
            continue
        try:
            tree = ast.parse(open(os.path.join(dp, f), encoding="utf-8", errors="replace").read())
        except SyntaxError:
            continue
        for c in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
            meths, idn, lab, desc = set(), None, "", ""
            for b in c.body:
                if isinstance(b, ast.FunctionDef):
                    meths.add(b.name)
                if isinstance(b, (ast.Assign, ast.AnnAssign)):
                    tgts = b.targets if isinstance(b, ast.Assign) else [b.target]
                    names = [getattr(t, "id", "") for t in tgts]
                    v = b.value
                    if isinstance(v, ast.Constant) and isinstance(v.value, str):
                        if "bl_idname" in names: idn = v.value
                        if "bl_label" in names: lab = v.value
                        if "bl_description" in names: desc = v.value
            bases = [getattr(x, "id", getattr(x, "attr", "")) for x in c.bases]
            classes[c.name] = (bases, meths, idn, lab, desc)


def all_methods(name, seen=()):
    if name not in classes or name in seen:
        return set()
    bases, meths, *_ = classes[name]
    out = set(meths)
    for b in bases:
        out |= all_methods(b, seen + (name,))
    return out


def is_operator(name, seen=()):
    if name not in classes or name in seen:
        return False
    bases = classes[name][0]
    return "Operator" in bases or any(is_operator(b, seen + (name,)) for b in bases)


rows = []
for n, (bases, meths, idn, lab, desc) in classes.items():
    if not idn or "." not in idn or not is_operator(n):
        continue
    m = all_methods(n)
    kind = "modal" if "modal" in m else ("execute" if "execute" in m else ("invoke-only" if "invoke" in m else "?"))
    rows.append((idn, kind, lab, re.sub(r"\s+", " ", desc)[:90]))

from collections import Counter
print("ops:", len(rows), dict(Counter(r[1] for r in rows)))
if show:
    for r in sorted(rows, key=lambda r: (r[1], r[0])):
        print(f"  {r[1]:11} {r[0]:45} {r[2][:30]:30} {r[3]}")
