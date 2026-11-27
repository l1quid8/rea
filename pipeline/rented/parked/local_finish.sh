#!/usr/bin/env bash
# Local finishing step, run on the Mac after the pod run: face pass + comparison.
#
#   local_finish.sh <results-dir> [shots.csv]
#
# For every shot that came back from the pod it runs face_pass.py with the
# reference photo that shot was cast with, then builds one comparison video:
#   panel 1 source | panel 2 Wan (animate mode) | panel 3 Wan + face pass | panel 4 Kling
# Panels 2 and 3 are the only panels that differ by the face pass, so the effect
# of the second pass is isolated on screen.
set -euo pipefail

HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
RESULTS=${1:?usage: local_finish.sh <results-dir> [shots.csv]}
SHOTS=${2:-$HERE/shots_pair.csv}
MEDIA=${MEDIA:-$HOME/Downloads}
SRC=$HERE/../work/source_720p24.mp4
KLING=$MEDIA/kling_20261026_VIDEO_Recreate_t_3250_0.mp4
PY=$HERE/.facevenv/bin/python
KLING_OFFSET=2
OUT=$(cd "$RESULTS" && pwd)/face

mkdir -p "$OUT"
[ -x "$PY" ] || { echo "missing $PY (python3.11 -m venv .facevenv + opencv/onnxruntime)"; exit 1; }

rm -f "$OUT/compare4.txt"
for row in $(grep -v '^#' "$SHOTS" | cut -d, -f1,2,3,4); do
  IFS=, read -r name first last who <<< "$row"
  shot=$RESULTS/shots/$name.mp4
  [ -f "$shot" ] || { echo "$name: not on disk yet, skipping"; continue; }
  face=$OUT/${name}_face.mp4
  if [ ! -f "$face" ]; then
    echo "$name: face pass with ${who}_reference.jpg"
    "$PY" "$HERE/face_pass.py" --shot "$shot" --reference "$MEDIA/${who}_reference.jpg" --out "$face" \
      | tee "$OUT/${name}_face.json"
  fi
  k0=$(( first + KLING_OFFSET )); k1=$(( last + KLING_OFFSET ))
  ffmpeg -y -v error -i "$SRC" -i "$shot" -i "$face" -i "$KLING" -filter_complex "\
[0:v]select='between(n,$first,$last)',setpts=N/24/TB,scale=480:270[a];\
[1:v]scale=480:270[b];\
[2:v]scale=480:270[c];\
[3:v]select='between(n,$k0,$k1)',setpts=N/24/TB,scale=480:270[d];\
[a][b][c][d]hstack=inputs=4:shortest=1" -r 24 -an -c:v libx264 -crf 16 "$OUT/cmp4_$name.mp4"
  echo "file '$OUT/cmp4_$name.mp4'" >> "$OUT/compare4.txt"
done

[ -s "$OUT/compare4.txt" ] || { echo "nothing to assemble"; exit 1; }
ffmpeg -y -v error -f concat -safe 0 -i "$OUT/compare4.txt" -c copy "$OUT/compare4.mp4"
echo "wrote $OUT/compare4.mp4  (source | Wan | Wan+face pass | Kling)"
