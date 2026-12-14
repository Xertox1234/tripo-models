#!/usr/bin/env python3
"""Knowledge base CLI for the character workshop.

Sources of truth (plain text, in git):
  kb/**/*.md             knowledge notes, split into sections by heading
  kb/log/runs.jsonl      one generation run per line (prompt log)
  kb/log/templates.jsonl shared prompts and system prompts that runs point to

kb/kb.sqlite is a throwaway index built from those files (gitignored). Every
command rebuilds it when a source file is newer, so it never goes stale.

  python3 kb/kb.py search "a-pose arms"        full-text search over notes and runs
  python3 kb/kb.py runs --character joe --purpose concept_sheet_3view
  python3 kb/kb.py show joe.r1.sheet1          one run, with its full prompt rendered
  python3 kb/kb.py template tpl.split4.shard2  one template
  python3 kb/kb.py lessons [--tag reference-leak]
  python3 kb/kb.py stats                       spend and counts per character/model
  python3 kb/kb.py log run.json                append run(s) (a JSON object or list; '-' = stdin)
  python3 kb/kb.py verdict joe.r1.sheet1 picked --result "..."   set a run's verdict (and result, tags)
  python3 kb/kb.py add-template t.json         append a template
  python3 kb/kb.py sql "select id, cost from runs where verdict='picked'"
"""
import argparse, json, os, re, sqlite3, sys

KB = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(KB, "kb.sqlite")
RUNS = os.path.join(KB, "log", "runs.jsonl")
TEMPLATES = os.path.join(KB, "log", "templates.jsonl")

PURPOSES = {"concept_sheet_3view", "concept_sheet_4view", "concept", "view_split", "view_from_ref",
            "edit_add_part", "edit", "layers", "transparent", "sprites", "perception", "upscale",
            "svg", "3d", "lessons", "test"}
VERDICTS = {"picked", "good", "mixed", "rejected", "failed", "lesson", "pending"}
REQUIRED = {"id", "date", "character", "purpose", "model"}


def sources():
    files = []
    for root, _dirs, names in os.walk(KB):
        if "/tests" in root.replace(KB, "") or "/node_modules" in root:
            continue
        files += [os.path.join(root, n) for n in names if n.endswith(".md")]
    return sorted(files) + [RUNS, TEMPLATES]


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def sections(path):
    """Split a markdown file into (heading, body) chunks at ## and ### headings."""
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)  # front matter
    out, head, buf = [], os.path.basename(path), []
    for line in text.splitlines():
        m = re.match(r"^(#{1,3}) (.+)", line)
        if m:
            if "".join(buf).strip():
                out.append((head, "\n".join(buf).strip()))
            head, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        out.append((head, "\n".join(buf).strip()))
    return out


def render(run, templates):
    t = templates.get(run.get("template"))
    if not t:
        return run.get("prompt", "")
    text = t["text"]
    for k, v in (run.get("vars") or {}).items():
        text = text.replace("{" + k + "}", v)
    return text


def has_fts(con):
    try:
        con.execute("create virtual table temp.t using fts5(x)")
        con.execute("drop table temp.t")
        return True
    except sqlite3.OperationalError:
        return False


def build(force=False):
    newest = max(os.path.getmtime(p) for p in sources() if os.path.exists(p))
    if not force and os.path.exists(DB) and os.path.getmtime(DB) >= newest:
        return sqlite3.connect(DB)
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    fts = has_fts(con)
    con.executescript("""
      create table docs(path text, heading text, body text);
      create table templates(id text primary key, kind text, character text, text text, json text);
      create table runs(id text primary key, date text, character text, round int, purpose text, model text,
        verdict text, cost real, task text, image text, file text, tags text, result text, prompt text,
        system_prompt text, settings text, refs text, source text, json text);
    """)
    for p in sources():
        if p.endswith(".md"):
            rel = os.path.relpath(p, KB)
            con.executemany("insert into docs values(?,?,?)", [(rel, h, b) for h, b in sections(p)])
    tpls = {t["id"]: t for t in read_jsonl(TEMPLATES)}
    for t in tpls.values():
        con.execute("insert into templates values(?,?,?,?,?)",
                    (t["id"], t.get("kind"), t.get("character"), t["text"], json.dumps(t)))
    for r in read_jsonl(RUNS):
        sysp = tpls.get(r.get("system_template"), {}).get("text", r.get("systemPrompt", ""))
        con.execute("insert or replace into runs values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            r["id"], r.get("date"), r.get("character"), r.get("round"), r.get("purpose"), r.get("model"),
            r.get("verdict"), r.get("cost"), r.get("task"), r.get("image"), r.get("file"),
            " ".join(r.get("tags", [])), r.get("result", ""), render(r, tpls), sysp,
            json.dumps(r.get("settings", {})), json.dumps(r.get("refs", [])), r.get("source", ""), json.dumps(r)))
    if fts:
        con.executescript("""
          create virtual table docs_fts using fts5(path, heading, body, tokenize='porter unicode61');
          insert into docs_fts select path, heading, body from docs;
          create virtual table runs_fts using fts5(id, tags, result, prompt, tokenize='porter unicode61');
          insert into runs_fts select id, tags, result, prompt from runs;
        """)
    con.commit()
    return con


