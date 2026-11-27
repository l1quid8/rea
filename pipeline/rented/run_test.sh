#!/usr/bin/env bash
# Wan2.2-Animate-14B test, run on a rented A100 80GB (Thunder Compute or another CUDA host).
# MODE=replace (default) inpaints the masked person into the shot's own pixels,
# keeping the original scene, which is what Kling's Recreate does.
# MODE=animate generates the whole frame from the reference image driven by the
# shot's pose/face; opt-in only, and the reference is padded to 16:9 first.
#
# The source clip never shows both people in one frame: it cuts between them.
# So each shot is rendered on its own with the matching reference photo, then
# the shots are joined. No shot is ever rendered on top of another render.
#
# Upload to $HOME/job:
#   run_test.sh  preflight.py  shots_test.csv  source_720p24.mp4  her_reference.jpg  him_reference.jpg
# Then:  bash $HOME/job/run_test.sh
# Result: $HOME/job/out/<shot>/shot.mp4 and out/ours.mp4. The comparison against
# Kling is built on the Mac by compare.sh, from the shots the runner copies back.
set -euo pipefail

ROOT=${ROOT:-$HOME}
JOB=${JOB:-$ROOT/job}
SHOTS=${SHOTS:-$JOB/shots_test.csv}
# replace  = replace_flag on: inpaint the masked person into the original pixels.
# animate  = replace_flag off: the whole frame is *generated* from the reference image,
#            driven by the pose/face extracted from the shot. No mask, no SAM2, no bg.
MODE=${MODE:-replace}
case "$MODE" in animate|replace) ;; *) echo "MODE must be animate or replace, got '$MODE'"; exit 1;; esac
WAN=${WAN:-$ROOT/Wan2.2}
WAN_REV=1ea34ff48f87168174e12956e200b1d908b1c5ff
SAM2_REV=0e78a118995e66bb27d78518c4bd9a3e95b4e266
CKPT=${CKPT:-$ROOT/Wan2.2-Animate-14B}
OUT=$JOB/out
# Every render must come out at the source's size. Nothing is ever rescaled to fit:
# a stretched render is worse than a stopped run.
WANT_SIZE=1280x720
RATE_PER_HR=${RATE_PER_HR:-1.09}        # Estimate: GPU only; excludes storage, provisioning and upload time
T0=$(date +%s)

log() { printf '[%4dm] %s\n' $(( ($(date +%s) - T0) / 60 )) "$*"; }
frames() { ffprobe -v error -count_frames -select_streams v:0 \
             -show_entries stream=nb_read_frames -of csv=p=0 "$1"; }
size() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$1"; }

