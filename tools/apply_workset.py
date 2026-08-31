#!/usr/bin/env python3
"""Apply completed dialogue workset rows and emit a minimal PCK overlay."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

FIELD_RE = re.compile(r'("(?P<field>text|character|title|translation)"\s*:\s*")(?P<value>(?:\\.|[^"\\])*)(")')
KEY_RE = re.compile(r'("translation_key"\s*:\s*")(?P<value>(?:\\.|[^"\\])*)(")')


def godot_unescape(value: str) -> str:
    try:
        return json.loads('"' + value + '"')
    except json.JSONDecodeError:
        return value.replace('\\"', '"').replace('\\n', '\n').replace('\\\\', '\\')


def godot_escape(value: str) -> str:
    encoded = json.dumps(value, ensure_ascii=False)
    return encoded[1:-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("extracted_root", type=Path)
    ap.add_argument("workset", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--require-complete", action="store_true")
    args = ap.parse_args()
    rows = [json.loads(line) for line in args.workset.read_text(encoding="utf-8").splitlines() if line.strip()]
    missing = [r for r in rows if r.get("status") != "done" or not r.get("translation", "").strip()]
    if args.require_complete and missing:
        raise SystemExit(f"{len(missing)} workset entries are not marked done with a translation")
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        if not row.get("translation", "").strip():
            continue
        grouped.setdefault(row["source_file"], []).append(row)
    if args.out.exists():
        shutil.rmtree(args.out)
    args.out.mkdir(parents=True, exist_ok=True)
    changed = []
    for source_file, file_rows in grouped.items():
        source_path = args.extracted_root / Path(source_file)
        if not source_path.is_file():
            raise SystemExit(f"source resource not found: {source_file}")
        raw = source_path.read_bytes().replace(b"\0", b"")
        lines = raw.decode("utf-8", errors="strict").splitlines(keepends=True)
        by_line = {int(r["key"].rsplit(":", 1)[1]): r for r in file_rows}
        for line_no, row in by_line.items():
            index = line_no - 1
            if not 0 <= index < len(lines):
                raise SystemExit(f"line moved for {row['id']}: {source_file}:{line_no}")
            line = lines[index]
            match = FIELD_RE.search(line)
            if not match or match.group("field") != row.get("field"):
                raise SystemExit(f"field moved for {row['id']}: {source_file}:{line_no}")
            if godot_unescape(match.group("value")) != row["source"]:
                raise SystemExit(f"source mismatch for {row['id']}: {source_file}:{line_no}")
            replacement = match.group(1) + godot_escape(row["translation"]) + match.group(4)
            lines[index] = line[: match.start()] + replacement + line[match.end() :]
            # A dialogue line's translation key is intentionally changed to
            # the Chinese text, so it remains visible even without a locale UI.
            if row.get("field") == "text":
                for key_index in range(index + 1, min(index + 4, len(lines))):
                    key_match = KEY_RE.search(lines[key_index])
                    if not key_match:
                        continue
                    key_repl = key_match.group(1) + godot_escape(row["translation"]) + key_match.group(3)
                    lines[key_index] = lines[key_index][: key_match.start()] + key_repl + lines[key_index][key_match.end() :]
                    break
        destination = args.out / Path(source_file)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text("".join(lines), encoding="utf-8", newline="")
        changed.append(source_file)
    report = {"changed_resources": changed, "changed_count": len(changed), "missing_count": len(missing), "require_complete": args.require_complete}
    (args.out / "_overlay_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
