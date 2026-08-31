#!/usr/bin/env python3
"""Build a stable JSONL translation workset from the extraction inventory."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path

VISIBLE_ROOTS = (".godot/imported/", "Translations/")
SKIP_PARTS = ("addons/", ".import")

def kind(path: str) -> str:
    if path.startswith("Dialogues/") or "dialogue" in path.lower(): return "dialogue"
    if path.startswith("Translations/") or path.endswith((".po", ".translation")): return "translation"
    if path.startswith(("Scenes/", "Prefab Nodes/", "AutoLoads/")): return "menu" if "Menu" in path else "other_visible"
    return "other_visible"

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("inventory", type=Path); ap.add_argument("--out", type=Path, required=True); a=ap.parse_args()
    inventory=json.loads(a.inventory.read_text(encoding="utf-8")); rows=[]
    root=a.inventory.parent.parent / "extracted" / "pck"
    # Dialogue Manager's imported .tres files are text resources and retain the
    # original dialogue lines even though the source .dialogue files are absent.
    for record in inventory:
        path=record["path"]
        if not path.startswith(".godot/imported/") or "dialogue-" not in path.lower() or not path.endswith(".tres"): continue
        file_path=root / Path(path)
        if not file_path.exists(): continue
        raw=file_path.read_bytes().replace(b"\0", b"")
        lines=raw.decode("utf-8", errors="replace").splitlines()
        for line_no,line in enumerate(lines, 1):
            match=re.search(r'"(text|character|title|translation)"\s*:\s*"((?:\\.|[^"\\])*)"', line)
            if not match: continue
            raw_value=match.group(2)
            try: source=json.loads('"'+raw_value+'"')
            except json.JSONDecodeError: source=raw_value.replace('\\"','"').replace('\\n','\n')
            if not source.strip() or source.startswith("res://"): continue
            key=f"{path}:{line_no}"
            digest=hashlib.sha1(key.encode()).hexdigest()[:16]
            context="\n".join(lines[max(0,line_no-3):min(len(lines),line_no+2)])
            rows.append({"id":digest,"source_file":path,"kind":"dialogue","field":match.group(1),"key":key,"source":source,"context":context,"translation":"","notes":"","status":"todo"})
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows: f.write(json.dumps(row, ensure_ascii=False)+"\n")
    print(json.dumps({"work_items":len(rows),"output":str(a.out)},ensure_ascii=False)); return 0
if __name__ == "__main__": raise SystemExit(main())
