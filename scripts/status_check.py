#!/usr/bin/env python3
"""Find where characters/<name>/STATUS.md has drifted from the files, git and the app's pull requests.

Usage: python3 scripts/status_check.py [--root DIR] [--prs] [--app DIR] [--quiet]

  --root   the checkout to check (default: this script's ../)
  --prs    also ask GitHub (gh) about every "PR #N" / "pull request N" in a STATUS.md header;
           needs the network, so the session-start hook leaves it off
  --app    the Learning Studio checkout gh runs in (default ~/projects/learning_studio)
  --quiet  print nothing when there is no drift

Prints one line per problem, grouped by character, and exits 1 if there is any drift, else 0.
Standard library only; git is optional (no git, no git checks). In a linked worktree, files that
git ignores (models, blends) are looked up in the main checkout too, since only it has them.

What counts as drift:
  - a folder with no STATUS.md (unless it has REFERENCE.md: a folder of reference material, not a character);
    a STATUS.md whose Stage: starts with "retired" or "reference" is skipped
  - Current file: names a file that is not there
  - a stage row says todo or doing, but that stage's output is on disk
    (1 concept/brief.md, 4 a model in gen/, 7 a rig .blend in work/, 10 a .glb in export/)
  - the Stage: line is behind the furthest stage whose output is on disk
  - a stage row says done but stage 10's export is missing
  - Stage: complete while a row is still todo or doing
  - files in characters/<name>/ that git would commit but are not committed (untracked or modified)
  - stage 6 or 11 done with no "reviewer PASS" in its note
  - Stage: complete with stage 8 or 9 done but no "approved" in its note
  - with --prs: a PR named in the Stage/Next/Waiting lines that is already merged or closed
And for the repo: kb/ and scripts/ changes not committed, and local branches with commits not on main.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HEADER_KEYS = ("Stage", "Next", "Waiting for", "Current file")
ROW = re.compile(r"^\|\s*(\d+)\s*\|[^|]*\|[^|]*\|\s*([^|]*?)\s*\|(.*)$")
PR_REF = re.compile(r"(?:PR\s*#?|pull request\s+#?)(\d+)", re.I)

# Output that proves a stage ran: stage number -> globs under the character folder.
EVIDENCE = {
    1: ["concept/brief.md"],
    4: ["gen/*.glb", "gen/*.fbx", "gen/*.obj"],
    7: ["work/*rig*.blend", "work/*_rig.blend"],
    10: ["export/*.glb"],
}


# Gates a done row must show in its note: the reviewer's PASS (stages 6 and 11, any time) and a dated
# approval (stages 8 and 9, checked once the character is complete; before that the note may say
# "approval on review sheet").
REVIEWER_ROWS = (6, 11)
APPROVAL_ROWS = (8, 9)
REVIEWER_PASS = re.compile(r"reviewer PASS", re.I)
APPROVED = re.compile(r"\bapproved\b", re.I)


def parse_status(text: str) -> tuple[dict[str, str], dict[int, str], dict[int, str]]:
    header: dict[str, str] = {}
    rows: dict[int, str] = {}
    notes: dict[int, str] = {}
    for line in text.splitlines():
        line = line.rstrip("\r")
        for key in HEADER_KEYS:
            if line.startswith(key + ": ") and key not in header:
                header[key] = line[len(key) + 2:].strip()
        m = ROW.match(line)
        if m:
            rows[int(m.group(1))] = m.group(2).strip().lower()
            notes[int(m.group(1))] = m.group(3).strip().strip("|").strip()
    return header, rows, notes


def has_evidence(folders: list[Path], stage: int) -> list[str]:
    """Matches for the stage's output, looked up in each copy of the character folder."""
    found: list[str] = []
    for folder in folders:
        for pattern in EVIDENCE.get(stage, []):
            found += sorted(str(p.relative_to(folder)) for p in folder.glob(pattern))
        if found:
            break
    return found


def main_checkout(root: Path) -> Path | None:
    """The main checkout when root is a linked worktree (git-ignored models live only there), else None."""
    out = git(root, "worktree", "list", "--porcelain")
    if not out:
        return None
    first = out.splitlines()[0]
    if not first.startswith("worktree "):
        return None
    main = Path(first[len("worktree "):]).resolve()
    return None if main == root else main


def stage_number(stage_line: str) -> int | None:
    m = re.match(r"\s*(\d+)", stage_line)
    if m:
        return int(m.group(1))
    if stage_line.strip().lower().startswith("complete"):
        return 13
    return None


def is_open(state: str) -> bool:
    return state.startswith("todo") or state.startswith("doing")


def git(root: Path, *args: str) -> str | None:
    try:
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout if out.returncode == 0 else None


def uncommitted(root: Path, path: str) -> tuple[int, int]:
    """(untracked, modified) file counts under path that git would commit."""
    out = git(root, "status", "--porcelain", "--untracked-files=all", "--", path)
    if out is None:
        return 0, 0
    untracked = modified = 0
    for line in out.splitlines():
        if line.startswith("??"):
            untracked += 1
        elif line.strip():
            modified += 1
    return untracked, modified


