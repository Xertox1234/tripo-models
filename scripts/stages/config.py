"""Check a character.toml before any Blender stage runs (plain Python, no bpy).

  .venv/bin/python scripts/stages/config.py [NAME ...]     check these characters (default: every one with a toml)

Catches what Blender would otherwise ignore or fail on late: unknown keys (a typo silently falls back to the
default), wrong types, missing required keys, and files the config names that don't exist.
Errors stop run.py; warnings are printed. Keep SCHEMA in step with the stage scripts when a key is added.
"""
from __future__ import annotations

import os
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CHARS = Path(os.environ.get("CHARACTERS_DIR", ROOT / "characters"))  # tests point this at a temp folder

NUM = "num"; INT = "int"; STR = "str"; BOOL = "bool"
def vec(n: int) -> tuple[str, int]: return ("vec", n)          # list of n numbers
def enum(*v: str) -> tuple[str, tuple[str, ...]]: return ("enum", v)
NUMS = ("nums", 0)                                                # list of numbers, any length
STRS = ("strs", 0)                                                # list of strings

GLOW_RULE = {"value_min": NUM, "sat_min": NUM, "sat_max": NUM, "blue_over_red_max": NUM,
             "red_over_mingb_max": NUM, "red_ge_green": BOOL}
BONE = {"name": STR, "head": vec(3), "tail": vec(3), "parent": STR, "connect": BOOL, "side": BOOL, "chain": INT}
FIX = {"kind": enum("fade", "take"), "groups": STRS, "group": STR, "axis": enum("x", "y", "z", "absx"),
       "range": vec(2), "keep": enum("below", "above"), "to": STR, "keep_if_z_above": NUM, "z": vec(2), "absx": vec(2)}

# key -> type, or a dict for a table, or ("table[]", dict) for an array of tables.
SCHEMA: dict[str, Any] = {
    "prefix": STR, "file": STR, "body_type": enum("biped", "quadruped"),
    "slim": {"source": STR, "height": NUM, "mirror": enum("-X", "+X", ""), "sharp_deg": NUM, "texture": INT,
             "face_check": NUM, "weld_relative": BOOL,
             "glow": {**GLOW_RULE, "any": ("table[]", GLOW_RULE), "strength": NUM, "tint": STR, "tint_mix": NUM,
                      "tint_push": NUM}},
    "rig": {"template": enum("biped", "quadruped"), "weights": enum("heat", "voxel"), "voxel_size": NUM,
            "bones": ("table[]", BONE), "fix": ("table[]", FIX), "ears": BOOL, "tail": BOOL, "tail_bones": INT,
            "adjust": "any"},
    "clips": {"template": enum("biped_long_arm", "biped_stocky", "biped_chibi", "quadruped"), "extras": STRS,
              "tempo": NUM, "amplitude": NUM, "bounce": NUM, "extra": STR},
    "face": {"centre": vec(2), "half": vec(2), "n": NUM, "gap": NUM, "eyes": vec(3), "notch": vec(3),
             "layout": {"eye_u": NUM, "eye_v": NUM, "eye_rv": NUM}, "weights": enum("copy", "head"), "drop": STRS,
             "extra": STR},
    "export": {"target_mb": NUM, "quantize_normal": INT, "ratio_min": NUM, "steps": INT},
    "review": {"app": STR, "strengths": NUMS},
}
REQUIRED = ["prefix", "slim", "slim.source"]
# keys a stage needs before it can run (a new character fills [face] only at stage 9)
NEEDS = {"rig": ["rig"], "clips": ["clips"],
         "face": ["face", "face.centre", "face.half", "face.layout", "face.layout.eye_u", "face.layout.eye_v",
                  "face.layout.eye_rv"]}
NEEDS["fit-export"] = NEEDS["build"] = NEEDS["review"] = NEEDS["face"] + ["rig", "clips"]
FILES = ["slim.source", "face.extra", "clips.extra"]   # paths relative to the character folder


