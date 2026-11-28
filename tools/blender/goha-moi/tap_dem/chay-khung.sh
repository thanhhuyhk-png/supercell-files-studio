#!/bin/bash
# chay-khung.sh [bac] — storyboard tập "Thức trắng đêm trước ngày lớn": render lần lượt K1..K6 (+ K5 phụ TOMORROW),
# một tiến trình Blender mỗi lúc, chờ VRAM trống ≥ 2 GB như chay-cuon11.sh; ghi thời gian vào log; cuối cùng ghép lưới 2x3.
#   bash chay-khung.sh [chot|thu|nhap]      (KHUNG="K2 K5" bash chay-khung.sh chot  để chạy riêng vài khung)
BAC=${1:-chot}
HERE="<THU_MUC_DU_AN>/tools/blender/goha-moi/tap_dem"
RA="<THU_MUC_DU_AN>/studio/out/goha-moi/tap-dem/storyboard"
mkdir -p "$RA"
LOG="$RA/log-$BAC.txt"
: > "$LOG"
python -I "$HERE/tao-man-hinh.py" >> "$LOG"
for k in ${KHUNG:-K1 K2 K3 K4 K5 K5p K6}; do
  while true; do
    used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
    [ $((11264 - used)) -ge 2048 ] && break
    sleep 30
  done
  phu=""; kk=$k
  [ "$k" = "K5p" ] && { kk=K5; phu="--phu tomorrow"; }
  t0=$(date +%s)
  <THU_MUC_TOOLS>/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P "$HERE/khung.py" -- --khung $kk --bac $BAC $phu 2>&1 \
    | grep "THOI-GIAN\|rror\|CANH-BAO\|Traceback" >> "$LOG"
  echo "TONG $k: $(( $(date +%s) - t0 ))s (dựng cảnh + render)" >> "$LOG"
done
python -I "$HERE/ghep-luoi.py" >> "$LOG"
echo XONG >> "$LOG"
