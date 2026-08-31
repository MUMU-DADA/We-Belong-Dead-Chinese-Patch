#!/usr/bin/env python3
"""Extract human-readable strings from Godot OptimizedTranslation resources.

Godot 4 stores these resources as an RSCC header followed by independently
compressed Zstandard blocks. This inventory is intentionally separate from
the compiled resource; it is a translator aid and never replaces the PCK
resource by itself.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

_vendor = Path(__file__).resolve().parent / "zstd_lib"
if _vendor.is_dir():
    sys.path.insert(0, str(_vendor))
try:
    import zstandard  # type: ignore
except ImportError as exc:  # pragma: no cover - exercised by the wrapper
    raise SystemExit("zstandard is required; use the bundled development environment") from exc

TECHNICAL = {
    "OptimizedTranslation", "Translation", "resource_local_to_scene",
    "resource_name", "messages", "locale", "hash_table", "bucket_table",
    "strings", "script", "Resource", "Object", "Node", "Dictionary",
}
ASCII = re.compile(r"^[\x20-\x7e]+$")
NATURAL = re.compile(r"^[A-Za-z0-9 .,!?\u0027\-:;\u2019]+$")


def decompress_rscc(data: bytes) -> bytes:
    if data.startswith(b"RSRC"):
        return data
    if not data.startswith(b"RSCC"):
        raise ValueError("not an RSCC/RSRC translation resource")
    block_size = int.from_bytes(data[8:12], "little") or 4096
    output = bytearray()
    cursor = 0
    magic = bytes.fromhex("28b52ffd")
    while True:
        start = data.find(magic, cursor)
        if start < 0:
            break
        # Each frame is followed by another frame or EOF; the max output size
        # is enough to decode a block whose content size is omitted.
        output.extend(zstandard.ZstdDecompressor().decompress(data[start:], max_output_size=block_size))
        cursor = start + 4
    if not output:
        raise ValueError("RSCC contains no Zstandard blocks")
    return bytes(output)


def candidates(data: bytes):
    seen: set[str] = set()
    for segment in data.split(b"\0"):
        if not 2 <= len(segment) <= 512:
            continue
        try:
            value = segment.decode("utf-8")
        except UnicodeDecodeError:
            continue
        value = value.strip()
        if not value or value in TECHNICAL or not ASCII.match(value) or not NATURAL.match(value):
            continue
        letters = sum(ch.isalpha() for ch in value)
        if letters < 2 or letters / max(1, len(value)) < 0.35:
            continue
        # Hash fragments and binary field names have no natural word boundary.
        if " " not in value and not any(ch in value for ch in ".!?,'-:;()") and len(value) < 6:
            continue
        if value in seen:
            continue
        seen.add(value)
        yield value


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("resource", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--source-name", default="")
    args = ap.parse_args()
    strings = [s for s in candidates(decompress_rscc(args.resource.read_bytes())) if "://" not in s and not any(ch in s for ch in "<>[]{}~^|`")]
    source_name = args.source_name or args.resource.as_posix()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="\n") as f:
        for ordinal, source in enumerate(strings):
            key = f"{source_name}#{ordinal}"
            f.write(json.dumps({
                "id": hashlib.sha1(key.encode()).hexdigest()[:16],
                "source_file": source_name,
                "kind": "translation",
                "key": key,
                "source": source,
                "translation": "",
                "notes": "从 OptimizedTranslation 字符串表提取；需结合 UI/剧情上下文确认是否玩家可见。",
                "status": "todo",
            }, ensure_ascii=False) + "\n")
    print(json.dumps({"strings": len(strings), "output": str(args.out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