def cmd_search(con, a):
    q = " ".join(a.query)
    fts = con.execute("select count(*) from sqlite_master where name='docs_fts'").fetchone()[0]
    if fts:
        terms = " OR ".join('"%s"' % w.replace('"', "") for w in q.split())
        docs = con.execute("select path, heading, snippet(docs_fts, 2, '[', ']', ' ... ', 24) from docs_fts "
                           "where docs_fts match ? order by bm25(docs_fts, 1, 4, 1) limit ?", (terms, a.limit)).fetchall()
        runs = con.execute("select id, snippet(runs_fts, 2, '[', ']', ' ... ', 20) from runs_fts "
                           "where runs_fts match ? order by bm25(runs_fts) limit ?", (terms, a.limit)).fetchall()
    else:
        like = "%" + q + "%"
        docs = [(p, h, b[:200]) for p, h, b in con.execute(
            "select path, heading, body from docs where body like ? or heading like ? limit ?", (like, like, a.limit))]
        runs = con.execute("select id, result from runs where result like ? or prompt like ? or tags like ? limit ?",
                           (like, like, like, a.limit)).fetchall()
    print("## Notes")
    for p, h, s in docs:
        print(f"- kb/{p} > {h}\n    {s.replace(chr(10), ' ')}")
    print("\n## Runs (python3 kb/kb.py show <id>)")
    for rid, s in runs:
        print(f"- {rid}: {s.replace(chr(10), ' ')}")


def cmd_runs(con, a):
    sql, args = "select id, date, purpose, model, verdict, cost, label from (select *, json_extract(json,'$.label') label from runs) where 1=1", []
    for col in ("character", "model", "purpose", "verdict"):
        v = getattr(a, col)
        if v:
            sql += f" and {col} like ?"
            args.append(f"%{v}%")
    if a.tag:
        sql += " and (' '||tags||' ') like ?"
        args.append(f"% {a.tag} %")
    for row in con.execute(sql + " order by date, id", args):
        rid, date, purpose, model, verdict, cost, label = row
        print(f"{rid:28} {date} {purpose:20} {model:28} {verdict or '':8} ${cost or 0:.3f} {label or ''}")


def cmd_show(con, a):
    row = con.execute("select json, prompt, system_prompt from runs where id=?", (a.id,)).fetchone()
    if not row:
        sys.exit(f"no run {a.id}")
    r = json.loads(row[0])
    r.pop("vars", None)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    if row[2]:
        print("\n--- systemPrompt ---\n" + row[2])
    print("\n--- prompt ---\n" + row[1])


def cmd_template(con, a):
    row = con.execute("select json from templates where id=?", (a.id,)).fetchone()
    if not row:
        sys.exit(f"no template {a.id}; have: " + ", ".join(r[0] for r in con.execute("select id from templates")))
    t = json.loads(row[0])
    print(f"{t['id']} ({t.get('kind')}, vars: {t.get('vars', [])})\n\n{t['text']}")


def cmd_lessons(con, a):
    sql, args = "select id, result from runs where verdict='lesson'", []
    if a.tag:
        sql += " and (' '||tags||' ') like ?"
        args.append(f"% {a.tag} %")
    for rid, res in con.execute(sql + " order by date, id", args):
        print(f"- {rid}: {res}")


def cmd_stats(con, _a):
    print("character        model                         runs   spend $")
    for row in con.execute("select character, model, count(*), round(sum(coalesce(cost,0)),2) from runs "
                           "where verdict!='lesson' group by 1,2 order by 1,2"):
        print(f"{row[0]:16} {row[1]:28} {row[2]:5} {row[3]:9}")
    print("total $", con.execute("select round(sum(coalesce(cost,0)),2) from runs").fetchone()[0])


