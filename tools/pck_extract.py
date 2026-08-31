#!/usr/bin/env python3
"""Extract a Godot PCK v3/v4 file using its uncompressed end index.

This game stores the index at the header's file_base offset and adds a
four-byte per-entry flags field. The script intentionally keeps every file,
including .godot imports, so later review can prove extraction completeness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path


def read_entries(blob: bytes):
    if blob[:4] != b"GDPC":
        raise ValueError("not a Godot PCK (missing GDPC magic)")
    pack_version, major, minor, patch, flags = struct.unpack_from("<IIIII", blob, 4)
    # Godot 4 PCK stores the data base at 0x18 and the directory index offset
    # at 0x20. Entry offsets are relative to the data base.
    file_base = struct.unpack_from("<Q", blob, 0x18)[0]
    directory_offset = struct.unpack_from("<Q", blob, 0x20)[0]
    if file_base >= len(blob):
        raise ValueError(f"file_base 0x{file_base:x} is outside the PCK")
    count = struct.unpack_from("<I", blob, directory_offset)[0]
    pos = directory_offset + 4
    entries = []
    for index in range(count):
        if pos + 4 > len(blob):
            raise ValueError(f"truncated path length at entry {index}")
        path_len = struct.unpack_from("<I", blob, pos)[0]
        pos += 4
        raw_path = blob[pos : pos + path_len]
        if len(raw_path) != path_len:
            raise ValueError(f"truncated path at entry {index}")
        pos += path_len
        if pos + 8 + 8 + 16 + 4 > len(blob):
            raise ValueError(f"truncated metadata at entry {index}")
        offset, size = struct.unpack_from("<QQ", blob, pos)
        pos += 16
        md5 = blob[pos : pos + 16]
        pos += 16
        entry_flags = struct.unpack_from("<I", blob, pos)[0]
        pos += 4
        path = raw_path.split(b"\0", 1)[0].decode("utf-8", "replace")
        absolute_offset = file_base + offset
        if absolute_offset + size > len(blob):
            raise ValueError(f"entry {index} at 0x{pos:x}: path_len={path_len}, path={path!r}, offset=0x{offset:x}, size={size}")
        entries.append({
            "path": path,
            "offset": offset,
            "absolute_offset": absolute_offset,
            "size": size,
            "md5": md5.hex(),
            "flags": entry_flags,
        })
    return {
        "pack_version": pack_version,
        "engine_version": [major, minor, patch],
        "pack_flags": flags,
        "file_base": file_base,
        "directory_offset": directory_offset,
        "entry_count": count,
        "entries": entries,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pck", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    blob = args.pck.read_bytes()
    index = read_entries(blob)
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = dict(index)
    manifest["source_sha256"] = hashlib.sha256(blob).hexdigest()
    manifest["files"] = []
    for entry in index["entries"]:
        relative = Path(entry["path"])
        # PCK paths are slash-separated and never allowed to escape output.
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"unsafe resource path: {entry['path']}")
        destination = args.out.joinpath(*relative.parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = blob[entry["absolute_offset"] : entry["absolute_offset"] + entry["size"]]
        destination.write_bytes(data)
        actual_md5 = hashlib.md5(data).hexdigest()
        record = dict(entry)
        record["content_md5"] = actual_md5
        record["md5_ok"] = actual_md5 == entry["md5"]
        manifest["files"].append(record)
    (args.out / "_pck_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"entry_count": index["entry_count"], "output": str(args.out), "md5_failures": sum(not x["md5_ok"] for x in manifest["files"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
