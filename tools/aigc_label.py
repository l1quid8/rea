#!/usr/bin/env python3
"""AIGC / provenance labeler for MP4/MOV -- our own take on what Kling does.

Reads and writes the `AIGC` mdta key that Kling stamps into its renders
(see evidence/video-metadata-2026-10-27/):

    {"Label":"1","ContentProducer":...,"ProduceID":...,"PropagateID":...,
     "ReservedCode1":...,"ReservedCode2":...}

The whole point: the label has to be written by the mux step, not bolted on
afterwards. A plain `ffmpeg -c copy` remux drops every mdta key, so anything
written post-hoc dies on the first trim.

Usage:
  python3 aigc_label.py read   FILE [FILE...]
  python3 aigc_label.py stamp  IN -o OUT [--producer NAME] [--produce-id ID]
                                 [--propagate-id ID] [--label 1] [--note TEXT]
Exit codes: 0 ok, 1 usage/IO error, 2 verification failed.
"""
import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import time

CONTAINERS = {b'moov', b'trak', b'mdia', b'minf', b'stbl', b'udta', b'edts',
              b'dinf', b'meta', b'ilst', b'mvex', b'moof', b'traf'}
LABEL_KEY = b'AIGC'


def boxes(buf, start, end):
    """Yield (type, body_start, box_end) for each box in [start, end)."""
    pos = start
    while pos + 8 <= end:
        size = struct.unpack('>I', buf[pos:pos + 4])[0]
        typ = buf[pos + 4:pos + 8]
        hdr = 8
        if size == 1:
            if pos + 16 > end:
                return
            size = struct.unpack('>Q', buf[pos + 8:pos + 16])[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        if size < hdr or pos + size > end:
            return
        yield typ, pos + hdr, pos + size
        pos += size


def find_meta_payloads(buf, start=0, end=None):
    """Walk down to every udta/meta and return (keys, ilst_body) pairs."""
    end = len(buf) if end is None else end
    found = []
    keys, ilst = None, None
    for typ, b, e in boxes(buf, start, end):
        if typ in (b'moov', b'trak', b'mdia', b'minf', b'udta', b'edts',
                   b'dinf', b'mvex', b'moof', b'traf'):
            found += find_meta_payloads(buf, b, e)
        elif typ == b'meta':
            sub = list(boxes(buf, b + 4, e))  # meta is a FullBox
            k = next((x for x in sub if x[0] == b'keys'), None)
            i = next((x for x in sub if x[0] == b'ilst'), None)
            if k or i:
                found.append((k, i))
    return found


def parse_keys(buf, span):
    """mdta keys box -> list of key names."""
    _, b, e = span
    pos = b + 4  # version/flags
    count = struct.unpack('>I', buf[pos:pos + 4])[0]
    pos += 4
    names = []
    for _ in range(min(count, 4096)):
        size = struct.unpack('>I', buf[pos:pos + 4])[0]
        names.append(buf[pos + 8:pos + size].decode('utf-8', 'replace'))
        pos += size
        if pos >= e:
            break
    return names


def parse_ilst(buf, span, names):
    """ilst entries are tagged with a 1-based index into the keys box."""
    _, b, e = span
    out = {}
    for typ, ib, ie in boxes(buf, b, e):
        idx = struct.unpack('>I', typ)[0]
        if not 1 <= idx <= len(names):
            continue
        for dtyp, db, de in boxes(buf, ib, ie):
            if dtyp != b'data' or de - db < 8:
                continue
            payload = buf[db + 8:de]
            out[names[idx - 1]] = payload.decode('utf-8', 'replace').rstrip('\x00')
            break
    return out


def read_labels(path):
    with open(path, 'rb') as fh:
        buf = fh.read()
    tags, aigc = {}, None
    for key_span, ilst_span in find_meta_payloads(buf):
        if key_span is None or ilst_span is None:
            continue
        names = parse_keys(buf, key_span)
        tags.update(parse_ilst(buf, ilst_span, names))
    raw = tags.pop('AIGC', None)
    if raw is not None:
        try:
            aigc = json.loads(raw)
        except json.JSONDecodeError:
            aigc = {'_unparsed': raw}
    return tags, aigc


def read_c2pa_uuid(path):
    """Presence-only check: is there a top-level uuid box carrying JUMBF?"""
    with open(path, 'rb') as fh:
        head = fh.read(1 << 16)
    if b'jumb' not in head and b'c2pa' not in head:
        return False
    return any(buf_body.startswith(b'jumb') for buf_body in _uuid_bodies(head))


def _uuid_bodies(buf):
    for typ, b, e in boxes(buf, 0, len(buf)):
        if typ == b'uuid':
            yield buf[b + 16:b + 24]


def ffprobe_tags(path):
    try:
        res = subprocess.run(
            ['ffprobe', '-v', 'quiet', '-print_format', 'json',
             '-show_format', '-show_streams', path],
            capture_output=True, text=True, timeout=120)
        return json.loads(res.stdout or '{}')
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return {}


def cmd_read(args):
    rc = 0
    for path in args.files:
        tags, aigc = read_labels(path)
        streams = ffprobe_tags(path).get('streams', [])
        size = os.path.getsize(path)
        print(f'== {path}  ({size} bytes)')
        if aigc:
            print('   AIGC label:', json.dumps(aigc, ensure_ascii=False))
        else:
            print('   AIGC label: none')
            rc = max(rc, 0)
        if tags:
            print('   other mdta tags:', json.dumps(tags, ensure_ascii=False))
        v = next((s for s in streams if s.get('codec_type') == 'video'), None)
        if v:
            fps = v.get('avg_frame_rate', '?')
            print(f"   video: {v.get('codec_name')} {v.get('width')}x"
                  f"{v.get('height')} {fps} fps")
        print(f"   c2pa manifest present: {read_c2pa_uuid(path)}")
    return rc


def build_label(args):
    # Key order and spelling copied from a real Kling render so a reader built
    # for their format parses ours without special-casing.
    label = {
        'Label': str(args.label),
        'ContentProducer': args.producer,
        'ProduceID': args.produce_id,
        'ReservedCode1': args.note,
        'ContentPropagator': args.propagate_id,
        'PropagateID': args.propagate_id,
        'ReservedCode2': None,
    }
    return label


def cmd_stamp(args):
    if not shutil.which('ffmpeg'):
        print('ffmpeg not on PATH', file=sys.stderr)
        return 1
    if not os.path.isfile(args.input):
        print(f'no such input: {args.input}', file=sys.stderr)
        return 1
    label = build_label(args)
    payload = json.dumps(label, separators=(',', ':'), ensure_ascii=False)
    tmp = args.output + '.tmp.mp4'
    cmd = [
        'ffmpeg', '-nostdin', '-v', 'error', '-y',
        '-i', args.input,
        '-map', '0', '-c', 'copy',
        '-movflags', '+use_metadata_tags+faststart',
        '-metadata', f'AIGC={payload}',
        '-metadata', f'encoder={args.producer} mux',
        tmp,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print('ffmpeg failed:\n' + (res.stderr or '').strip(), file=sys.stderr)
        return 1
    os.replace(tmp, args.output)

    tags, aigc = read_labels(args.output)
    if not aigc:
        print('VERIFY FAILED: output has no AIGC key', file=sys.stderr)
        return 2
    if aigc.get('ProduceID') != label['ProduceID']:
        print(f"VERIFY FAILED: ProduceID round-tripped as {aigc.get('ProduceID')!r}",
              file=sys.stderr)
        return 2
    print(f'stamped {args.output} ({os.path.getsize(args.output)} bytes)')
    print('  AIGC:', json.dumps(aigc, ensure_ascii=False))
    print('  other mdta tags:', json.dumps(tags, ensure_ascii=False))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    r = sub.add_parser('read', help='dump AIGC label + provenance presence')
    r.add_argument('files', nargs='+')
    r.set_defaults(func=cmd_read)

    s = sub.add_parser('stamp', help='remux with an AIGC mdta label')
    s.add_argument('input')
    s.add_argument('-o', '--output', required=True)
    s.add_argument('--producer', default='local-pipeline')
    s.add_argument('--produce-id',
                   default=None,
                   help='job id; defaults to SGP_PROD_local_<epoch>')
    s.add_argument('--propagate-id', default=None)
    s.add_argument('--label', default='1',
                   help='1 = declared AI-generated (TC260 implicit label)')
    s.add_argument('--note', default=None, help='goes into ReservedCode1')
    s.set_defaults(func=cmd_stamp)

    args = ap.parse_args(argv)
    if args.cmd == 'stamp':
        if not args.produce_id:
            args.produce_id = f'SGP_PROD_local_{int(time.time())}'
        if not args.propagate_id:
            args.propagate_id = args.producer
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
