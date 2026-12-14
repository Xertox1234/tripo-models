"""run.py NAME build: the whole shared-library chain in one command (plain Python, no bpy).

slim -> rig -> clips -> face -> fit-export -> review, each stage run through run.py with explicit --src
and --out, so a build into --out DIR never touches the character's own work/ or export/.

A stage is skipped when its fingerprint (its config sections, its scripts, and the size and time of its
input) matches the last build and its outputs are the ones that build made. A stage that ran makes every
later stage run. Outputs the build did not make, or that changed since (a hand edit in Blender), are never
overwritten without --force. State: <work>/build_state.json; timing: <work>/build_log.jsonl.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
import sys
import time
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ST = ROOT / "scripts/stages"
ORDER = ["slim", "rig", "clips", "face", "fit-export", "review"]
# config sections and scripts each stage depends on (a change to any reruns the stage)
DEPENDS: dict[str, tuple[list[str], list[Path]]] = {
    "slim": (["prefix", "file", "slim"], [ST / "slim.py", ST / "glowtint.py", ST / "common.py"]),
    "rig": (["rig"], [ST / "rig.py", ST / "rig_templates.py", ST / "common.py"]),
    "clips": (["clips"], [ST / "clips.py", ST / "cliplib.py", *sorted((ST / "clip_templates").glob("*.py"))]),
    "face": (["face"], [ST / "face.py", ST / "common.py"]),
    "fit-export": (["export", "slim.sharp_deg"], [ST / "export.py", ST / "run.py", ROOT / "scripts/optimize.sh"]),
    "review": (["review", "prefix"], sorted((ST / "review").glob("*"))),
}


def _section(cfg: dict[str, Any], dotted: str) -> Any:
    cur: Any = cfg
    for p in dotted.split("."):
        cur = cur.get(p) if isinstance(cur, dict) else None
    return cur


def _stamp(p: Path) -> list[int]:
    s = p.stat()
    return [s.st_size, s.st_mtime_ns]


def build(name: str, from_stage: str | None, to_stage: str | None, force: bool, out: str | None) -> None:
    cdir = ROOT / "characters" / name
    cfg = tomllib.loads((cdir / "character.toml").read_text())
    file = cfg.get("file", name)
    trial = Path(out).resolve() if out else None
    if trial and not trial.is_relative_to(ROOT):
        sys.exit(f"--out must be inside the repo (the review page serves it), e.g. characters/{name}/work/trial")
    work = trial or cdir / "work"
    export = trial or cdir / "export"
    inspect_dir = trial or cdir / "inspect"
    work.mkdir(parents=True, exist_ok=True)

    f = lambda s: work / f"{file}_{s}"  # noqa: E731
    io: dict[str, tuple[Path, list[Path]]] = {
        "slim": (cdir / cfg["slim"]["source"], [f("slim.blend")]),
        "rig": (f("slim.blend"), [f("rig.blend")]),
        "clips": (f("rig.blend"), [f("clips.blend")]),
        "face": (f("clips.blend"), [f("face.blend"), work / f"{file}.layout.json"]),
        "fit-export": (f("face.blend"), [export / f"{file}_web_plain.glb"]),
        "review": (export / f"{file}_web_plain.glb", [inspect_dir / "review_sheet.png"]),
    }
    for s in (from_stage, to_stage):
        if s and s not in ORDER:
            sys.exit(f"stage {s}: one of {', '.join(ORDER)}")
    lo = ORDER.index(from_stage) if from_stage else 0
    hi = ORDER.index(to_stage) if to_stage else len(ORDER) - 1
    stages = ORDER[lo:hi + 1]

    state_path = work / "build_state.json"
    state: dict[str, Any] = json.loads(state_path.read_text()) if state_path.exists() else {}
    log_path = work / "build_log.jsonl"
    upstream_ran = bool(from_stage)  # --from S means: rebuild S and everything after it
    summary: list[tuple[str, str, float]] = []
    t_all = time.time()
    print(f"[build] {name}: {', '.join(stages)}" + (f" into {trial}" if trial else ""), flush=True)

    for stage in stages:
        src, outs = io[stage]
        if not src.exists():
            sys.exit(f"[build] {stage}: input {src} missing (build the earlier stages first, or --from an earlier one)")
        sections, scripts = DEPENDS[stage]
        h = hashlib.sha256()
        h.update(json.dumps([_section(cfg, s) for s in sections], sort_keys=True, default=str).encode())
        for p in scripts:
            h.update(p.read_bytes())
        h.update(json.dumps(_stamp(src)).encode())
        fp = h.hexdigest()[:16]
        prev = state.get(stage, {})
        outs_now = {str(p): _stamp(p) for p in outs if p.exists()}
        made_by_build = prev.get("outputs") == outs_now and len(outs_now) == len(outs)
        if not force and not upstream_ran and prev.get("fingerprint") == fp and made_by_build:
            print(f"[build] {stage}: up to date, skipped", flush=True)
            summary.append((stage, "skipped", 0.0))
            continue
        if outs_now and not made_by_build and not force:
            why = "changed since the last build" if prev else "not made by build (hand-built or older)"
            sys.exit(f"[build] {stage}: {', '.join(Path(p).name for p in outs_now)} {why}; "
                     f"rerun with --force to overwrite, or --out DIR for a trial build")
        cmd = [sys.executable, str(ST / "run.py"), name, stage]
        if stage != "slim":  # slim reads [slim] source itself
            cmd += ["--src", str(src)]
        if trial:
            cmd += ["--out", str(trial)]
        elif stage == "review":
            cmd += ["--out", str(inspect_dir)]
        print(f"[build] {stage}: running", flush=True)
        t0 = time.time()
        r = subprocess.run(cmd, cwd=ROOT)
        secs = time.time() - t0
        with log_path.open("a") as fh:
            fh.write(json.dumps({"date": dt.datetime.now().isoformat(timespec="seconds"), "stage": stage,
                                 "seconds": round(secs), "ok": r.returncode == 0, "trial": bool(trial)}) + "\n")
        if r.returncode != 0:
            state.pop(stage, None)
            state_path.write_text(json.dumps(state, indent=1))
            sys.exit(f"[build] {stage} failed after {secs:.0f} s; earlier stages are saved")
        if stage == "face" and not trial:  # the app and the review sheet read the layout from export/
            export.mkdir(parents=True, exist_ok=True)
            shutil.copy(work / f"{file}.layout.json", export / f"{file}.layout.json")
        state[stage] = {"fingerprint": fp, "outputs": {str(p): _stamp(p) for p in outs if p.exists()},
                        "date": dt.datetime.now().isoformat(timespec="seconds")}
        state_path.write_text(json.dumps(state, indent=1))
        upstream_ran = True
        summary.append((stage, "ran", secs))

    total = time.time() - t_all
    print("[build] stage        result   time")
    for stage, res, secs in summary:
        print(f"[build] {stage:12} {res:8} {secs:5.0f} s")
    print(f"[build] total {total / 60:.1f} min" + (f"; outputs in {trial}" if trial else ""))
