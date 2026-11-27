#!/usr/bin/env python3
"""Our own clip assembly line: prompt -> render -> labeled mux -> manifest.

The shape is deliberately the same as Kling's pipeline, because that is what
the metadata told us their pipeline does:

  1. a render worker produces raw frames
  2. a mux step writes the container *and* the AIGC label in one pass
  3. the finished file gets hashed, and the hash goes in a sidecar so anyone
     can prove the file is the one we produced

Step 2 is the whole trick. Label after the fact and the first `-c copy` remux
throws it away (verified: see evidence/video-metadata-2026-10-27/).

`--dry-run` renders a synthetic clip with ffmpeg so the labelling and manifest
path runs on a laptop with no GPU and no model weights. The `diffusers` branch
needs an NVIDIA box and is not exercised here.

  python3 pipeline/generate.py --dry-run --prompt "a mango on a beach"
  python3 pipeline/generate.py --prompt "a mango on a beach" --frames 121
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LABELER = os.path.join(HERE, '..', 'tools', 'aigc_label.py')


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f'command failed: {" ".join(cmd)}\n{res.stderr.strip()}')
    return res


def slug(prompt, words=4):
    keep = ''.join(c if c.isalnum() or c == ' ' else '' for c in prompt.lower())
    return '_'.join(keep.split()[:words]) or 'clip'


def render_dry(prompt, out, width, height, fps, frames):
    """Synthetic stand-in so the pipeline is testable without a GPU."""
    dur = frames / fps
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y',
         '-f', 'lavfi', '-i', f'testsrc2=size={width}x{height}:rate={fps}:duration={dur}',
         '-f', 'lavfi', '-i', f'sine=frequency=330:duration={dur}',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest',
         out])


def render_diffusers(prompt, out, width, height, fps, frames, seed, model):
    """Wan2.2 TI2V-5B: 720p/24fps on a single 24GB card per the model card.

    Untested here -- this Mac has no CUDA and no torch. Pin torch>=2.4,
    diffusers from main, and Python 3.11/3.12.
    """
    import numpy as np
    import torch
    from diffusers import WanPipeline
    from diffusers.utils import export_to_video

    pipe = WanPipeline.from_pretrained(model, torch_dtype=torch.bfloat16)
    pipe.to('cuda')
    result = pipe(prompt=prompt, height=height, width=width,
                  num_frames=frames, output_type='np',
                  generator=torch.Generator('cuda').manual_seed(seed))
    frames_arr = (result.frames[0] * 255).clip(0, 255).astype(np.uint8)
    tmp = out + '.silent.mp4'
    export_to_video(frames_arr, tmp, fps=fps)
    run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', tmp,
         '-f', 'lavfi', '-i', f'anullsrc=r=44100:cl=stereo',
         '-shortest', '-c:v', 'copy', '-c:a', 'aac', out])
    os.unlink(tmp)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--prompt', required=True)
    ap.add_argument('--out-dir', default='out')
    # 720p is 1280x720, but the VAE wants both sides divisible by 32, so the
    # real pipeline renders 1280x704 and pads to 720 if you insist on the label.
    ap.add_argument('--width', type=int, default=1280)
    ap.add_argument('--height', type=int, default=704)
    ap.add_argument('--fps', type=int, default=24)
    ap.add_argument('--frames', type=int, default=240, help='240 = 10.000s @ 24fps')
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('--producer', default='local-pipeline')
    ap.add_argument('--model', default='Wan-AI/Wan2.2-TI2V-5B-Diffusers')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args(argv)

    if args.width % 32 or args.height % 32:
        ap.error('width and height must be divisible by 32')
    if args.frames < 2 or args.frames > 2000:
        ap.error('frames out of range (2..2000)')

    os.makedirs(args.out_dir, exist_ok=True)
    job = f'SGP_PROD_local_{int(time.time())}'
    stem = f"local_{time.strftime('%Y%m%d')}_VIDEO_T2V_t_{int(time.time())}_0"
    silent = os.path.join(args.out_dir, stem + '.raw.mp4')
    final = os.path.join(args.out_dir, stem + '.mp4')

    print(f'render  : {"dry-run proxy" if args.dry_run else args.model}')
    print(f'spec     : {args.width}x{args.height}@{args.fps}fps, {args.frames} frames'
          f' = {args.frames / args.fps:.3f}s')
    if args.dry_run:
        render_dry(args.prompt, silent, args.width, args.height, args.fps, args.frames)
    else:
        render_diffusers(args.prompt, silent, args.width, args.height,
                         args.fps, args.frames, args.seed, args.model)

    print(f'mux+label: {job}')
    res = run([sys.executable, LABELER, 'stamp', silent, '-o', final,
               '--producer', args.producer, '--produce-id', job,
               '--propagate-id', args.producer,
               '--note', f"seed={args.seed};model={args.model}"])
    print(res.stdout.rstrip())
    os.unlink(silent)

    # Manifest: prove the file is ours without storing the prompt in the clear.
    # This is what C2PA gave us for free -- we do the honest hand-rolled version.
    manifest = {
        'producer': args.producer,
        'produceId': job,
        'file': os.path.basename(final),
        'sha256': sha256(final),
        'prompt_sha256': hashlib.sha256(args.prompt.encode()).hexdigest(),
        'spec': {'width': args.width, 'height': args.height, 'fps': args.fps,
                 'frames': args.frames, 'seed': args.seed,
                 'model': 'dry-run-proxy' if args.dry_run else args.model},
        'label': '1',
        'created': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'note': 'hash covers the file as muxed; any re-encode or remux breaks it',
    }
    mpath = final + '.provenance.json'
    with open(mpath, 'w') as fh:
        json.dump(manifest, fh, indent=2)
        fh.write('\n')
    print(f'manifest : {mpath}')
    print(f'sha256   : {manifest["sha256"]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
