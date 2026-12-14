#!/usr/bin/env python3
"""Run a stage of the shared library on a character, outside Blender.

  .venv/bin/python scripts/stages/run.py NAME slim|rig|clips|face|export [--out DIR] [--src BLEND] [--ratio R]
      clips also takes [--template T] [--check-only]
  .venv/bin/python scripts/stages/run.py NAME fit-export [--out DIR] [--src BLEND] [--target-mb 0.98]

fit-export bisects the decimate ratio: for each try it runs export.py, then
`QUANTIZE_NORMAL=<[export] quantize_normal> scripts/optimize.sh --plain` on the reduced GLB, and keeps
the largest ratio whose plain web GLB is at or under the target. Writes export/<file>_web_plain.glb
(or <out>/<file>_web_plain.glb) and prints the ratio, size and triangles.

Needs Python 3.11+ for tomllib: use the repo .venv (the Mac /usr/bin/python3 is 3.9).
"""
import argparse
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BLENDER = os.environ.get("BLENDER", "/Applications/Blender.app/Contents/MacOS/Blender")


def blender(stage: str, name: str, extra: list[str]) -> None:
    cmd = [BLENDER, "-b", "--factory-startup", "-P", str(ROOT / "scripts/stages" / f"{stage}.py"),
           "--", "--character", name, *extra]
    r = subprocess.run(cmd, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith("[") and "]" in line[:10]:
            print(line)
    if r.returncode != 0 or "Traceback" in r.stderr or "Traceback" in r.stdout:
        print(r.stdout[-3000:], r.stderr[-3000:], file=sys.stderr)
        sys.exit(f"{stage} failed")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("stage")
    ap.add_argument("--out")
    ap.add_argument("--src")
    ap.add_argument("--ratio", type=float)
    ap.add_argument("--target-mb", type=float)
    ap.add_argument("--template")
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args()
    cdir = ROOT / "characters" / a.name
    cfg = tomllib.loads((cdir / "character.toml").read_text())
    file = cfg.get("file", a.name)
    extra: list[str] = []
    if a.out:
        extra += ["--out", a.out]
    if a.src:
        extra += ["--src", a.src]
    if a.template:
        extra += ["--template", a.template]
    if a.check_only:
        extra += ["--check-only"]
    if a.stage != "fit-export":
        if a.ratio is not None:
            extra += ["--ratio", str(a.ratio)]
        blender(a.stage, a.name, extra)
        return
    ex = cfg.get("export", {})
    target = (a.target_mb or float(ex.get("target_mb", 0.98))) * 1_000_000
    work = Path(a.out) if a.out else cdir / "work"
    final = (Path(a.out) if a.out else cdir / "export") / f"{file}_web_plain.glb"
    env = dict(os.environ, QUANTIZE_NORMAL=str(ex.get("quantize_normal", 8)))
    trial = work / f"{file}_fit_trial.glb"

    def size_at(ratio: float) -> int:
        blender("export", a.name, [*extra, "--ratio", f"{ratio:.4f}"])
        subprocess.run(["zsh", str(ROOT / "scripts/optimize.sh"), "--plain", str(work / f"{file}_reduced.glb"),
                        str(trial)], check=True, env=env, capture_output=True)
        n = trial.stat().st_size
        print(f"[fit] ratio {ratio:.3f}: {n / 1e6:.3f} MB")
        return n

    lo, hi = float(ex.get("ratio_min", 0.3)), 1.0
    best: float | None = None
    if size_at(hi) <= target:
        best = hi
    else:
        for _ in range(int(ex.get("steps", 5))):
            mid = (lo + hi) / 2
            if size_at(mid) <= target:
                best, lo = mid, mid
            else:
                hi = mid
    if best is None:
        sys.exit("no ratio fits the target; lower ratio_min or shrink textures")
    size_at(best)  # leave the export blend and GLB at the chosen ratio
    final.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(trial, final)
    trial.unlink()
    print(f"[fit] chosen ratio {best:.3f}: {final} {final.stat().st_size / 1e6:.3f} MB")


if __name__ == "__main__":
    main()
