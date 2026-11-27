#!/usr/bin/env python3
"""Decode the standalone module graph of a Bun executable and name its modules.

Usage:
    python3 tools/decode-bun-graph.py <bun-binary> [-o OUTDIR] [--json JSON]
                                      [--no-full] [--no-map]

Every `bun build --compile` CLI (Claude Code included) appends a serialized
module graph to the image:

    __BUN,__bun section:
        [u64 payload_len][payload: payload_len bytes]

    payload:
        [0 .. byte_count)                      file contents, names, bytecode,
                                               module_info, string tables, ...
        [byte_count .. end-48)                 optional chained records
                                               (source hashes, builtin bytecode,
                                               prelinked graph, runtime options,
                                               compiled program, ...)
        [end-48 .. end-16)                     Offsets (32 bytes, see below)
        [end-16 .. end)                        trailer "\\n---- Bun! ----\\n"

    Offsets (little endian, bun >= 1.3 / post-Rust-rewrite):
        u64 byte_count
        u32 modules_ptr.offset, u32 modules_ptr.length
        u32 entry_point_id
        u32 compile_exec_argv.offset, u32 compile_exec_argv.length
        u32 flags                                  (see FLAG_NAMES)

    modules_ptr points at a table of 52-byte records, one per embedded file:
        StringPointer name    (u32 offset, u32 length, relative to payload)
        StringPointer contents
        StringPointer sourcemap
        StringPointer bytecode
        StringPointer module_info
        StringPointer bytecode_origin_path
        u8 encoding, u8 loader, u8 module_format, u8 side

Outputs (in OUTDIR):
    module-names.txt      one row per carved text module: mod-NNNN.js -> name,
                          plus a footer of carved runs that are not graph files
    module-names-all.txt  one row per graph record (assets, fonts, .node too)
    module-index.json     (with --json) every decoded field per record

What the names are: the bundler's output paths, i.e. /$bunfs/root/chunk-<hash>.js
plus the entry point /$bunfs/root/cli and verbatim embedded assets. Claude Code
2.1.318 ships no source maps (sourcemap_len == 0 for all 3,116 records), so the
original .ts paths are not in the graph; the chunk hash is the identity you get.
"""
import argparse
import importlib.util
import json
import os
import pathlib
import re
import struct
import sys

TRAILER = b"\n---- Bun! ----\n"
RECORD_FMT = "<IIIIIIIIIIIIBBBB"  # 6 x StringPointer + 4 x u8
RECORD_SIZE = struct.calcsize(RECORD_FMT)  # 52

FLAG_NAMES = {
    0: "DISABLE_DEFAULT_ENV_FILES",
    1: "DISABLE_AUTOLOAD_BUNFIG",
    2: "DISABLE_AUTOLOAD_TSCONFIG",
    3: "DISABLE_AUTOLOAD_PACKAGE_JSON",
    4: "SOURCE_TEXT_CONTIGUOUS",
    5: "HAS_SOURCE_HASHES",
    6: "HAS_BUILTIN_BYTECODE",
    7: "HAS_BYTECODE_STRING_TABLE",
    8: "HAS_STARTUP_MODULE_COUNT",
    9: "HAS_MODULE_INFO_STRING_TABLE",
    10: "CROSS_COMPILED_BYTECODE",
    11: "HAS_PRELINKED_MODULE_GRAPH",
    12: "HAS_RUNTIME_OPTIONS",
    13: "HAS_LINKED_BYTECODE_PAYLOAD",
    14: "HAS_COMPILED_PROGRAM",
}

# Candidate Offsets layouts, probed rather than assumed.
LAYOUTS = [
    ("bun>=1.3 (32-byte Offsets)", "<QIIIIII", 32),
    ("zig-era (40-byte Offsets)", "<QQQIIQQI", 40),
]


