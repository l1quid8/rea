#!/usr/bin/env python3
"""How close is each version of the face to the reference photo?

A blind check for "does it look like her/him": arcface cosine similarity between
the reference photo and the face found in each video, averaged over frames.

Two identities are the same person around 0.4-0.6 in this metric and different
people around 0.0-0.2 (not calibrated, so compare the columns, not the absolute
value). Kling's panel is scored the same way, so it is the yardstick rather
than an opinion.

Usage: identity_score.py <results-dir> [shots.csv]
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from face_pass import Faces, arcface_order, read_frames  # noqa: E402

MEDIA = Path.home() / 'Downloads'
SRC = HERE.parent / 'work/source_720p24.mp4'
KLING = MEDIA / 'kling_20261026_VIDEO_Recreate_t_3250_0.mp4'
KLING_OFFSET = 2


def dims(path):
    out = json.loads(subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
         '-of', 'json', str(path)], capture_output=True, text=True, check=True).stdout)
    return out['streams'][0]['width'], out['streams'][0]['height']


def score(faces, path, first, last, normed, step=3):
    w, h = dims(path)
    seen = []
    for i, frame in enumerate(read_frames(path, w, h)):
        if not (first <= i <= last) or i % step:
            continue
        kps, _ = faces.detect(frame, upscale=2)
        if kps is None:
            continue
        seen.append(float(faces.embedding(frame, arcface_order(kps)) @ normed))
    return (float(np.mean(seen)) if seen else None), len(seen)


def main():
    results = Path(sys.argv[1]).resolve()
    shots_csv = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / 'shots_pair.csv'
    faces = Faces(HERE / '.facemodels')
    rows = []
    for line in shots_csv.read_text().splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        name, first, last, who = line.split(',')
        first, last = int(first), int(last)
        ref = cv2.imread(str(MEDIA / f'{who}_reference.jpg'))
        kps, _ = faces.detect(ref, upscale=2)
        if kps is None:
            sys.exit(f'no face in {who}_reference.jpg')
        normed = faces.embedding(ref, kps)
        row = {'shot': name, 'who': who}
        cands = {
            'source': (SRC, first, last),
            'wan_animate': (results / 'shots' / f'{name}.mp4', 0, last - first),
            'wan_plus_face': (results / 'face' / f'{name}_face.mp4', 0, last - first),
            'kling': (KLING, first + KLING_OFFSET, last + KLING_OFFSET),
        }
        for key, (path, a, b) in cands.items():
            if not Path(path).is_file():
                row[key] = None
                continue
            row[key], n = score(faces, path, a, b, normed)
            row[key] = round(row[key], 3) if row[key] is not None else None
        rows.append(row)
    print(json.dumps(rows, indent=2))
    print('\ncosine to reference photo, higher = more like that person')
    print(f'{"shot":10} {"source":>8} {"wan":>8} {"wan+face":>9} {"kling":>8}')
    for r in rows:
        fmt = lambda v: f'{v:8.3f}' if isinstance(v, float) else '       -'  # noqa: E731
        print(f'{r["shot"]:10} {fmt(r["source"])} {fmt(r["wan_animate"])} {fmt(r["wan_plus_face"])} {fmt(r["kling"])}')


if __name__ == '__main__':
    main()