def _type_ok(spec: Any, v: Any) -> str | None:
    if spec == "any":
        return None
    if spec == NUM:
        return None if isinstance(v, (int, float)) and not isinstance(v, bool) else "a number"
    if spec == INT:
        return None if isinstance(v, int) and not isinstance(v, bool) else "a whole number"
    if spec == STR:
        return None if isinstance(v, str) else "a string"
    if spec == BOOL:
        return None if isinstance(v, bool) else "true or false"
    kind, arg = spec
    if kind == "enum":
        return None if v in arg else "one of " + ", ".join(arg)
    if kind == "vec":
        ok = isinstance(v, list) and len(v) == arg and all(isinstance(x, (int, float)) for x in v)
        return None if ok else f"a list of {arg} numbers"
    if kind == "nums":
        return None if isinstance(v, list) and all(isinstance(x, (int, float)) for x in v) else "a list of numbers"
    if kind == "strs":
        return None if isinstance(v, list) and all(isinstance(x, str) for x in v) else "a list of strings"
    return None


def _walk(schema: dict[str, Any], data: dict[str, Any], path: str, errors: list[str]) -> None:
    for k, v in data.items():
        key = f"{path}.{k}" if path else k
        if k not in schema:
            near = [s for s in schema if s.replace("_", "") == k.replace("_", "") or s.startswith(k[:3])]
            errors.append(f"unknown key {key}" + (f" (did you mean {', '.join(near)}?)" if near else ""))
            continue
        spec = schema[k]
        if isinstance(spec, dict):
            if not isinstance(v, dict):
                errors.append(f"{key} must be a table")
            else:
                _walk(spec, v, key, errors)
        elif isinstance(spec, tuple) and spec[0] == "table[]":
            if not isinstance(v, list) or not all(isinstance(x, dict) for x in v):
                errors.append(f"{key} must be a list of tables")
            else:
                for i, item in enumerate(v):
                    _walk(spec[1], item, f"{key}[{i}]", errors)
        else:
            want = _type_ok(spec, v)
            if want:
                errors.append(f"{key} must be {want} (got {v!r})")


def _get(cfg: dict[str, Any], dotted: str) -> Any:
    cur: Any = cfg
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def check(name: str, stage: str | None = None) -> tuple[list[str], list[str]]:
    """(errors, warnings) for characters/NAME/character.toml; with a stage, also the keys that stage needs."""
    cdir = CHARS / name
    path = cdir / "character.toml"
    if not path.exists():
        return [f"{path} not found"], []
    try:
        cfg = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        return [f"not valid TOML: {e}"], []
    errors: list[str] = []
    warnings: list[str] = []
    _walk(SCHEMA, cfg, "", errors)
    errors += [f"missing {k}" for k in REQUIRED if _get(cfg, k) is None]
    errors += [f"missing {k} (needed by {stage})" for k in NEEDS.get(stage or "", []) if _get(cfg, k) is None]
    for k in FILES:
        rel = _get(cfg, k)
        if isinstance(rel, str) and not (cdir / rel).exists():
            (warnings if k == "slim.source" else errors).append(f"{k}: {rel} does not exist")
    rig = cfg.get("rig", {})
    if isinstance(rig, dict) and "rig" in cfg and not rig.get("bones") and not rig.get("template"):
        errors.append("rig needs bones or a template")
    for i, b in enumerate(rig.get("bones", []) if isinstance(rig, dict) else []):
        for k in ("name", "head", "tail"):
            if isinstance(b, dict) and k not in b:
                errors.append(f"rig.bones[{i}] missing {k}")
    for i, f in enumerate(rig.get("fix", []) if isinstance(rig, dict) else []):
        if isinstance(f, dict) and "kind" not in f:
            errors.append(f"rig.fix[{i}] missing kind")
    ex = cfg.get("export", {})
    if isinstance(ex, dict) and ex.get("target_mb", 0.98) > 1.0:
        warnings.append(f"export.target_mb {ex['target_mb']} is over the 1 MB budget")
    if "review" not in cfg:
        warnings.append("no [review] section: the review sheet uses defaults (strengths 0, 0.4, 0.8; no app views)")
    return errors, warnings


def main() -> None:
    names = sys.argv[1:] or sorted(p.parent.name for p in CHARS.glob("*/character.toml"))
    bad = 0
    for n in names:
        errors, warnings = check(n)
        print(f"{n}: " + ("ok" if not errors else f"{len(errors)} error(s)") + (f", {len(warnings)} warning(s)" if warnings else ""))
        for e in errors:
            print(f"  error: {e}")
        for w in warnings:
            print(f"  warning: {w}")
        bad += bool(errors)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