setup() {
  mkdir -p "$JOB"
  python3 -m venv "$ROOT/venv"
  # All subsequent python3 and pip subprocesses use this isolated environment.
  source "$ROOT/venv/bin/activate"
  python3 - <<'PY_VERSION'
import sys
if sys.version_info >= (3, 14):
    raise SystemExit('Python newer than 3.13 is unsupported by the pinned FlashAttention wheels; use Python 3.9-3.13. Stopping before downloads.')
PY_VERSION
  log "installing pinned PyTorch 2.8 CUDA 12.8 wheels"
  python3 -m pip install --only-binary=:all: \
    torch==2.8.0 torchvision==0.23.0 torchaudio==2.8.0 \
    --index-url https://download.pytorch.org/whl/cu128
  JOB="$JOB" python3 "$JOB/preflight.py"
  [ "${1:-}" = --preflight-only ] && return
  [ -f "$ROOT/.wan_ready-$WAN_REV" ] && return
  log "installing ffmpeg + Wan2.2 @ ${WAN_REV:0:7}"
  local privilege=()
  [ "$(id -u)" -eq 0 ] || privilege=(sudo -n)
  "${privilege[@]}" apt-get update -qq
  "${privilege[@]}" apt-get install -y -qq ffmpeg git-lfs >/dev/null
  [ -d "$WAN" ] || git clone -q https://github.com/Wan-Video/Wan2.2.git "$WAN"
  git -C "$WAN" checkout -q "$WAN_REV"
  # FlashAttention was installed and GPU-tested by preflight; never compile it.
  # Headless OpenCV: the box has no libGL, so plain opencv-python crashes on import.
  sed -e '/^flash_attn/d' -e 's/^opencv-python/opencv-python-headless/' \
    "$WAN/requirements.txt" > /tmp/req.txt
  # SAM2 is installed from source below (its setup.py always compiles CUDA, which
  # needs a toolkit the box lacks). onnxruntime-gpu so pose detection runs on GPU:
  # pinned to 1.26.0, the last release built for CUDA 12 (1.27+ links libcublasLt.so.13,
  # which our cu128 torch doesn't ship, so ORT silently fell back to CPU on run six).
  grep -v -e 'sam2' -e '^onnxruntime' "$WAN/requirements_animate.txt" > /tmp/anim.txt
  # Not in Wan's lists but imported at load time: moviepy (preprocess), and via
  # wan/__init__.py, which loads every model: librosa (S2V), scipy (UniPC sampler), einops.
  printf 'onnxruntime-gpu==1.26.0\nhydra-core>=1.3.2\niopath>=0.1.10\nmoviepy\nlibrosa\nscipy\neinops\n' >> /tmp/anim.txt
  # Pin torch with -c, not PIP_CONSTRAINT: the env var leaks into pip's isolated
  # build envs, which can't see the cu128 index.
  python3 -m pip install -q wheel
  python3 -m pip install -q --no-build-isolation -c "$JOB/torch-constraints.txt" \
    -r /tmp/req.txt -r /tmp/anim.txt
  if python3 -m pip show -q opencv-python 2>/dev/null; then
    python3 -m pip uninstall -y -q opencv-python
    python3 -m pip install -q --force-reinstall --no-deps opencv-python-headless
  fi
  [ -d "$ROOT/sam2" ] || git clone -q https://github.com/facebookresearch/sam2.git "$ROOT/sam2"
  git -C "$ROOT/sam2" checkout -q "$SAM2_REV"
  python3 -c 'import site; print(site.getsitepackages()[0])' | \
    xargs -I{} sh -c "echo '$ROOT/sam2' > {}/sam2_src.pth"
  # Without the compiled _C, SAM2 hole-filling crashes at this commit (no fallback).
  # Wan asks for 8-px hole filling; turn it off. Masks lose only sub-8-px fills.
  grep -q 'fill_hole_area=8' "$WAN/wan/modules/animate/preprocess/sam_utils.py" \
    || { echo "sam_utils.py changed upstream; fill_hole_area patch not applied"; exit 1; }
  sed -i 's/fill_hole_area=8/fill_hole_area=0/' "$WAN/wan/modules/animate/preprocess/sam_utils.py"

  log "import check (before the model download)"
  (cd "$WAN/wan/modules/animate/preprocess" && python3 - <<'PY_IMPORTS'
import torch, flash_attn, cv2, decord, onnxruntime, hydra, iopath, diffusers, moviepy, omegaconf
import librosa, scipy, einops, peft, easydict, ftfy, dashscope, imageio, safetensors
assert torch.cuda.is_available()
from diffusers import FluxKontextPipeline
import sam2
from sam2.build_sam import _load_checkpoint
from sam2.sam2_video_predictor import SAM2VideoPredictor
import pose2d, sam_utils, process_pipepline
print('cv2', cv2.__version__, '| ort providers', onnxruntime.get_available_providers())
PY_IMPORTS
  )
  python3 "$WAN/wan/modules/animate/preprocess/preprocess_data.py" --help >/dev/null
  (cd "$WAN" && python3 generate.py --help >/dev/null)

  log "downloading Wan2.2-Animate-14B (large; container disk, not a volume)"
  CKPT="$CKPT" python3 - <<'PY_MODEL'
import os
from huggingface_hub import snapshot_download
snapshot_download('Wan-AI/Wan2.2-Animate-14B', local_dir=os.environ['CKPT'])
PY_MODEL
  # vitpose_h_wholebody.onnx is a directory (end2end.onnx + external weights); Wan's Pose2d loads end2end.onnx from it.
  for f in det/yolov10m.onnx pose2d/vitpose_h_wholebody.onnx/end2end.onnx sam2/sam2_hiera_large.pt; do
    [ -f "$CKPT/process_checkpoint/$f" ] || { echo "missing $f"; exit 1; }
  done
  touch "$ROOT/.wan_ready-$WAN_REV"
}

