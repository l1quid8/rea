#!/usr/bin/env python3
"""Find direct branch callers of given addresses in a Mach-O arm64 binary.

Scans __TEXT,__text for BL / B (and BL/B immediate forms) whose computed target is
one of the requested addresses, then names each caller from the symbol table.

Limits, stated up front:
  * only direct immediate branches (BL, B). Calls through a register (blr, blraa,
    or a vtable slot) are invisible to this scan.
  * the caller's name is the nearest preceding symbol, because ld64 emitted
    n_size = 0 for every symbol in these binaries. Confirm with DWARF
    (dwarfdump --lookup <addr>) before trusting a name.

Usage: xref-branch.py <macho> 0xTARGET[,0xTARGET...]
"""
import bisect
import struct
import subprocess
import sys

LC_SEGMENT_64 = 0x19
S_ZEROFILL = 0x1


def load_segments(path):
    data = open(path, "rb").read()
    magic, _, _, _, ncmds, _, _, _ = struct.unpack_from("<IiiIIIII", data, 0)
    if magic != 0xFEEDFACF:
        sys.exit("not a 64-bit little-endian Mach-O")
    off = 32
    segs = []
    for _ in range(ncmds):
        cmd, cmdsize = struct.unpack_from("<II", data, off)
        if cmd == LC_SEGMENT_64:
            segname = data[off + 8:off + 24].rstrip(b"\0").decode()
            vmaddr, vmsize, fileoff, filesize = struct.unpack_from("<QQQQ", data, off + 24)
            nsects = struct.unpack_from("<I", data, off + 64)[0]
            so = off + 72
            sects = []
            for _ in range(nsects):
                sectname = data[so:so + 16].rstrip(b"\0").decode()
                seg = data[so + 16:so + 32].rstrip(b"\0").decode()
                addr, size, offset = struct.unpack_from("<QQI", data, so + 32)
                flags = struct.unpack_from("<I", data, so + 64)[0]
                sects.append((sectname, seg, addr, size, offset, flags))
                so += 80
            segs.append((segname, vmaddr, vmsize, fileoff, filesize, sects))
        off += cmdsize
    return data, segs


def symbols(path):
    out = subprocess.run(["nm", "-a", path], capture_output=True, text=True).stdout
    syms = []
    for line in out.splitlines():
        p = line.split()
        if len(p) == 3:
            try:
                syms.append((int(p[0], 16), p[2]))
            except ValueError:
                pass
    syms.sort()
    return [s[0] for s in syms], [s[1] for s in syms]


def name_for(addrs, names, a):
    i = bisect.bisect_right(addrs, a) - 1
    if i < 0:
        return "?"
    return "%s+0x%x" % (names[i], a - addrs[i])


def main():
    path = sys.argv[1]
    targets = [int(t, 16) for t in sys.argv[2].split(",")]
    tset = set(targets)
    data, segs = load_segments(path)

    text = None
    for segname, vmaddr, vmsize, fileoff, filesize, sects in segs:
        for sectname, sseg, addr, size, offset, flags in sects:
            if sectname == "__text":
                text = (addr, size, offset)
    if text is None:
        sys.exit("no __text section")
    taddr, tsize, toff = text
    print("__text vmaddr=0x%x size=0x%x fileoff=0x%x" % (taddr, tsize, toff), file=sys.stderr)

    addrs, names = symbols(path)
    blobs = data[toff:toff + tsize]
    words = memoryview(blobs).cast("I")

    hits = []
    total = len(words)
    for i in range(total):
        w = words[i]
        top = w & 0xFC000000
        if top != 0x94000000 and top != 0x14000000:   # BL / B
            continue
        imm = w & 0x03FFFFFF
        if imm & 0x02000000:
            imm -= 0x04000000
        pc = taddr + i * 4
        tgt = pc + imm * 4
        if tgt in tset:
            hits.append((pc, tgt, "BL" if top == 0x94000000 else "B"))
        if i % 20000000 == 0:
            print("  scanned %d/%d" % (i, total), file=sys.stderr)
    print("scanned %d instructions, %d hits" % (total, len(hits)), file=sys.stderr)
    for pc, tgt, kind in hits:
        print("%s  0x%x -> 0x%x   %s" % (kind, pc, tgt, name_for(addrs, names, pc)))


if __name__ == "__main__":
    main()