def pr_states(numbers: set[int], app: Path) -> dict[int, str]:
    states: dict[int, str] = {}
    for n in sorted(numbers):
        try:
            out = subprocess.run(["gh", "pr", "view", str(n), "--json", "state"], cwd=app,
                                 capture_output=True, text=True, timeout=30)
            if out.returncode == 0:
                states[n] = json.loads(out.stdout)["state"]
        except (OSError, subprocess.TimeoutExpired, ValueError, KeyError):
            pass
    return states


def check_character(folder: Path, root: Path, use_git: bool,
                    main: Path | None = None) -> tuple[list[str], set[int], dict[str, str]]:
    problems: list[str] = []
    rel = folder.relative_to(root)
    copies = [folder] + ([main / rel] if main and (main / rel).is_dir() else [])
    status = folder / "STATUS.md"
    if not status.is_file():
        if (folder / "REFERENCE.md").is_file():
            return [], set(), {}
        return ["no STATUS.md (run the intake, or add REFERENCE.md if this folder is not a character)"], set(), {}
    header, rows, notes = parse_status(status.read_text(errors="replace"))
    stage_line = header.get("Stage", "")
    if stage_line.lower().startswith(("reference", "retired")):
        return [], set(), header

    current = header.get("Current file", "").strip()
    if current and current.lower() != "none":
        first = current.split()[0].rstrip(",;")
        if not any((c / first).exists() for c in copies):
            problems.append(f"Current file: {first} does not exist")

    furthest = 0
    for stage in sorted(EVIDENCE):
        found = has_evidence(copies, stage)
        if not found:
            continue
        furthest = max(furthest, stage)
        state = rows.get(stage, "")
        if is_open(state):
            problems.append(f"stage {stage} row says {state or 'nothing'}, but its output is there ({found[0]})")
    if rows.get(10, "").startswith("done") and not has_evidence(copies, 10):
        problems.append("stage 10 says done, but export/ has no .glb")

    number = stage_number(stage_line)
    if number is not None and furthest and number < furthest:
        problems.append(f"Stage: {stage_line} is behind the files (stage {furthest} output exists)")
    if number == 13:
        still = [n for n, s in sorted(rows.items()) if is_open(s)]
        if still:
            problems.append(f"Stage: complete, but rows {', '.join(map(str, still))} are still todo/doing")

    for n in REVIEWER_ROWS:
        if rows.get(n, "").startswith("done") and not REVIEWER_PASS.search(notes.get(n, "")):
            problems.append(f"stage {n} is done without a recorded reviewer PASS")
    if number == 13:
        for n in APPROVAL_ROWS:
            if rows.get(n, "").startswith("done") and not APPROVED.search(notes.get(n, "")):
                problems.append(f"stage {n} is done without a recorded approval")

    if use_git:
        untracked, modified = uncommitted(root, rel.as_posix())
        if untracked or modified:
            parts = []
            if untracked:
                parts.append(f"{untracked} untracked")
            if modified:
                parts.append(f"{modified} modified")
            problems.append(f"not committed: {', '.join(parts)} file(s) in {rel.as_posix()}/")

    prs: set[int] = set()
    settled: set[int] = set()  # PRs some header line already calls merged or closed
    for key in ("Stage", "Next", "Waiting for"):
        value = header.get(key, "")
        found = {int(n) for n in PR_REF.findall(value)}
        if re.search(r"\b(merged|closed)\b", value, re.I):
            settled |= found
        else:
            prs |= found
    prs -= settled
    return problems, prs, header


def check_repo(root: Path) -> list[str]:
    problems: list[str] = []
    for path in ("kb", "scripts", ".claude", "tests"):
        untracked, modified = uncommitted(root, path)
        if untracked or modified:
            problems.append(f"not committed: {untracked} untracked, {modified} modified file(s) in {path}/")
    branches = git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads")
    if branches and git(root, "rev-parse", "--verify", "-q", "refs/heads/main") is not None:
        for branch in branches.split():
            if branch == "main":
                continue
            ahead = git(root, "rev-list", "--count", f"refs/heads/main..refs/heads/{branch}")
            if ahead and ahead.strip() != "0":
                problems.append(f"branch {branch} has {ahead.strip()} commit(s) not on main")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--prs", action="store_true")
    ap.add_argument("--app", type=Path, default=Path.home() / "projects" / "learning_studio")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()
    root = args.root.resolve()
    use_git = git(root, "rev-parse", "--is-inside-work-tree") is not None
    main = main_checkout(root) if use_git else None

    report: list[str] = []
    for folder in sorted(p for p in (root / "characters").glob("*/") if p.is_dir()):
        problems, prs, header = check_character(folder, root, use_git, main)
        if prs and args.prs:
            for n, state in pr_states(prs, args.app).items():
                if state in ("MERGED", "CLOSED"):
                    problems.append(f"PR #{n} is {state.lower()}, but the STATUS.md header still names it as pending")
        report += [f"- {folder.name}: {p}" for p in problems]
    if use_git:
        report += [f"- repo: {p}" for p in check_repo(root)]

    if report:
        print("\n".join(report))
        return 1
    if not args.quiet:
        print("no drift")
    return 0


if __name__ == "__main__":
    sys.exit(main())
