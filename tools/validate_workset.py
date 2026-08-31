#!/usr/bin/env python3
"""Validate translation rows without attempting to judge translation quality."""
from __future__ import annotations
import argparse, json, re
from collections import Counter
from pathlib import Path

TOKEN_RE = re.compile(r"\{[^{}]+\}|%[0-9$]*[sdif]|\[[A-Za-z_]+(?:=[^\]]+)?\]")

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("workset",type=Path); ap.add_argument("--require-complete",action="store_true"); a=ap.parse_args()
    rows=[json.loads(x) for x in a.workset.read_text(encoding="utf-8").splitlines() if x.strip()]
    errors=[]; ids=Counter()
    for i,r in enumerate(rows,1):
        ids[r.get("id","")]+=1
        if not r.get("id") or not r.get("source_file") or not r.get("source"): errors.append(f"row {i}: missing identity/source")
        if a.require_complete and (r.get("status")!="done" or not r.get("translation","").strip()): errors.append(f"row {i} ({r.get('id')}): incomplete")
        if r.get("translation"):
            src=Counter(TOKEN_RE.findall(r["source"])); dst=Counter(TOKEN_RE.findall(r["translation"]))
            if src != dst: errors.append(f"row {i} ({r.get('id')}): placeholder/tag mismatch source={dict(src)} translation={dict(dst)}")
    errors.extend(f"duplicate id: {k}" for k,v in ids.items() if k and v>1)
    report={"rows":len(rows),"errors":len(errors),"require_complete":a.require_complete,"details":errors}
    print(json.dumps(report,ensure_ascii=False,indent=2)); return 1 if errors else 0
if __name__ == "__main__": raise SystemExit(main())

