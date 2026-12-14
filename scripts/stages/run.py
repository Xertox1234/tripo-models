#!/usr/bin/env python3
"""Run a stage of the shared library on a character, outside Blender.

  .venv/bin/python scripts/stages/run.py NAME slim|rig|clips|face|export [--out DIR] [--src BLEND] [--ratio R]
      rig takes [--template biped|quadruped] (bones from landmarks); clips takes [--template T] [--check-only]
  .venv/bin/python scripts/stages/run.py NAME fit-export [--out DIR] [--src BLEND] [--target-mb 0.98]
  .venv/bin/python scripts/stages/run.py NAME review [--src GLB] [--out DIR]
  .venv/bin/python scripts/stages/run.py NAME glow [--src BLEND] [--out DIR] [--tint #RRGGBB] [--mix M] [--push P] [--strength S]
  .venv/bin/python scripts/stages/run.py NAME build [--from STAGE] [--to STAGE] [--force] [--out DIR]
  .venv/bin/python scripts/stages/run.py NAME check-config

build runs slim -> rig -> clips -> face -> fit-export -> review in one go (see build.py): it skips a stage
whose inputs, config section and scripts are unchanged since its last build, refuses to overwrite an
output it did not make (or one changed by hand since) unless --force, copies the face layout into
export/, and logs minutes per stage to work/build_log.jsonl. --out DIR builds everything into DIR instead
(a trial build that leaves the character's files alone).

Every stage first checks character.toml (config.py): unknown keys, wrong types and missing files stop it.

review draws one sheet (bloom at [review] strengths on dark and light pages, every face, every clip)
with the app's own tutor code in headless Chrome: inspect/review_sheet.png. [review] app = the app's
character key for its camera views (leave out for a character not in the app yet).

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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402
import config  # noqa: E402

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
    ap.add_argument("--tint")
    ap.add_argument("--mix", type=float)
    ap.add_argument("--strength", type=float)
    ap.add_argument("--push", type=float)
    ap.add_argument("--from", dest="from_stage")
    ap.add_argument("--to", dest="to_stage")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cdir = ROOT / "characters" / a.name
    errors, warnings = config.check(a.name, None if a.stage == "check-config" else a.stage)
    for w in warnings:
        print(f"[config] warning: {w}")
    if errors:
        sys.exit("character.toml: " + "; ".join(errors))
    if a.stage == "check-config":
        print(f"[config] {a.name}: ok")
        return
    if a.stage == "build":
        build.build(a.name, a.from_stage, a.to_stage, a.force, a.out)
        return
    cfg = tomllib.loads((cdir / "character.toml").read_text())
    file = cfg.get("file", a.name)
    if a.stage == "review":
        rv = cfg.get("review", {})
        def rel(p: Path) -> str:  # the page server serves the repo root, so paths must be inside it
            p = p.resolve()
            if not p.is_relative_to(ROOT):
                sys.exit(f"review: {p} must be inside {ROOT}")
            return str(p.relative_to(ROOT))
        glb = rel(Path(a.src)) if a.src else f"characters/{a.name}/export/{file}_web_plain.glb"
        trial_layout = Path(a.out) / f"{file}.layout.json" if a.out else None
        layout = rel(trial_layout) if trial_layout and trial_layout.exists() else f"characters/{a.name}/export/{file}.layout.json"
        out_dir = Path(a.out) if a.out else cdir / "inspect"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / "review_sheet.png"
        strengths = ",".join(str(s) for s in rv.get("strengths", [0, 0.4, 0.8]))
        subprocess.run(["zsh", str(ROOT / "scripts/stages/review/review.sh"), glb, layout,
                        str(out.relative_to(ROOT) if out.is_absolute() else out), rv.get("app", ""),
                        cfg.get("prefix", a.name), strengths], check=True, cwd=ROOT)
        return
    extra: list[str] = []
    if a.out:
        extra += ["--out", a.out]
    if a.src:
        extra += ["--src", a.src]
    if a.template:
        extra += ["--template", a.template]
    if a.check_only:
        extra += ["--check-only"]
    if a.tint:
        extra += ["--tint", a.tint]
    if a.mix is not None:
        extra += ["--mix", str(a.mix)]
    if a.push is not None:
        extra += ["--push", str(a.push)]
    if a.strength is not None:
        extra += ["--strength", str(a.strength)]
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
