#!/usr/bin/env python3
"""Check whether TrueType/OpenType fonts contain representative CJK glyphs."""
from __future__ import annotations
import argparse, struct
from pathlib import Path

PROBES = (0x4E00, 0x4E8C, 0x56FD, 0x4F60, 0x597D, 0x3002)

def cmap_codes(data: bytes) -> set[int]:
    """Read cmap from a single SFNT face or the first face in a TTC."""
    if len(data) < 12:
        return set()
    sfnt_offset = 0
    if data[:4] == b"ttcf":
        if len(data) < 16:
            return set()
        sfnt_offset = struct.unpack_from(">I", data, 12)[0]
    if sfnt_offset + 12 > len(data):
        return set()
    sfnt = struct.unpack_from(">I", data, sfnt_offset)[0]
    if sfnt not in (0x00010000, 0x4F54544F):
        return set()
    num = struct.unpack_from(">H", data, sfnt_offset + 4)[0]
    table = None
    for i in range(num):
        off = sfnt_offset + 12 + i * 16
        if off + 16 > len(data):
            return set()
        tag = data[off:off+4]
        if tag == b"cmap":
            table = sfnt_offset + struct.unpack_from(">I", data, off + 8)[0]
            break
    if table is None: return set()
    version, count = struct.unpack_from(">HH", data, table); subtables=[]
    for i in range(count):
        pid, eid, suboff = struct.unpack_from(">HHI", data, table+4+i*8)
        subtables.append(table+suboff)
    codes=set()
    for off in subtables:
        fmt=struct.unpack_from(">H",data,off)[0]
        if fmt==12:
            n=struct.unpack_from(">I",data,off+12)[0]
            for j in range(n):
                start,end,_=struct.unpack_from(">III",data,off+16+j*12); codes.update(range(start,min(end,0x10ffff)+1))
        elif fmt==4:
            seg=struct.unpack_from(">H",data,off+6)[0]//2; endoff=off+14; startoff=endoff+2*seg+2; roff=startoff+2*seg+2; 
            ends=struct.unpack_from(">%dH"%seg,data,endoff); starts=struct.unpack_from(">%dH"%seg,data,startoff)
            for s,e in zip(starts,ends): codes.update(range(s,e+1))
    return codes

def main()->int:
    ap=argparse.ArgumentParser(); ap.add_argument("fonts",nargs="+",type=Path); a=ap.parse_args(); bad=0
    for p in a.fonts:
        try: found=cmap_codes(p.read_bytes()); missing=[f"U+{x:04X}" for x in PROBES if x not in found]; print(f"{p}: {'CJK_OK' if not missing else 'MISSING '+','.join(missing)}")
        except Exception as e: print(f"{p}: ERROR {e}"); bad+=1
    return bad
if __name__ == "__main__": raise SystemExit(main())
