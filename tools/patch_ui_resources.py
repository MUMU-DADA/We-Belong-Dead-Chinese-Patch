#!/usr/bin/env python3
"""Patch Godot 4 exported UI resources and provide a CJK FontFile fallback.

The game ships its scenes as binary RSRC resources.  This tool edits only
length-prefixed Variant strings and external FontFile references, preserving
the rest of each resource and updating internal resource offsets when a
string changes size.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "zstd_lib"))
import zstandard


RSRC = b"RSRC"
RSCC = b"RSCC"
VARIANT_STRING = 5
VARIANT_PACKED_BYTE_ARRAY = 31
FONT_UID = 6197438144945310731
FONT_PATH = "res://fonts/Foxlite Script.otf"


SCENE_TRANSLATIONS: dict[str, dict[str, str]] = {
    "export-2171f9ad5db36042ba5bfe991db0b92c-VNGlobal.scn": {
        "PAUSE": "暂停",
        "> Windowed": "> 窗口化",
        "> Full Screen": "> 全屏",
        "> Borderless": "> 无边框",
        "-WINDOW MODE-": "-窗口模式-",
        "> Slow": "> 慢",
        "> Normal": "> 正常",
        "> Fast": "> 快",
        "> Off": "> 关闭",
        "-TEXT SPEED-": "-文字速度-",
        "> Unseen": "> 未读",
        "> All": "> 全部",
        "-SKIP TEXT-": "-跳过文字-",
        "Master Volume": "主音量",
        "Music Volume": "音乐音量",
        "SFX Volume": "音效音量",
        "VHS TOGGLE": "VHS 开关",
        "MAIN MENU": "主菜单",
        "SAVE": "保存",
        " CLOSE ": " 关闭 ",
        "[center][u]> PAUSED": "[center][u]> 暂停",
        "LOGS": "历史记录",
        "[center]LOGS": "[center]历史记录",
    },
    "export-2eb3373091311b233fea93475c399c90-MainMenu.scn": {
        " Play ": " 开始游戏 ",
        " Continue ": " 继续游戏 ",
        " Credits ": " 制作人员 ",
        " Settings ": " 设置 ",
        " Quit ": " 退出游戏 ",
        "Back": "返回",
        "Full Screen": "全屏",
        "Windowed": "窗口化",
        "Borderless": "无边框",
        "Window Mode": "窗口模式",
        "Off": "关闭",
        "Unseen": "未读",
        "All": "全部",
        "Skip Text": "跳过文字",
        "Slow": "慢",
        "Normal": "正常",
        "Fast": "快",
        "Text Speed\n": "文字速度\n",
        "English": "简体中文",
        "Korean": "韩语",
        "Language": "语言",
        "Master Volume": "主音量",
        "Music Volume": "音乐音量",
        "SFX Volume": "音效音量",
        "Character Voice Volume": "角色语音音量",
        "VHS TOGGLE": "VHS 开关",
    },
    "export-9b40fc758047ead916e9c68c4b1d9e30-save_menu.scn": {
        "[center][u]==SAVE==": "[center][u]==存档==",
        "SAVE FILE NAME...": "输入存档名...",
        "SaveFile01": "存档01",
        "SAVE": "保存",
        "LOAD": "读取",
        "DELETE": "删除",
    },
}


def u32(data: bytes | bytearray, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def u64(data: bytes | bytearray, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def read_pascal(data: bytes | bytearray, offset: int) -> tuple[int, str]:
    length = u32(data, offset)
    end = offset + 4 + length
    if length == 0:
        return end, ""
    raw = bytes(data[offset + 4 : end])
    if raw.endswith(b"\0"):
        raw = raw[:-1]
    return end, raw.decode("utf-8")


def pascal(value: str) -> bytes:
    raw = value.encode("utf-8") + b"\0"
    return struct.pack("<I", len(raw)) + raw


def unwrap(blob: bytes) -> tuple[bool, bytes]:
    if blob[:4] == RSRC:
        return False, blob
    if blob[:4] != RSCC:
        raise ValueError("unsupported Godot resource header")
    block_size = u32(blob, 8)
    block_count = (u32(blob, 12) + block_size - 1) // block_size
    sizes_start = 16
    frame_start = sizes_start + block_count * 4
    chunks: list[bytes] = []
    cursor = frame_start
    decompressor = zstandard.ZstdDecompressor()
    for index in range(block_count):
        size = u32(blob, sizes_start + index * 4)
        frame = blob[cursor : cursor + size]
        chunks.append(decompressor.decompress(frame, max_output_size=block_size))
        cursor += size
    payload = b"".join(chunks)
    if not payload.endswith(RSRC):
        raise ValueError("compressed resource payload has no RSRC footer")
    return True, payload


def wrap(payload: bytes, block_size: int = 4096) -> bytes:
    if not payload.endswith(RSRC):
        raise ValueError("resource payload must end with RSRC footer")
    compressor = zstandard.ZstdCompressor(level=19)
    chunks = [payload[i : i + block_size] for i in range(0, len(payload), block_size)]
    compressed = [compressor.compress(chunk) for chunk in chunks]
    header = RSCC + struct.pack("<III", 2, block_size, len(payload))
    header += b"".join(struct.pack("<I", len(chunk)) for chunk in compressed)
    return header + b"".join(compressed)


def parse_header(data: bytes | bytearray) -> dict:
    if data[:4] != RSRC:
        raise ValueError("header parsing requires RSRC")
    offset = 24
    offset, resource_type = read_pascal(data, offset)
    import_offset_pos = offset
    import_offset = u64(data, offset)
    offset += 8
    offset += 4  # flags
    offset += 8  # UID
    offset, _ = read_pascal(data, offset)  # script class
    offset += 40  # reserved words
    string_count = u32(data, offset)
    offset += 4
    strings: list[str] = []
    for _ in range(string_count):
        offset, value = read_pascal(data, offset)
        strings.append(value)

    external: list[dict] = []
    external_count = u32(data, offset)
    offset += 4
    for _ in range(external_count):
        offset, external_type = read_pascal(data, offset)
        path_start = offset
        offset, path = read_pascal(data, offset)
        uid_pos = offset
        uid = u64(data, offset)
        offset += 8
        external.append({"type": external_type, "path": path, "path_start": path_start, "path_end": offset - 8, "uid_pos": uid_pos, "uid": uid})

    internal_count = u32(data, offset)
    offset += 4
    internal: list[dict] = []
    for _ in range(internal_count):
        offset, path = read_pascal(data, offset)
        offset_pos = offset
        value = u64(data, offset)
        offset += 8
        internal.append({"path": path, "offset_pos": offset_pos, "offset": value})
    return {
        "resource_type": resource_type,
        "import_offset_pos": import_offset_pos,
        "import_offset": import_offset,
        "strings": strings,
        "external": external,
        "internal": internal,
        "table_end": offset,
    }


def apply_spans(data: bytes, spans: list[tuple[int, int, bytes]]) -> tuple[bytes, int]:
    result = bytearray()
    cursor = 0
    for start, end, replacement in sorted(spans):
        result.extend(data[cursor:start])
        result.extend(replacement)
        cursor = end
    result.extend(data[cursor:])
    return bytes(result), sum(len(replacement) - (end - start) for start, end, replacement in spans)


def adjust_offsets(data: bytes, old_internal: list[dict], changes: list[tuple[int, int]]) -> bytes:
    """Adjust absolute internal offsets after insertions/deletions."""
    out = bytearray(data)
    for entry in old_internal:
        delta = sum(amount for start, amount in changes if start < entry["offset"])
        new_pos = entry["offset_pos"] + sum(amount for start, amount in changes if start < entry["offset_pos"])
        struct.pack_into("<Q", out, new_pos, entry["offset"] + delta)
    return bytes(out)


def patch_external_fonts(data: bytes) -> bytes:
    header = parse_header(data)
    spans: list[tuple[int, int, bytes]] = []
    for entry in header["external"]:
        if entry["type"] == "FontFile" and entry["path"] != FONT_PATH:
            spans.append((entry["path_start"], entry["path_end"], pascal(FONT_PATH)))
    if not spans:
        return data
    changed, total_delta = apply_spans(data, spans)
    changes = [(start, len(replacement) - (end - start)) for start, end, replacement in spans]
    old_internal = header["internal"]
    changed = adjust_offsets(changed, old_internal, changes)
    out = bytearray(changed)
    for entry in header["external"]:
        if entry["type"] == "FontFile":
            shifted_uid = entry["uid_pos"] + sum(amount for start, amount in changes if start < entry["uid_pos"])
            struct.pack_into("<Q", out, shifted_uid, FONT_UID)
    return bytes(out)


def patch_variant_strings(data: bytes, mapping: dict[str, str]) -> bytes:
    header = parse_header(data)
    start = max((entry["offset"] for entry in header["internal"]), default=header["table_end"])
    spans: list[tuple[int, int, bytes]] = []
    for source, target in mapping.items():
        needle = struct.pack("<I", VARIANT_STRING) + pascal(source)
        cursor = start
        found = 0
        while True:
            position = data.find(needle, cursor)
            if position < 0:
                break
            replacement = struct.pack("<I", VARIANT_STRING) + pascal(target)
            spans.append((position, position + len(needle), replacement))
            found += 1
            cursor = position + len(needle)
        if found == 0:
            raise ValueError(f"UI string not found in {header['resource_type']}: {source!r}")
    if len({(start, end) for start, end, _ in spans}) != len(spans):
        raise ValueError("overlapping UI string replacements")
    changed, _ = apply_spans(data, spans)
    changes = [(start, len(replacement) - (end - start)) for start, end, replacement in spans]
    return adjust_offsets(changed, header["internal"], changes)


def patch_font(template: bytes, font_bytes: bytes) -> bytes:
    compressed, payload = unwrap(template)
    # Compressed resources omit the leading RSRC magic from the decompressed payload.
    offset = 20
    offset, _ = read_pascal(payload, offset)
    offset += 8 + 4 + 8
    offset, _ = read_pascal(payload, offset)
    offset += 40
    string_count = u32(payload, offset)
    offset += 4
    strings: list[str] = []
    for _ in range(string_count):
        offset, value = read_pascal(payload, offset)
        strings.append(value)
    external_count = u32(payload, offset)
    offset += 4
    for _ in range(external_count):
        offset, _ = read_pascal(payload, offset)
        offset, _ = read_pascal(payload, offset)
        offset += 8
    internal_count = u32(payload, offset)
    offset += 4
    if internal_count != 1:
        raise ValueError("unexpected FontFile internal resource count")
    offset, _ = read_pascal(payload, offset)
    object_offset = u64(payload, offset)
    object_offset += 0  # offsets are relative to the decompressed payload
    object_pos, _ = read_pascal(payload, object_offset)
    property_count_pos = object_pos
    property_count = u32(payload, property_count_pos)
    if property_count < 1:
        raise ValueError("FontFile has no properties")
    first_name = u32(payload, property_count_pos + 4)
    variant_type = u32(payload, property_count_pos + 8)
    if strings[first_name] != "data" or variant_type != VARIANT_PACKED_BYTE_ARRAY:
        raise ValueError("FontFile data is not the first PackedByteArray property")
    old_length_pos = property_count_pos + 12
    old_length = u32(payload, old_length_pos)
    old_data_pos = old_length_pos + 4
    if old_data_pos + old_length > len(payload):
        raise ValueError("FontFile data extends past resource")
    rebuilt = bytearray()
    rebuilt.extend(payload[:property_count_pos])
    rebuilt.extend(struct.pack("<I", 1))
    rebuilt.extend(payload[property_count_pos + 4 : old_length_pos])
    rebuilt.extend(struct.pack("<I", len(font_bytes)))
    rebuilt.extend(font_bytes)
    rebuilt.extend(RSRC)
    return wrap(bytes(rebuilt))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--extracted-root", type=Path, required=True)
    ap.add_argument("--output-root", type=Path, required=True)
    ap.add_argument("--font-source", type=Path, required=True)
    args = ap.parse_args()

    exported = args.extracted_root / ".godot" / "exported" / "133200997"
    output = args.output_root
    output.mkdir(parents=True, exist_ok=True)

    # Use the existing imported FontFile as a template, but replace its data
    # with the repository's CJK font and remove stale glyph-cache properties.
    template_path = next((args.extracted_root / ".godot" / "imported").glob("Foxlite Script.otf-*.fontdata"), None)
    if template_path is None:
        raise SystemExit("Foxlite Script imported FontFile not found")
    font_output = output / ".godot" / "imported" / template_path.name
    font_output.parent.mkdir(parents=True, exist_ok=True)
    font_output.write_bytes(patch_font(template_path.read_bytes(), args.font_source.read_bytes()))

    changed_resources: list[str] = [font_output.relative_to(output).as_posix()]
    remaining_ui = set(SCENE_TRANSLATIONS)
    for source_path in sorted(exported.iterdir()):
        if not source_path.is_file() or source_path.suffix not in {".res", ".scn"}:
            continue
        source = source_path.read_bytes()
        if not source.startswith(RSRC):
            continue
        patched = patch_external_fonts(source)
        mapping = SCENE_TRANSLATIONS.get(source_path.name)
        if mapping is not None:
            patched = patch_variant_strings(patched, mapping)
            remaining_ui.remove(source_path.name)
        if patched == source:
            continue
        destination = output / ".godot" / "exported" / "133200997" / source_path.name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(patched)
        changed_resources.append(destination.relative_to(output).as_posix())
    if remaining_ui:
        raise SystemExit(f"exported UI resources not found: {', '.join(sorted(remaining_ui))}")

    report_path = output / "_ui_overlay_report.json"
    report_path.write_text(json.dumps({"changed_resources": changed_resources, "changed_count": len(changed_resources)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"changed_resources": changed_resources, "changed_count": len(changed_resources)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
