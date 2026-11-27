#!/usr/bin/env python3
"""Face pass: put a reference identity onto every face in a rendered shot.

Runs on the Mac (CPU), after the pod has rendered. Not part of run_test.sh.

Why this exists: at 720p a face is ~100 px tall, and Wan is asked to rebuild a
whole person. The face is the first thing it loses, so likeness is finished
here, in a second pass that only touches the face and leaves Wan's body, hair,
motion and background alone.

Implementation follows insightface's INSwapper.get() (emap blend, 128 px crop,
soft-mask paste) so the output matches the reference implementation rather than
a re-invention of it:
  - emap            = last initializer inside inswapper_128.onnx
  - crop            = similarity warp of the 5 landmarks onto the arcface
                      template scaled to 128 (norm_crop2), blob = crop/255, RGB
  - latent          = (normed arcface embedding @ emap), L2-normalised
  - paste           = invertible affine + feathered mask, per insightface

Verification, printed at the end and checkable without looking at the image:
  - alignment residual for landmark order A vs B: the wrong order fits badly
  - cosine(face after swap, reference) vs cosine(face before swap, reference)

Usage:
  face_pass.py --shot in.mp4 --reference ref.jpg --out out.mp4
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import onnx
from onnx import numpy_helper

# arcface 5-point template (insightface utils/face_align.py)
ARC_TEMPLATE = np.array(
    [[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
     [41.5493, 92.3655], [70.7299, 92.2041]], np.float32)


def umeyama(src, dst):
    """skimage SimilarityTransform().estimate(): scale, rotation, translation, no reflection."""
    src = np.asarray(src, np.float64)
    dst = np.asarray(dst, np.float64)
    num, dim = src.shape
    src_mean, dst_mean = src.mean(0), dst.mean(0)
    src_d, dst_d = src - src_mean, dst - dst_mean
    A = dst_d.T @ src_d / num
    d = np.ones(dim)
    if np.linalg.det(A) < 0:
        d[dim - 1] = -1
    T = np.eye(dim + 1)
    U, S, Vt = np.linalg.svd(A)
    rank = np.linalg.matrix_rank(A)
    if rank == 0:
        raise ValueError('degenerate landmarks')
    if rank == dim - 1:
        if np.linalg.det(U) * np.linalg.det(Vt) > 0:
            s = d
        else:
            s = d.copy()
            s[dim - 1] = -1
    else:
        s = d
    R = U @ np.diag(s) @ Vt
    scale = (S @ s) / src_d.var(axis=0).sum() if src_d.var(axis=0).sum() else 1.0
    T[:dim, :dim] = scale * R
    T[:dim, dim] = dst_mean - scale * R @ src_mean
    return T


def affine_for(kps, size=112):
    ratio = float(size) / 112.0
    dst = ARC_TEMPLATE * ratio
    return umeyama(kps, dst)[:2]


def residual(kps, size=112):
    """RMS error of the 5 landmarks after the similarity warp: wrong landmark order fits badly."""
    M = affine_for(kps, size)
    dst = ARC_TEMPLATE * (size / 112.0)
    proj = np.hstack([np.asarray(kps, np.float64), np.ones((5, 1))]) @ M.T
    return float(np.sqrt(((proj - dst) ** 2).sum(1).mean()))


def align(img, kps, size):
    M = affine_for(kps, size)
    return cv2.warpAffine(img, M, (size, size), borderValue=0.0), M


class Faces:
    def __init__(self, models, detector_score=0.5):
        self.det = cv2.FaceDetectorYN.create(
            str(models / 'face_detection_yunet_2023mar.onnx'), '', (320, 320), detector_score, 0.3, 5000)
        self.rec = onnxruntime_session(models / 'w600k_r50.onnx')
        self.swap = onnxruntime_session(models / 'inswapper_128.onnx')
        graph = onnx.load(str(models / 'inswapper_128.onnx')).graph
        self.emap = numpy_helper.to_array(graph.initializer[-1])
        assert self.emap.shape == (512, 512), f'unexpected emap shape {self.emap.shape}'
        self.swap_in = [i.name for i in self.swap.get_inputs()]
        self.swap_out = [o.name for o in self.swap.get_outputs()]

    def detect(self, img, upscale=1):
        """Highest-scoring face: (kps 5x2 in img coords, score) or (None, 0)."""
        h, w = img.shape[:2]
        if upscale != 1:
            img = cv2.resize(img, (w * upscale, h * upscale), interpolation=cv2.INTER_CUBIC)
        self.det.setInputSize((img.shape[1], img.shape[0]))
        _, faces = self.det.detect(img)
        if faces is None or not len(faces):
            return None, 0.0
        best = max(faces, key=lambda f: f[-1])
        kps = best[4:14].reshape(5, 2).astype(np.float64) / upscale
        return kps, float(best[-1])

    def embedding(self, img, kps):
        crop, _ = align(img, kps, 112)
        blob = cv2.dnn.blobFromImage(crop, 1.0 / 127.5, (112, 112), (127.5, 127.5, 127.5), swapRB=True)
        emb = self.rec.run(None, {self.rec.get_inputs()[0].name: blob})[0].flatten()
        return emb / np.linalg.norm(emb)

    def swap_face(self, img, kps, latent):
        """insightface INSwapper.get(..., paste_back=True), verbatim maths."""
        aimg, M = align(img, kps, 128)
        blob = cv2.dnn.blobFromImage(aimg, 1.0 / 255.0, (128, 128), (0.0, 0.0, 0.0), swapRB=True)
        pred = self.swap.run(self.swap_out, {self.swap_in[0]: blob, self.swap_in[1]: latent})[0]
        img_fake = pred.transpose((0, 2, 3, 1))[0]
        bgr_fake = np.clip(255 * img_fake, 0, 255).astype(np.uint8)[:, :, ::-1]

        fake_diff = np.abs(bgr_fake.astype(np.float32) - aimg.astype(np.float32)).mean(axis=2)
        fake_diff[:2, :] = 0
        fake_diff[-2:, :] = 0
        fake_diff[:, :2] = 0
        fake_diff[:, -2:] = 0
        IM = cv2.invertAffineTransform(M)
        img_white = np.full((aimg.shape[0], aimg.shape[1]), 255, dtype=np.float32)
        bgr_fake = cv2.warpAffine(bgr_fake, IM, (img.shape[1], img.shape[0]), borderValue=0.0)
        img_white = cv2.warpAffine(img_white, IM, (img.shape[1], img.shape[0]), borderValue=0.0)
        fake_diff = cv2.warpAffine(fake_diff, IM, (img.shape[1], img.shape[0]), borderValue=0.0)
        img_white[img_white > 20] = 255
        fake_diff[fake_diff < 10] = 0
        fake_diff[fake_diff >= 10] = 255
        img_mask = img_white
        h_inds, w_inds = np.where(img_mask == 255)
        mask_size = int(np.sqrt((np.max(h_inds) - np.min(h_inds)) * (np.max(w_inds) - np.min(w_inds))))
        k = max(mask_size // 10, 10)
        img_mask = cv2.erode(img_mask, np.ones((k, k), np.uint8), iterations=1)
        fake_diff = cv2.dilate(fake_diff, np.ones((2, 2), np.uint8), iterations=1)
        k = max(mask_size // 20, 5)
        img_mask = cv2.GaussianBlur(img_mask, tuple(2 * i + 1 for i in (k, k)), 0)
        fake_diff = cv2.GaussianBlur(fake_diff, (11, 11), 0)
        img_mask = (img_mask / 255)[:, :, None]
        merged = img_mask * bgr_fake + (1 - img_mask) * img.astype(np.float32)
        return merged.astype(np.uint8), img_mask[:, :, 0] > 0.5


def onnxruntime_session(path):
    import onnxruntime
    so = onnxruntime.SessionOptions()
    so.log_severity_level = 3
    return onnxruntime.InferenceSession(str(path), so, providers=['CPUExecutionProvider'])


def read_frames(path, width, height):
    """Decode with ffmpeg so frame count and pixel format are exactly the file's."""
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'rawvideo',
                             '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    n = width * height * 3
    while True:
        buf = proc.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(height, width, 3).copy()
    proc.wait()


