#!/usr/bin/env bash
# Render the moving shot to frames, add the comic overlay, encode H.264 (+ a 480 px copy).
# usage: bash dung_video.sh <name> <samples> <res%> [step]
set -euo pipefail
TEN=$1; S=$2; R=$3; STEP=${4:-1}
D="$(cd "$(dirname "$0")" && pwd)"
O="<THU_MUC_DU_AN>/studio/out/sinh-ton-365/canh-dong/$TEN"
mkdir -p "$O/khung"
/d/tools/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P "$D/canh_dong_129.py" -- "$O/khung" "$S" "$R" "$STEP" 1 300 > "$O/render.log" 2>&1
python -I "$D/phu_chu.py" "$O/khung" "$O/khung-phu"
ffmpeg -v error -y -framerate $((30 / STEP)) -i "$O/khung-phu/f%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 -r 30 \
  -vf "scale=1920:1080:flags=lanczos" "$O/canh-dong-129.mp4"
ffmpeg -v error -y -i "$O/canh-dong-129.mp4" -vf scale=480:-2 -c:v libx264 -crf 22 "$O/canh-dong-129-480.mp4"
echo "$O/canh-dong-129.mp4"
