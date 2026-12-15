"""Shared helpers for the stage scripts (run inside Blender).

Every stage script is called as
  Blender -b --factory-startup [INPUT.blend] -P scripts/stages/<stage>.py -- --character NAME [--out DIR] [...]
and reads characters/NAME/character.toml. Outputs go to characters/NAME/work/ unless --out is given
(used to test the library without touching a character's real files).
"""
import argparse
import sys
import tomllib
from pathlib import Path
from typing import Any, cast

import bpy

ROOT = Path(__file__).resolve().parents[2]


class Ctx:
    def __init__(self, extra_args: list[tuple[str, dict[str, Any]]] | None = None) -> None:
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
        ap = argparse.ArgumentParser()
        ap.add_argument("--character", required=True)
        ap.add_argument("--out", default=None)
        for name, kw in extra_args or []:
            ap.add_argument(name, **kw)
        self.args = ap.parse_args(argv)
        self.name: str = self.args.character
        self.dir = ROOT / "characters" / self.name
        self.cfg: dict[str, Any] = tomllib.loads((self.dir / "character.toml").read_text())
        self.prefix: str = self.cfg["prefix"]  # object names: <Prefix>Body, <Prefix>Rig, ...
        self.file: str = self.cfg.get("file", self.name)  # file names: <file>_slim.blend, ...
        self.work = Path(self.args.out) if self.args.out else self.dir / "work"
        self.work.mkdir(parents=True, exist_ok=True)

    def section(self, key: str) -> dict[str, Any]:
        return cast(dict[str, Any], self.cfg.get(key, {}))

    def path(self, rel: str) -> Path:
        """A path from the config: relative to the character folder."""
        return self.dir / rel

    def out(self, suffix: str) -> Path:
        return self.work / f"{self.file}_{suffix}"

    @property
    def body(self) -> bpy.types.Object:
        return bpy.data.objects[f"{self.prefix}Body"]

    @property
    def rig(self) -> bpy.types.Object:
        return bpy.data.objects[f"{self.prefix}Rig"]


def log(stage: str, *parts: object) -> None:
    print(f"[{stage}]", *parts, flush=True)


def sstep(lo: float, hi: float, x: float) -> float:
    u = min(max((x - lo) / (hi - lo), 0.0), 1.0)
    return u * u * (3 - 2 * u)


def activate(obj: bpy.types.Object) -> None:
    vl = bpy.context.view_layer
    assert vl is not None
    for o in vl.objects:
        o.select_set(o == obj)
    vl.objects.active = obj


def tidy_weights(obj: bpy.types.Object, limit: int = 4, clean: float = 0.0) -> None:
    """Clean tiny weights, keep at most `limit` influences per vertex (glTF keeps 4), normalise."""
    activate(obj)
    if clean > 0:
        bpy.ops.object.vertex_group_clean(group_select_mode="ALL", limit=clean)
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=limit)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)


def copy_weights(src: bpy.types.Object, dst: bpy.types.Object) -> None:
    """Copy every vertex group from src to dst by nearest face, interpolated (Data Transfer)."""
    for vg in src.vertex_groups:
        if dst.vertex_groups.get(vg.name) is None:
            dst.vertex_groups.new(name=vg.name)
    dt = cast(bpy.types.DataTransferModifier, dst.modifiers.new("wt", "DATA_TRANSFER"))
    dt.object = src
    dt.use_vert_data = True
    dt.data_types_verts = {"VGROUP_WEIGHTS"}
    dt.vert_mapping = "POLYINTERP_NEAREST"
    dt.layers_vgroup_select_src = "ALL"
    dt.layers_vgroup_select_dst = "NAME"
    activate(dst)
    bpy.ops.object.modifier_move_to_index(modifier="wt", index=0)
    bpy.ops.object.modifier_apply(modifier="wt")


def tris(mesh: bpy.types.Mesh) -> int:
    return sum(p.loop_total - 2 for p in mesh.polygons)


def save_blend(path: Path | str) -> None:
    """Save the open file without Blender's <file>.blend1 copy of the old version (backups: git + scripts/backup.sh).
    Set here, not once at import: read_factory_settings resets the preference."""
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(path))
