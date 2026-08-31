#!/usr/bin/env python3
"""Produce a conservative QA report for a completed translation workset.

This does not judge literary quality. It highlights rows that still contain
large English word runs after Chinese text, which are useful review targets.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
CJK = re.compile(r"[\u3400-\u9fff]")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("workset", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--require-clean", action="store_true")
    args = ap.parse_args()
    rows = [json.loads(line) for line in args.workset.read_text(encoding="utf-8").splitlines() if line.strip()]
    mixed = []
    for row in rows:
        if row.get("field") != "text":
            continue
        translation = row.get("translation", "")
        # ``XX`` is an intentional unknown-date placeholder (for example
        # ``10/XX/20XX``), not untranslated prose.
        latin = [word for word in LATIN_WORD.findall(translation) if word.upper() != "XX"]
        if CJK.search(translation) and len(latin) >= 2:
            mixed.append({"id": row.get("id"), "key": row.get("key"), "latin_words": latin[:12]})
    report = {
        "rows": len(rows),
        "translated_rows": sum(bool(row.get("translation", "").strip()) for row in rows),
        "mixed_language_text_rows": len(mixed),
        "review_targets": mixed,
        "note": "混合语言行仅是审校提示，不等同于文学质量判定。",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    # ASCII JSON keeps Windows PowerShell 5.1 from misreading UTF-8 files.
    args.out.write_text(json.dumps(report, ensure_ascii=True, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=True))
    return 1 if args.require_clean and mixed else 0


if __name__ == "__main__":
    raise SystemExit(main())