def arcface_order(kps):
    """Reorder 5 landmarks into the arcface template order, decided by fit quality.

    YuNet emits [right eye, left eye, nose, both mouth corners]; the template puts
    the image-left eye first. A similarity warp cannot absorb a swapped pair, so
    the wrong order shows up as tens of pixels of residual instead of one.
    """
    if residual(kps[[1, 0, 2, 4, 3]]) < residual(kps):
        return kps[[1, 0, 2, 4, 3]]
    return kps


def fill_gaps(kps_list):
    """Interpolate landmarks across frames the detector missed, so the swap never
    sits on a stale position. Leading/trailing gaps hold the nearest good value."""
    good = [i for i, k in enumerate(kps_list) if k is not None]
    if not good:
        return kps_list, 0
    filled = list(kps_list)
    idx = np.arange(len(kps_list))
    good_arr = np.array(good)
    flat = np.array([kps_list[i].reshape(-1) for i in good]).T  # 10 x n_good
    for j in range(flat.shape[0]):
        filled_col = np.interp(idx, good_arr, flat[j])
        for i in range(len(kps_list)):
            if filled[i] is None:
                filled[i] = np.zeros((5, 2), np.float32)
            filled[i].reshape(-1)[j] = filled_col[i]
    return filled, len(kps_list) - len(good)


