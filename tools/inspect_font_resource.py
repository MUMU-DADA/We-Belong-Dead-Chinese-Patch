from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "zstd_lib"))
import zstandard

p = Path(sys.argv[1])
d = p.read_bytes()
out = bytearray()
cursor = 0
magic = bytes.fromhex("28b52ffd")
block_size = int.from_bytes(d[8:12], "little") or 4096
while True:
    start = d.find(magic, cursor)
    if start < 0:
        break
    out.extend(zstandard.ZstdDecompressor().decompress(d[start:], max_output_size=block_size))
    cursor = start + 4
print("decompressed", len(out))
print(out[:520].hex(" "))
Path(sys.argv[2]).write_bytes(out)
for key in (b"data\0", b"font_name\0", b"RSRC"):
    print(key, out.find(key))
for item in out.split(b"\0"):
    if len(item) > 2:
        try:
            s = item.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if all(32 <= ord(ch) < 127 for ch in s):
            print(s)
