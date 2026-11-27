#!/usr/bin/env bash
# Full-size comparison, built on the Mac from the shots the runner copied back.
#
#   compare.sh <results-dir> [shots.csv]
#
# Writes two files into <results-dir>, one segment per shot that is on disk:
#   compare_wide.mp4   source | ours | Kling, side by side, 3840 wide
#   compare_tall.mp4   the same three stacked, 1280 wide (easier on a laptop screen)
# Every panel is 1280x720, never rescaled. Kling is aligned per shot with
# kling_offsets.csv, and padded by repeating its last frame where it runs short.
set -euo pipefail

HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
RESULTS=$(cd "${1:?usage: compare.sh <results-dir> [shots.csv]}" && pwd)
SHOTS=${2:-$HERE/shots_full.csv}
MEDIA=${MEDIA:-$HOME/Downloads}
SRC=$HERE/../work/source_720p24.mp4
KLING=$MEDIA/kling_20261026_VIDEO_Recreate_t_3250_0.mp4
OURS_LABEL=${OURS_LABEL:-Ours (Wan)}
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT

size() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$1"; }
for f in "$SRC" "$KLING"; do
  [ "$(size "$f")" = 1280x720 ] || { echo "$f is not 1280x720"; exit 1; }
done

# ffmpeg here has no drawtext, so the panel labels are 1280x40 images.
python3 - "$TMP" "Source" "$OURS_LABEL" "Kling" <<'PY'
import sys
from PIL import Image, ImageDraw, ImageFont
out, labels = sys.argv[1], sys.argv[2:]
font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 26)
for i, text in enumerate(labels):
    im = Image.new('RGB', (1280, 40), (24, 24, 24))
    ImageDraw.Draw(im).text((640, 20), text, font=font, fill=(240, 240, 240), anchor='mm')
    im.save(f'{out}/label{i}.png')
PY

: > "$TMP/wide.txt"; : > "$TMP/tall.txt"
while IFS=, read -r -u 3 name first last _; do
  [[ -z "$name" || "$name" == \#* ]] && continue
  shot=$RESULTS/shots/$name.mp4
  [ -f "$shot" ] || { echo "$name: not on disk, skipping"; continue; }
  dim=$(size "$shot")
  [ "$dim" = 1280x720 ] || { echo "$name: render is $dim, not 1280x720; refusing to stretch it"; exit 1; }
  off=$(awk -F, -v n="$name" '$1==n {print $2}' "$HERE/kling_offsets.csv")
  [ -n "$off" ] || { echo "$name: no Kling offset in kling_offsets.csv"; exit 1; }
  n=$(( last - first + 1 )); k0=$(( first + off ))
  ffmpeg -y -v error -i "$SRC" -i "$shot" -i "$KLING" \
    -loop 1 -framerate 24 -i "$TMP/label0.png" -loop 1 -framerate 24 -i "$TMP/label1.png" -loop 1 -framerate 24 -i "$TMP/label2.png" -filter_complex "\
[0:v]select='between(n,$first,$last)',setpts=N/24/TB[a];\
[1:v]setpts=N/24/TB,tpad=stop_mode=clone:stop=$n,trim=end_frame=$n[b];\
[2:v]select='gte(n,$k0)',setpts=N/24/TB,tpad=stop_mode=clone:stop=$n,trim=end_frame=$n[c];\
[3:v][a]vstack=shortest=1[A];[4:v][b]vstack=shortest=1[B];[5:v][c]vstack=shortest=1[C];\
[A]split[A1][A2];[B]split[B1][B2];[C]split[C1][C2];\
[A1][B1][C1]hstack=inputs=3:shortest=1,trim=end_frame=$n[w];\
[A2][B2][C2]vstack=inputs=3:shortest=1,trim=end_frame=$n[t]" \
    -map '[w]' -r 24 -an -c:v libx264 -crf 14 -pix_fmt yuv420p "$TMP/w_$name.mp4" \
    -map '[t]' -r 24 -an -c:v libx264 -crf 14 -pix_fmt yuv420p "$TMP/t_$name.mp4"
  echo "file '$TMP/w_$name.mp4'" >> "$TMP/wide.txt"
  echo "file '$TMP/t_$name.mp4'" >> "$TMP/tall.txt"
  echo "$name: $n frames, Kling +$off"
done 3< "$SHOTS"

[ -s "$TMP/wide.txt" ] || { echo "no shots on disk under $RESULTS/shots"; exit 1; }
ffmpeg -y -v error -f concat -safe 0 -i "$TMP/wide.txt" -c copy "$RESULTS/compare_wide.mp4"
ffmpeg -y -v error -f concat -safe 0 -i "$TMP/tall.txt" -c copy "$RESULTS/compare_tall.mp4"
echo "wrote $RESULTS/compare_wide.mp4 and compare_tall.mp4"