# ORT finds CUDA/cuDNN by soname; point it at the cu12 libraries torch installed.
cuda_libs() {
  local d; for d in "$ROOT"/venv/lib/python3*/site-packages/nvidia/*/lib; do
    [ -d "$d" ] && printf '%s:' "$d"; done
}

check_ort_gpu() {
  python3 - "$CKPT/process_checkpoint/det/yolov10m.onnx" <<'PY_ORT' || log "WARNING: onnxruntime is on CPU; preprocessing will be slow (see above)"
import sys, onnxruntime as ort
s = ort.InferenceSession(sys.argv[1], providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])
print('onnxruntime', ort.__version__, 'session providers', s.get_providers())
sys.exit(0 if s.get_providers()[0] == 'CUDAExecutionProvider' else 1)
PY_ORT
}

# Shots run in three passes so the 14B model loads once for the whole job:
# preprocess every shot, render every shot in one Python process, then retime/check.
cut_and_preprocess() {
  local name=$1 first=$2 last=$3 who=$4 mask=${5:-normal}
  local seg=$OUT/$name want=$(( last - first + 1 ))
  mkdir -p "$seg"
  [ -f "$seg/shot.mp4" ] || [ -f "$seg/process/src_ref.png" ] && return

  ffmpeg -y -v error -i "$JOB/source_720p24.mp4" \
    -vf "select='between(n,$first,$last)',setpts=N/24/TB" -r 24 -an \
    -c:v libx264 -crf 12 -pix_fmt yuv420p "$seg/drive.mp4"

  log "$name: preprocess ($who, $want frames, $MODE)"
  # --fps -1 keeps 24 fps; the default (30) would resample the shot.
  # Mask args only exist for replace mode; animate mode writes src_pose/src_face/src_ref only.
  local mask_args=() ref="$JOB/${who}_reference.jpg"
  # mask=wide grows the replace mask (more dilation, bigger kernel) so hair and
  # loose clothing edges are regenerated instead of leaking the source person.
  case "$mask" in
    normal) [ "$MODE" = replace ] && mask_args=(--replace_flag --iterations 3 --k 7 --w_len 1 --h_len 1) ;;
    wide)   [ "$MODE" = replace ] && mask_args=(--replace_flag --iterations 6 --k 11 --w_len 1 --h_len 1) ;;
    *) echo "$name: mask must be normal or wide, got '$mask'"; exit 1 ;;
  esac
  if [ "$MODE" = animate ]; then
    # Animate mode sizes the output from the reference image. The photos are portrait,
    # so fit them unstretched onto a white 1280x720 canvas or the render comes out 752x1200.
    ref="$seg/ref_16x9.png"
    ffmpeg -y -v error -i "$JOB/${who}_reference.jpg" \
      -vf "scale=1280:720:force_original_aspect_ratio=decrease:flags=lanczos,pad=1280:720:(ow-iw)/2:(oh-ih)/2:white" "$ref"
  fi
  python3 "$WAN/wan/modules/animate/preprocess/preprocess_data.py" \
    --ckpt_path "$CKPT/process_checkpoint" \
    --video_path "$seg/drive.mp4" --refer_path "$ref" \
    --save_path "$seg/process" --resolution_area 1280 720 --fps -1 \
    "${mask_args[@]}"
  # The pose video sets the render size. Stop here, before any GPU time is spent on
  # sampling, if it isn't the source's size.
  local got; got=$(size "$seg/process/src_pose.mp4")
  [ "$got" = "$WANT_SIZE" ] || { echo "$name: preprocess made $got, need $WANT_SIZE; stopping before render"; exit 1; }
}

# Same settings generate.py used (animate-14B config, unipc, refert_num 1,
# bf16), but one model load for all shots.
# MODE decides replace_flag, and the relighting LoRA is only for replacement
# (wan/animate.py documents it as "for character replacement"), so animate mode
# loads the model without it.
# offload_model=False: nothing is moved off the GPU between steps or shots.
# t5_cpu=True: the T5 text encoder (~11 GB) stays in CPU RAM. The prompt is the
# same empty string for every shot, so it's encoded once and cached. Keeping T5
# on the GPU instead would add ~11 GB to a peak already at ~73 of 80 GB.
render_all() {
  (cd "$WAN" && MODE="$MODE" python3 - "$CKPT" "$@" <<'PY_RENDER'
import logging, os, sys, time
import torch, wan
from wan.configs import WAN_CONFIGS
from wan.utils.utils import save_video
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(message)s', stream=sys.stdout)
ckpt, segs = sys.argv[1], sys.argv[2:]
replace = os.environ.get('MODE', 'animate') == 'replace'
logging.info(f'mode: {"replace" if replace else "animate"} (replace_flag={replace}, relighting_lora={replace})')
cfg = WAN_CONFIGS['animate-14B']
t = time.time()
pipe = wan.WanAnimate(config=cfg, checkpoint_dir=ckpt, device_id=0, rank=0,
                      t5_cpu=True, convert_model_dtype=True, use_relighting_lora=replace)
logging.info(f'model loaded once in {time.time() - t:.0f}s')

encode, cache = pipe.text_encoder.__call__, {}
class CachedT5:
    model = pipe.text_encoder.model
    def __call__(self, texts, device):
        key = (tuple(texts), str(device))
        if key not in cache:
            cache[key] = encode(texts, device)
        return cache[key]
pipe.text_encoder = CachedT5()

for seg in segs:
    t = time.time()
    logging.info(f'{seg}: generate')
    video = pipe.generate(src_root_path=f'{seg}/process', replace_flag=replace, refert_num=1,
                          clip_len=cfg.frame_num, shift=cfg.sample_shift, sample_solver='unipc',
                          sampling_steps=cfg.sample_steps, guide_scale=cfg.sample_guide_scale,
                          seed=42, offload_model=False)
    # Write then rename, so the Mac's copy-back never grabs a half-written raw.mp4.
    save_video(tensor=video[None], save_file=f'{seg}/raw_tmp.mp4', fps=cfg.sample_fps,
               nrow=1, normalize=True, value_range=(-1, 1))
    os.replace(f'{seg}/raw_tmp.mp4', f'{seg}/raw.mp4')
    del video
    torch.cuda.empty_cache()
    logging.info(f'{seg}: rendered in {time.time() - t:.0f}s')
PY_RENDER
  )
}

finish_shot() {
  local name=$1 first=$2 last=$3
  local seg=$OUT/$name want=$(( last - first + 1 ))
  [ -f "$seg/shot.mp4" ] && { log "$name already done"; return; }
  local dim; dim=$(size "$seg/raw.mp4")
  [ "$dim" = "$WANT_SIZE" ] || { echo "$name: render is $dim, need $WANT_SIZE; not rescaling"; exit 1; }
  # Wan writes 30 fps but the frames are 1:1 with the driving video: retime only.
  ffmpeg -y -v error -i "$seg/raw.mp4" -vf "setpts=N/24/TB" -r 24 \
    -an -c:v libx264 -crf 14 -pix_fmt yuv420p "$seg/shot.mp4"
  local got; got=$(frames "$seg/shot.mp4")
  [ "$got" -eq "$want" ] || { echo "$name: expected $want frames, got $got"; exit 1; }
  log "$name: ok ($got frames, $dim)"
}

setup "${1:-}"
[ "${1:-}" != --preflight-only ] || exit 0
export LD_LIBRARY_PATH="$(cuda_libs)${LD_LIBRARY_PATH:-}"
check_ort_gpu
mkdir -p "$OUT"
: > "$OUT/concat.txt"
first_all=; last_all=; shots=(); todo=()
while IFS=, read -r -u 3 name first last who mask; do
  [[ -z "$name" || "$name" == \#* ]] && continue
  shots+=("$name,$first,$last")
  cut_and_preprocess "$name" "$first" "$last" "$who" "${mask:-normal}"
  [ -f "$OUT/$name/shot.mp4" ] || [ -f "$OUT/$name/raw.mp4" ] || todo+=("$OUT/$name")
  first_all=${first_all:-$first}; last_all=$last
done 3< "$SHOTS"

if [ ${#todo[@]} -gt 0 ]; then
  log "generate: ${#todo[@]} shots, one model load"
  render_all "${todo[@]}"
fi

for s in "${shots[@]}"; do
  IFS=, read -r name first last <<< "$s"
  finish_shot "$name" "$first" "$last"
  echo "file '$OUT/$name/shot.mp4'" >> "$OUT/concat.txt"
done

ffmpeg -y -v error -f concat -safe 0 -i "$OUT/concat.txt" -c copy "$OUT/ours.mp4"

secs=$(( $(date +%s) - T0 ))
log "done: $OUT/ours.mp4"
python3 -c "print(f'pod time {$secs/3600:.2f} h  ~= \${$secs/3600*$RATE_PER_HR:.2f} at \$$RATE_PER_HR/h')"
