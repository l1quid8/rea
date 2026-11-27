#!/usr/bin/env python3
"""Walk an MP4/MOV box tree and dump metadata-bearing boxes (udta/meta/keys/ilst/uuid).
Read-only. Usage: python3 mp4meta.py FILE [FILE...]
"""
import struct, sys, json

CONTAINERS = {b'moov', b'trak', b'mdia', b'minf', b'stbl', b'udta', b'edts', b'dinf',
              b'meta', b'ilst', b'mvex', b'moof', b'traf', b'stsd_v', b'iprp'}

def walk(buf, start, end, depth=0, out=None, limit=8):
    pos = start
    while pos + 8 <= end:
        size = struct.unpack('>I', buf[pos:pos+4])[0]
        typ = buf[pos+4:pos+8]
        hdr = 8
        if size == 1:
            if pos + 16 > end: return
            size = struct.unpack('>Q', buf[pos+8:pos+16])[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        if size < hdr or pos + size > end:
            return
        body = buf[pos+hdr:pos+size]
        label = typ.decode('latin-1')
        if typ in CONTAINERS:
            off = 4 if typ == b'meta' else 0  # meta is a FullBox
            out.append(('  '*depth) + label + f'  size={size}')
            walk(buf, pos+hdr+off, pos+size, depth+1, out)
        elif typ == b'uuid':
            out.append(('  '*depth) + f'uuid  size={size}  id={body[:16].hex()}')
            head = body[16:200]
            txt = ''.join(c if 32 <= ord(c) < 127 else '.' for c in head.decode('latin-1'))
            out.append(('  '*depth) + '      ' + txt)
        elif typ in (b'keys', b'ilst'):
            out.append(('  '*depth) + label + f'  size={size}')
            raw = body
            printable = ''.join(c if 32 <= ord(c) < 127 else '.' for c in raw.decode('latin-1'))
            out.append(('  '*depth) + '      ' + printable[:3000])
        elif typ in (b'data', b'free', b'mdat', b'stbl'):
            out.append(('  '*depth) + label + f'  size={size}')
        elif depth < limit:
            out.append(('  '*depth) + label + f'  size={size}')
            # try to read as text if short
            if 0 < len(body) <= 2048:
                p = ''.join(c if 32 <= ord(c) < 127 else '.' for c in body.decode('latin-1'))
                if sum(ch.isprintable() and ch != '.' for ch in p) > len(p) * 0.6:
                    out.append(('  '*depth) + '      ' + p)
        else:
            out.append(('  '*depth) + label + f'  size={size}')
        pos += size

def main(paths):
    for path in paths:
        with open(path, 'rb') as f:
            buf = f.read()
        out = []
        print('=' * 20, path, f'({len(buf)} bytes)')
        walk(buf, 0, len(buf), 0, out)
        # only show structurally interesting lines: boxes that are not mdat
        txt = '\n'.join(out)
        print(txt[:6000])
        print()

if __name__ == '__main__':
    main(sys.argv[1:])