def validate(r, existing):
    missing = REQUIRED - r.keys()
    if missing:
        sys.exit(f"{r.get('id')}: missing {sorted(missing)}")
    if r["id"] in existing:
        sys.exit(f"{r['id']}: id already logged")
    if r["purpose"] not in PURPOSES:
        sys.exit(f"{r['id']}: purpose must be one of {sorted(PURPOSES)}")
    if r.get("verdict") and r["verdict"] not in VERDICTS:
        sys.exit(f"{r['id']}: verdict must be one of {sorted(VERDICTS)}")
    if not (r.get("template") or r.get("prompt") or r["purpose"] in ("3d", "lessons", "upscale")):
        sys.exit(f"{r['id']}: give 'prompt' (word for word) or 'template' + 'vars'")


def load_input(path):
    data = json.load(sys.stdin if path == "-" else open(path, encoding="utf-8"))
    return data if isinstance(data, list) else [data]


def cmd_log(_con, a):
    existing = {r["id"] for r in read_jsonl(RUNS)}
    new = load_input(a.file)
    for r in new:
        validate(r, existing)
        existing.add(r["id"])
    with open(RUNS, "a", encoding="utf-8") as f:
        for r in new:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"logged {len(new)} run(s) to kb/log/runs.jsonl")


def cmd_verdict(_con, a):
    """Set the verdict (and optionally result and extra tags) of logged runs, in place."""
    if a.verdict not in VERDICTS:
        sys.exit(f"verdict must be one of {sorted(VERDICTS)}")
    runs = read_jsonl(RUNS)
    hit = [r for r in runs if r["id"] in a.ids]
    missing = set(a.ids) - {r["id"] for r in hit}
    if missing:
        sys.exit(f"not logged: {sorted(missing)}")
    for r in hit:
        r["verdict"] = a.verdict
        if a.result is not None:
            r["result"] = a.result
        if a.tag:
            r["tags"] = sorted(set(r.get("tags") or []) | set(a.tag))
    tmp = RUNS + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in runs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, RUNS)
    print(f"{len(hit)} run(s) set to {a.verdict}")


def cmd_add_template(_con, a):
    existing = {t["id"] for t in read_jsonl(TEMPLATES)}
    new = load_input(a.file)
    for t in new:
        if t["id"] in existing or not t.get("text"):
            sys.exit(f"{t['id']}: duplicate id or no text")
    with open(TEMPLATES, "a", encoding="utf-8") as f:
        for t in new:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    print(f"added {len(new)} template(s)")


def cmd_sql(con, a):
    cur = con.execute(a.query)
    print(" | ".join(d[0] for d in cur.description or []))
    for row in cur:
        print(" | ".join(str(x) for x in row))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("query", nargs="+"); s.add_argument("--limit", type=int, default=8)
    s = sub.add_parser("runs")
    for c in ("character", "model", "purpose", "verdict", "tag"):
        s.add_argument("--" + c)
    s = sub.add_parser("show"); s.add_argument("id")
    s = sub.add_parser("template"); s.add_argument("id")
    s = sub.add_parser("lessons"); s.add_argument("--tag")
    sub.add_parser("stats")
    s = sub.add_parser("log"); s.add_argument("file")
    s = sub.add_parser("verdict"); s.add_argument("ids", nargs="+"); s.add_argument("verdict")
    s.add_argument("--result"); s.add_argument("--tag", action="append")
    s = sub.add_parser("add-template"); s.add_argument("file")
    s = sub.add_parser("sql"); s.add_argument("query")
    sub.add_parser("build")
    a = p.parse_args()
    if a.cmd in ("log", "add-template", "verdict"):
        return {"log": cmd_log, "add-template": cmd_add_template, "verdict": cmd_verdict}[a.cmd](None, a)
    con = build(force=a.cmd == "build")
    if a.cmd == "build":
        print("built", DB, "| fts5:", has_fts(con))
        return
    {"search": cmd_search, "runs": cmd_runs, "show": cmd_show, "template": cmd_template, "lessons": cmd_lessons,
     "stats": cmd_stats, "sql": cmd_sql}[a.cmd](con, a)


if __name__ == "__main__":
    main()
