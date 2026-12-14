#!/usr/bin/env python3
"""Run one Runware generation from a job file, save the output, and log it with its cost.

  python3 scripts/gen/runware.py run JOB.json [--dry-run]   submit, poll, download, log
  python3 scripts/gen/runware.py resume JOB.json            pick up a run that was cut off
  python3 scripts/gen/runware.py balance                    show the Runware account balance

Every run is appended to kb/log/runs.jsonl (verdict "pending", the real cost Runware charged).
Later: `python3 kb/kb.py verdict RUN_ID picked --result "what it got right and wrong"`.

Job file (JSON). Run-log fields are copied as they are (see kb/README.md, "Run format"):
  id          run id, <character>.r<round>.<name>; with numberResults > 1 the runs get -1, -2, ...
  character, round, purpose, label, tags, source
  out         where to save the result, relative to the repo root (extension from the format);
              with several results: name-1.png, name-2.png ...
  prompt      the prompt word for word, or
  template + vars   a prompt template from kb/log/templates.jsonl ({var} filled from vars)
  system_template   a systemPrompt template (images only), or settings.systemPrompt in request
  refs        list of {"uuid": ..., "role": ...} (earlier Runware images) or {"file": path, "role": ...}
              (a local image, sent as a data URI; Meshy refuses uploads, so give it Runware UUIDs).
              NB3: inputs.referenceImages; Meshy: inputs.images, front first.
  request     the Runware task fields: model (required), width/height/resolution, outputFormat,
              numberResults, settings {...}. taskType, taskUUID, prompt, refs and delivery are added here.

The API key comes from $RUNWARE_API_KEY or the macOS Keychain item "runware"
(security add-generic-password -s runware -a "$USER" -w). Standard library only (Python 3.9+).
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import mimetypes
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
API = "https://api.runware.ai/v1"
RUNS = ROOT / "kb/log/runs.jsonl"
TEMPLATES = ROOT / "kb/log/templates.jsonl"
PENDING = ROOT / "kb/log/pending"          # one file per submitted task until it is logged (gitignored)
LOG_FIELDS = ("id", "character", "round", "purpose", "label", "tags", "source", "template", "vars",
              "system_template", "prompt")


def kb_purposes() -> set[str]:
    """The run purposes kb.py accepts (one list, kept in kb/kb.py)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("kb_cli", ROOT / "kb/kb.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return set(getattr(mod, "PURPOSES"))


def api_key() -> str:
    key = os.environ.get("RUNWARE_API_KEY")
    if key:
        return key.strip()
    r = subprocess.run(["security", "find-generic-password", "-s", "runware", "-w"],
                       capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip()
    sys.exit('no Runware key: set RUNWARE_API_KEY, or run\n'
             '  security add-generic-password -s runware -a "$USER" -w\n'
             'and paste the key when asked')


def post(tasks: list[dict]) -> dict:
    req = urllib.request.Request(API, data=json.dumps(tasks).encode(), method="POST", headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {api_key()}"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        try:
            return json.loads(body)
        except ValueError:
            sys.exit(f"Runware HTTP {e.code}: {body[:500]}")


def templates() -> dict:
    if not TEMPLATES.exists():
        return {}
    return {t["id"]: t for t in map(json.loads, TEMPLATES.read_text().splitlines()) if t}


def fill(tid: str, vars_: dict | None) -> str:
    t = templates().get(tid)
    if not t:
        sys.exit(f"template {tid} not in kb/log/templates.jsonl")
    text = t["text"]
    for k, v in (vars_ or {}).items():
        text = text.replace("{" + k + "}", str(v))
    left = [v for v in t.get("vars", []) if "{" + v + "}" in text]
    if left:
        sys.exit(f"template {tid}: vars not given: {left}")
    return text


def ref_value(ref: dict, is_3d: bool) -> str:
    if ref.get("uuid"):
        return ref["uuid"]
    if ref.get("url"):
        return ref["url"]
    path = ROOT / ref["file"]
    if is_3d:
        sys.exit(f"{ref['file']}: Meshy refuses uploaded images; regenerate the view on Runware "
                 "(an NB3 copy edit) and pass its uuid")
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def build(job: dict) -> tuple[dict, bool]:
    req = dict(job["request"])
    model = req.get("model") or sys.exit("request.model is required")
    is_3d = model.startswith(("meshy:", "tripo:", "rodin:")) or job.get("purpose") == "3d"
    task = {"taskType": "3dInference" if is_3d else "imageInference", "taskUUID": str(uuid.uuid4()),
            "deliveryMethod": "async", "includeCost": True, **req}
    prompt = job.get("prompt") or (fill(job["template"], job.get("vars")) if job.get("template") else None)
    if prompt:
        task["positivePrompt"] = prompt
    if job.get("system_template"):
        task.setdefault("settings", {})["systemPrompt"] = fill(job["system_template"], job.get("vars"))
    refs = job.get("refs") or []
    if refs:
        task.setdefault("inputs", {})["images" if is_3d else "referenceImages"] = [ref_value(r, is_3d) for r in refs]
    if not prompt and not (is_3d and refs) and req.get("settings", {}).get("task") != "upscale":
        sys.exit("give prompt, template, or (3D) refs")
    return task, is_3d


def poll(task_uuid: str, is_3d: bool, timeout_s: int) -> list[dict]:
    t0, wait = time.time(), (10 if is_3d else 4)
    while True:
        r = post([{"taskType": "getResponse", "taskUUID": task_uuid}])
        if r.get("errors"):
            sys.exit(f"task {task_uuid} failed: {r['errors']}")
        items = [d for d in r.get("data", []) if d.get("taskUUID") == task_uuid]
        done = [d for d in items if d.get("status") == "success"]
        if items and all(d.get("status") == "success" for d in items):
            return done
        if time.time() - t0 > timeout_s:
            sys.exit(f"still running after {timeout_s} s; later: runware.py resume (task {task_uuid})")
        prog = next((d.get("progress") for d in items if d.get("progress") is not None), None)
        print(f"  {int(time.time() - t0)} s" + (f", {prog}%" if prog is not None else ""), flush=True)
        time.sleep(wait)


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=300) as r:
        dest.write_bytes(r.read())


def outputs(item: dict) -> list[tuple[str, str, str]]:
    """(uuid, url, role) for every file in one result: the image, its layers, or the 3D files."""
    files = []
    if item.get("imageURL"):
        files.append((item.get("imageUUID", ""), item["imageURL"], "image"))
    for i, layer in enumerate((item.get("outputs") or {}).get("layers") or []):
        files.append((layer.get("uuid", ""), layer["url"], f"layer{layer.get('zIndex', i + 1)}"))
    for f in (item.get("outputs") or {}).get("files") or []:
        files.append((f.get("uuid", ""), f["url"], f.get("role") or "model"))
    return files


def finish(job: dict, task: dict, items: list[dict], started: float) -> None:
    fmt = (task.get("outputFormat") or ("GLB" if task["taskType"] == "3dInference" else "JPG")).lower()
    out = Path(job["out"])
    stem, ext = (out.with_suffix(""), out.suffix or f".{fmt}")
    existing = {json.loads(line)["id"] for line in RUNS.read_text().splitlines() if line.strip()}
    runs = []
    for n, item in enumerate(items, 1):
        rid = job["id"] if len(items) == 1 else f"{job['id']}-{n}"
        if rid in existing:
            sys.exit(f"{rid} already logged; give the job a new id")
        base = Path(f"{stem}-{n}") if len(items) > 1 else stem
        saved = []
        for fuuid, url, role in outputs(item):
            dest = ROOT / (f"{base}{ext}" if role in ("image", "model") else f"{base}_{role}{Path(url).suffix or ext}")
            download(url, dest)
            saved.append({"uuid": fuuid, "role": role, "file": str(dest.relative_to(ROOT))})
        run = {k: job[k] for k in LOG_FIELDS if job.get(k) is not None}
        run.update({
            "id": rid, "date": dt.date.today().isoformat(), "model": task["model"],
            "settings": {k: v for k, v in task.items() if k not in (
                "taskType", "taskUUID", "deliveryMethod", "includeCost", "model", "positivePrompt", "inputs")},
            "refs": [{"n": i + 1, **{k: v for k, v in r.items() if k in ("uuid", "file", "url", "role")}}
                     for i, r in enumerate(job.get("refs") or [])] or None,
            "task": task["taskUUID"], "image": saved[0]["uuid"] if saved else None,
            "file": saved[0]["file"] if saved else None, "outputs": saved,
            "cost": round(float(item.get("cost") or 0), 4), "seconds": round(time.time() - started),
            "verdict": "pending", "result": "", "tags": job.get("tags") or [],
        })
        if job.get("template"):
            run.pop("prompt", None)
        runs.append(run)
    with RUNS.open("a", encoding="utf-8") as f:
        for run in runs:
            f.write(json.dumps(run, ensure_ascii=False) + "\n")
    total = sum(r["cost"] for r in runs)
    for r in runs:
        print(f"{r['id']}: {r['file']}  uuid {r['image']}  ${r['cost']:.4f}")
    print(f"logged {len(runs)} run(s), ${total:.4f}, {runs[0]['seconds']} s. "
          f"Set the verdict: python3 kb/kb.py verdict ID picked|good|mixed|rejected --result '...'")


def cmd_run(a) -> None:
    job = json.loads(Path(a.job).read_text())
    for k in ("id", "character", "purpose", "out", "request"):
        if k not in job:
            sys.exit(f"job needs '{k}'")
    purposes = kb_purposes()
    if job["purpose"] not in purposes:
        sys.exit(f"purpose must be one of {sorted(purposes)}")
    task, is_3d = build(job)
    if a.dry_run:
        shown = json.loads(json.dumps(task))
        for k in ("images", "referenceImages"):
            vals = shown.get("inputs", {}).get(k)
            if vals:
                shown["inputs"][k] = [v[:40] + "..." if v.startswith("data:") else v for v in vals]
        print(json.dumps(shown, indent=2))
        return
    PENDING.mkdir(parents=True, exist_ok=True)
    pending = PENDING / f"{job['id']}.json"
    if pending.exists():
        sys.exit(f"{job['id']} was submitted before and not logged: runware.py resume {a.job}")
    started = time.time()
    r = post([task])
    if r.get("errors"):
        sys.exit(f"Runware refused the task: {r['errors']}")
    pending.write_text(json.dumps({"task": task, "started": started}, indent=1))
    print(f"submitted {task['taskType']} {task['taskUUID']} ({task['model']})", flush=True)
    items = poll(task["taskUUID"], is_3d, a.timeout)
    finish(job, task, items, started)
    pending.unlink()


def cmd_resume(a) -> None:
    job = json.loads(Path(a.job).read_text())
    pending = PENDING / f"{job['id']}.json"
    if not pending.exists():
        sys.exit(f"nothing pending for {job['id']}")
    p = json.loads(pending.read_text())
    items = poll(p["task"]["taskUUID"], p["task"]["taskType"] == "3dInference", a.timeout)
    finish(job, p["task"], items, p["started"])
    pending.unlink()


def cmd_balance(_a) -> None:
    r = post([{"taskType": "accountManagement", "taskUUID": str(uuid.uuid4()), "operation": "getDetails"}])
    for d in r.get("data", []):
        print(f"balance ${d.get('balance')}; spent today ${((d.get('usage') or {}).get('today') or {}).get('credits')}, "
              f"last 30 days ${((d.get('usage') or {}).get('last30Days') or {}).get('credits')}")
    if r.get("errors"):
        sys.exit(str(r["errors"]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("run"); s.add_argument("job"); s.add_argument("--dry-run", action="store_true")
    s.add_argument("--timeout", type=int, default=900)
    s = sub.add_parser("resume"); s.add_argument("job"); s.add_argument("--timeout", type=int, default=900)
    sub.add_parser("balance")
    a = ap.parse_args()
    {"run": cmd_run, "resume": cmd_resume, "balance": cmd_balance}[a.cmd](a)


if __name__ == "__main__":
    main()