def load_sections():
    """Reuse the Mach-O section walker from the carving tool next door."""
    path = pathlib.Path(__file__).with_name("extract-bun-bundle.py")
    if not path.exists():
        raise SystemExit("tools/extract-bun-bundle.py is missing; it holds the Mach-O walker")
    spec = importlib.util.spec_from_file_location("extract_bun_bundle", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.sections


def find_bun_segment(binary, sections):
    hit = None
    for segname, sectname, fileoff, size in sections(binary):
        if segname == "__BUN":
            hit = (sectname, fileoff, size)
    return hit


def parse_offsets(payload):
    """Return (offsets dict, layout name), probing the two known layouts."""
    if not payload.endswith(TRAILER):
        raise SystemExit(f"no Bun trailer at end of payload; tail={payload[-32:]!r}")
    for name, fmt, size in LAYOUTS:
        at = len(payload) - len(TRAILER) - size
        if at < 0:
            continue
        vals = struct.unpack_from(fmt, payload, at)
        byte_count, m_off, m_len, entry_id = vals[0], vals[1], vals[2], vals[3]
        flags = vals[-1]
        if byte_count != len(payload) - len(TRAILER) - size:
            continue
        if not m_len or m_len % RECORD_SIZE or m_off + m_len > byte_count:
            continue
        return (
            {
                "byte_count": byte_count,
                "modules_off": m_off,
                "modules_len": m_len,
                "entry_point_id": entry_id,
                "flags": flags,
                "record_size": size,
            },
            name,
        )
    raise SystemExit("could not validate the Offsets record (layout changed?)")


def decode_ptr(payload, off, length):
    return payload[off:off + length] if length else b""


def module_runs(blob, min_len=4096):
    """Maximal printable runs, largest first (same numbering as the extractor)."""
    runs = [(m.start(), m.end())
            for m in re.finditer(rb"[\x09-\x0d\x20-\x7e]{%d,}" % min_len, blob)]
    runs.sort(key=lambda r: r[1] - r[0], reverse=True)
    return runs


def source_map_sources(payload, off, length, limit=4):
    """Best-effort original source paths from an embedded source map."""
    if not length:
        return [], 0
    raw = payload[off:off + length]
    if raw[:2] == b"\x1f\x8b":
        import gzip
        try:
            raw = gzip.decompress(raw)
        except OSError:
            return [], 0
    elif raw[:4] == b"\x28\xb5\x2f\xfd":
        return [], 0  # zstd: skipped rather than guessed
    try:
        doc = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return [], 0
    if not isinstance(doc, dict) or not isinstance(doc.get("sources"), list):
        return [], 0
    clean = [re.sub(r"^webpack://[^/]*/", "", s.lstrip("/")) or s
             for s in doc["sources"] if isinstance(s, str)]
    return clean[:limit], len(clean)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("binary")
    ap.add_argument("-o", "--outdir", default=None,
                    help="directory for the name tables (default: beside the binary)")
    ap.add_argument("--json", default=None, help="also write the full decoded index here")
    ap.add_argument("--no-full", action="store_true",
                    help="skip module-names-all.txt (the 3k-record table)")
    ap.add_argument("--no-map", action="store_true",
                    help="skip carving mod-NNNN.js runs (faster, no module column)")
    args = ap.parse_args()

    sections = load_sections()
    seg = find_bun_segment(args.binary, sections)
    if seg is None:
        raise SystemExit("no __BUN segment in this Mach-O")
    sectname, seg_off, seg_size = seg

    with open(args.binary, "rb") as f:
        f.seek(seg_off)
        blob = f.read(seg_size)

    payload_len = struct.unpack_from("<Q", blob, 0)[0]
    if payload_len + 8 > len(blob):
        raise SystemExit(f"segment too short: header says {payload_len:,}, have {len(blob) - 8:,}")
    payload = blob[8:8 + payload_len]

    offs, layout = parse_offsets(payload)
    flags = offs["flags"]
    flag_set = [n for bit, n in sorted(FLAG_NAMES.items()) if flags & (1 << bit)]

    table = payload[offs["modules_off"]:offs["modules_off"] + offs["modules_len"]]
    count = len(table) // RECORD_SIZE
    print(f"segment      __BUN,{sectname} fileoff={seg_off:,} size={seg_size:,}")
    print(f"payload      {payload_len:,} bytes, graph {offs['byte_count']:,} bytes")
    print(f"offsets      {layout}, {offs['record_size']}-byte Offsets")
    print(f"flags        {flags:#x} ({', '.join(flag_set) or 'none'})")
    print(f"modules      {count:,} records x {RECORD_SIZE} bytes at +{offs['modules_off']:,}")

    runs = [] if args.no_map else module_runs(blob)
    run_at = {(a - 8): k for k, (a, b) in enumerate(runs)}
    if runs:
        print(f"carved       {len(runs):,} printable runs >= 4 KB (mod-NNNN.js numbering)")

    rows = []
    for i in range(count):
        (n_off, n_len, c_off, c_len, s_off, s_len, b_off, b_len,
         mi_off, mi_len, op_off, op_len, enc, loader, fmt, side) = struct.unpack_from(
            RECORD_FMT, table, i * RECORD_SIZE)
        name = decode_ptr(payload, n_off, n_len).rstrip(b"\0").decode("utf-8", "replace")
        sources, n_sources = source_map_sources(payload, s_off, s_len)
        rows.append({
            "index": i,
            "name": name,
            "contents_offset": c_off,
            "contents_length": c_len,
            "file_offset": seg_off + 8 + c_off,
            "module_index": run_at.get(c_off),
            "sourcemap_length": s_len,
            "bytecode_length": b_len,
            "module_info_length": mi_len,
            "origin_path": decode_ptr(payload, op_off, op_len).rstrip(b"\0").decode("utf-8", "replace"),
            "encoding": enc,
            "loader": loader,
            "module_format": fmt,
            "side": side,
            "sources": sources,
            "source_count": n_sources,
            "entry_point": i == offs["entry_point_id"],
        })

    by_module = {r["module_index"]: r for r in rows if r["module_index"] is not None}
    orphans = [(k, a, b) for k, (a, b) in enumerate(runs) if k not in by_module]

    entry = next((r for r in rows if r["entry_point"]), None)
    with_body = sum(1 for r in rows if r["contents_length"])
    print(f"entry point  [{offs['entry_point_id']}] "
          f"{entry['name'] if entry else '(out of range)'}")
    print(f"mapped       {len(by_module):,}/{len(runs):,} carved runs are graph files; "
          f"{len(orphans):,} are embedded string constants")
    print(f"source maps  {sum(1 for r in rows if r['sources']):,} modules carry one; "
          f"{with_body:,}/{count:,} records have file contents")

    outdir = args.outdir or os.path.dirname(os.path.abspath(args.binary))
    os.makedirs(outdir, exist_ok=True)

    def header(f, title):
        f.write(f"# {title}: {os.path.basename(args.binary)}\n")
        f.write(f"# payload {payload_len} bytes, graph {offs['byte_count']} bytes, "
                f"{offs['record_size']}-byte Offsets ({layout})\n")
        f.write(f"# flags {flags:#x}: {', '.join(flag_set) or 'none'}\n")
        f.write(f"# entry point {offs['entry_point_id']} = "
                f"{entry['name'] if entry else '(out of range)'}\n")

    main_path = os.path.join(outdir, "module-names.txt")
    with open(main_path, "w", encoding="utf-8") as f:
        header(f, "carved module -> bun graph name")
        f.write("# StringPointer offsets are payload-relative; file_offset is absolute in the Mach-O\n")
        f.write("# columns: module_file  name  file_offset  contents_length  "
                "sourcemap_len  bytecode_len  sources\n")
        for k in sorted(by_module):
            a, b = runs[k]
            r = by_module[k]
            src = " ".join(r["sources"]) or "-"
            if r["source_count"] > len(r["sources"]):
                src += f" (+{r['source_count'] - len(r['sources'])} more)"
            f.write("\t".join([
                f"mod-{k:04d}.js", r["name"], str(r["file_offset"]),
                str(r["contents_length"]), str(r["sourcemap_length"]),
                str(r["bytecode_length"]), src,
            ]) + "\n")
        if orphans:
            f.write("\n# --- carved runs that are not graph files "
                    "(string constants stored in the bytecode tables) ---\n")
            f.write("# columns: module_file  file_offset  length  sample\n")
            for k, a, b in orphans:
                sample = blob[a:a + 72].decode("ascii", "replace").replace("\n", "\\n")
                f.write(f"mod-{k:04d}.js\t{seg_off + a}\t{b - a}\t{sample}\n")

    full_path = None
    if not args.no_full:
        full_path = os.path.join(outdir, "module-names-all.txt")
        with open(full_path, "w", encoding="utf-8") as f:
            header(f, "every bun graph record")
            f.write("# columns: index  name  file_offset  contents_length  module_file  "
                    "sourcemap_len  bytecode_len  module_info_len  loader  side  origin_path\n")
            for r in rows:
                f.write("\t".join([
                    str(r["index"]), r["name"], str(r["file_offset"]),
                    str(r["contents_length"]),
                    f"mod-{r['module_index']:04d}.js" if r["module_index"] is not None else "-",
                    str(r["sourcemap_length"]), str(r["bytecode_length"]),
                    str(r["module_info_length"]), str(r["loader"]), str(r["side"]),
                    r["origin_path"] or "-",
                ]) + "\n")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rows, f, indent=1)

    print(f"wrote        {main_path}")
    if full_path:
        print(f"wrote        {full_path}")
    if args.json:
        print(f"wrote        {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