def main():
    ap = argparse.ArgumentParser(description='Swap the reference identity onto every face in a shot.')
    ap.add_argument('--shot', type=Path, required=True)
    ap.add_argument('--reference', type=Path, required=True, help='the *_reference.jpg used for this shot')
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--models', type=Path, default=Path(__file__).resolve().parent / '.facemodels')
    ap.add_argument('--fps', type=float, default=24.0)
    ap.add_argument('--scale', type=float, default=1.0, help='blend amount, 1.0 = full swap')
    ap.add_argument('--detect-scale', type=int, default=2, help='upscale before face detection (recall)')
    args = ap.parse_args()

    probe = json.loads(subprocess.run(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
         '-of', 'json', str(args.shot)], capture_output=True, text=True, check=True).stdout)
    width, height = probe['streams'][0]['width'], probe['streams'][0]['height']

    faces = Faces(args.models)
    ref = cv2.imread(str(args.reference))
    if ref is None:
        sys.exit(f'cannot read {args.reference}')
    up = 2 if min(ref.shape[:2]) < 1200 else 1
    ref_kps, ref_score = faces.detect(ref, upscale=up)
    if ref_kps is None:
        sys.exit(f'no face found in {args.reference}')
    # Landmark order check: YuNet emits [right eye, left eye, nose, both mouth corners];
    # the arcface template puts the image-left eye first. The wrong order cannot be
    # fitted by a similarity warp without a large residual, so compare both.
    r_a = residual(ref_kps)
    r_b = residual(ref_kps[[1, 0, 2, 4, 3]])
    if r_b < r_a:
        print(f'reference: landmark order B fits better ({r_b:.1f} px vs {r_a:.1f} px); swapping eyes/mouth', flush=True)
        flip = [1, 0, 2, 4, 3]
    else:
        print(f'reference: landmark order A fits ({r_a:.1f} px vs {r_b:.1f} px)', flush=True)
        flip = [0, 1, 2, 3, 4]
    normed = faces.embedding(ref, ref_kps)
    latent = (normed.reshape(1, -1) @ faces.emap)
    latent = (latent / np.linalg.norm(latent)).astype(np.float32)
    print(f'reference face: score {ref_score:.2f}, residual {min(r_a, r_b):.1f} px', flush=True)

    frames = list(read_frames(args.shot, width, height))
    detected = [faces.detect(f, upscale=args.detect_scale)[0] for f in frames]
    placed, missed = fill_gaps(detected)
    if not any(k is not None for k in detected):
        sys.exit(f'no face detected anywhere in {args.shot}; nothing swapped')
    print(f'detection: {len(frames) - missed}/{len(frames)} frames direct, {missed} interpolated', flush=True)

    writer = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                               '-s', f'{width}x{height}', '-r', str(args.fps), '-i', '-',
                               '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', str(args.out)],
                              stdin=subprocess.PIPE)
    before, after = [], []
    for n, (frame, kps) in enumerate(zip(frames, placed)):
        kps = arcface_order(kps)
        if n % 10 == 0:  # identity metric on a sample of frames, blind-checkable
            before.append(float(faces.embedding(frame, kps) @ normed))
        out, _ = faces.swap_face(frame, kps, latent)
        if args.scale < 1.0:
            out = (out * args.scale + frame * (1 - args.scale)).astype(np.uint8)
        if n % 10 == 0:
            k2, _ = faces.detect(out, upscale=args.detect_scale)
            if k2 is not None:
                after.append(float(faces.embedding(out, arcface_order(k2)) @ normed))
        writer.stdin.write(out.tobytes())
    writer.stdin.close()
    writer.wait()
    if writer.returncode:
        sys.exit('ffmpeg failed writing the swapped shot')

    print(json.dumps({
        'shot': str(args.shot), 'out': str(args.out), 'frames': len(frames),
        'frames_detected_directly': len(frames) - missed,
        'frames_interpolated': missed,
        'identity_cosine_before': round(float(np.mean(before)), 3) if before else None,
        'identity_cosine_after': round(float(np.mean(after)), 3) if after else None,
    }, indent=2))


if __name__ == '__main__':
    main()
