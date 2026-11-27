#!/usr/bin/env python3
"""Carve the JavaScript bundle out of a Bun standalone executable (Mach-O).

Usage:
    python3 tools/extract-bun-bundle.py <bun-binary> [-o outdir]

Writes into outdir:
    <name>.bun-segment.bin   raw contents of the __BUN,__bun segment
    <name>.bundle.js         the printable JS run inside it (minified bundle)
    <name>.bunfs-files.txt   virtual /$bunfs/root/... paths (embedded assets,
                             skills, docs, native addons)

Notes:
    Bun compiles a single-file executable by appending a module graph to the
    Mach-O image. The JS source lives as plain text inside __BUN,__bun, so it
    can be read without disassembly. Individual embedded files are addressed
    by an offset table in the standalone trailer (magic "---- Bun! ----" at the
    end of the segment); this script does not decode that table yet, it only
    carves the concatenated bundle and lists the virtual paths.

    Adapted for Claude Code 2.1.318 (darwin-arm64). Section names differ on
    other platforms/builds; run with --list to inspect first.
"""
import argparse
import os
import re
import struct
import sys

MH_MAGIC_64 = 0xFEEDFACF
LC_SEGMENT_64 = 0x19


def sections(path):
    """Yield (segname, sectname, fileoff, size) for every 64-bit section."""
    with open(path, "rb") as f:
        header = f.read(32)
        if len(header) < 32:
            raise SystemExit("file too short to be a Mach-O")
        magic = struct.unpack("<I", header[:4])[0]
        if magic != MH_MAGIC_64:
            raise SystemExit(f"not a thin little-endian 64-bit Mach-O (magic {magic:#x})")
        ncmds = struct.unpack("<I", header[16:20])[0]
        off = 32
        for _ in range(ncmds):
            f.seek(off)
            cmd, cmdsize = struct.unpack("<II", f.read(8))
            if cmd == LC_SEGMENT_64:
                f.seek(off + 8)
                segname = f.read(16).rstrip(b"\0").decode()
                _vmaddr, _vmsize, _fileoff, _filesize = struct.unpack("<QQQQ", f.read(32))
                _maxprot, _initprot, nsects, _flags = struct.unpack("<iiII", f.read(16))
                for j in range(nsects):
                    f.seek(off + 72 + j * 80)
                    sectname = f.read(16).rstrip(b"\0").decode()
                    _sg = f.read(16)
                    _addr, size = struct.unpack("<QQ", f.read(16))
                    fileoff, _align, _reloff, _nreloc, _f2, _r2, _r3 = struct.unpack(
                        "<IIIIIII", f.read(28)
                    )
                    yield segname, sectname, fileoff, size
            off += cmdsize


def is_printable(b):
    return 9 <= b <= 13 or 32 <= b <= 126


def text_runs(blob, min_len=4096):
    """Every maximal printable run >= min_len, as (start, end), largest first.

    Bun stores each compiled module as a separate printable block separated by
    NULs, so a standalone binary yields one run per module rather than one
    contiguous bundle.
    """
    runs = []
    i = 0
    n = len(blob)
    while i < n:
        if is_printable(blob[i]):
            j = i
            while j < n and is_printable(blob[j]):
                j += 1
            if j - i >= min_len:
                runs.append((i, j))
            i = j
        else:
            i += 1
    runs.sort(key=lambda r: r[1] - r[0], reverse=True)
    return runs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("-o", "--outdir", default=".")
    ap.add_argument("--list", action="store_true", help="list sections over 1 MB and exit")
    args = ap.parse_args()

    target = None
    for segname, sectname, fileoff, size in sections(args.binary):
        if args.list and size > 1_000_000:
            print(f"{segname},{sectname:20} fileoff={fileoff:>12} size={size:>12}")
        if segname == "__BUN":
            target = (sectname, fileoff, size)
    if args.list:
        return
    if target is None:
        raise SystemExit("no __BUN segment found; try --list")

    name = os.path.basename(args.binary)
    os.makedirs(args.outdir, exist_ok=True)
    with open(args.binary, "rb") as f:
        f.seek(target[1])
        blob = f.read(target[2])
    with open(os.path.join(args.outdir, f"{name}.bun-segment.bin"), "wb") as f:
        f.write(blob)

    runs = text_runs(blob)
    mod_dir = os.path.join(args.outdir, f"{name}.modules")
    os.makedirs(mod_dir, exist_ok=True)
    index = []
    for k, (a, b) in enumerate(runs):
        body = blob[a:b]
        with open(os.path.join(mod_dir, f"mod-{k:04d}.js"), "wb") as f:
            f.write(body)
        index.append(f"{k:04d}\t{a}\t{b - a}\t{body[:60].decode('ascii', 'replace')!r}")

    biggest = runs[0]
    js = blob[biggest[0]:biggest[1]]
    js_path = os.path.join(args.outdir, f"{name}.bundle.js")
    with open(js_path, "wb") as f:
        f.write(js)

    with open(os.path.join(args.outdir, f"{name}.modules-index.tsv"), "w") as f:
        f.write("index\toffset\tlength\thead\n")
        f.write("\n".join(index))

    paths = sorted(
        {m.decode() for m in re.findall(rb"/\$bunfs/root/[A-Za-z0-9._/-]+", blob)}
    )
    with open(os.path.join(args.outdir, f"{name}.bunfs-files.txt"), "w") as f:
        f.write("\n".join(paths))

    print(f"segment {target[0]}: {target[2]:,} bytes")
    print(f"modules {len(runs)} text modules, {sum(b - a for a, b in runs):,} bytes -> {mod_dir}")
    print(f"largest {js_path}: {len(js):,} bytes  head={js[:60]!r}")
    print(f"bunfs   {len(paths)} virtual paths (names only; body->name map undecoded)")


if __name__ == "__main__":
    sys.exit(main())
