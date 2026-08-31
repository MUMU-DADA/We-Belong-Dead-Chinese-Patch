#!/usr/bin/env python3
"""Create a reviewable inventory of text-bearing Godot resources."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ASCII_RUN = re.compile(rb"[\x20-\x7e]{4,}")
UTF8_RUN = re.compile(rb"(?:[\x20-\x7e]|[\xc2-\xf4][\x80-\xbf]){4,}")
TEXT_EXT = {".csv", ".po", ".txt", ".json", ".cfg", ".gdshader", ".translation", ".tres", ".res", ".scn", ".remap", ".import", ".binary"}


def runs(data: bytes):
    seen = set()
    for pattern in (ASCII_RUN, UTF8_RUN):
        for match in pattern.finditer(data):
            value = match.group().decode("utf-8", "replace").strip()
            if len(value) >= 4 and value not in seen:
                seen.add(value)
                yield value


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    records = []
    for path in sorted(args.root.rglob("*")):
        if not path.is_file() or path.name.startswith("_"):
            continue
        data = path.read_bytes()
        suffix = path.suffix.lower()
        found = list(runs(data)) if suffix in TEXT_EXT or b"res://" in data or b"msgid" in data else []
        records.append({
            "path": path.relative_to(args.root).as_posix(),
            "size": len(data),
            "extension": suffix,
            "text_candidate": bool(found),
            "runs": found,
        })
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    candidates = [r for r in records if r["text_candidate"]]
    print(json.dumps({"files_scanned": len(records), "text_candidates": len(candidates), "output": str(args.out)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

