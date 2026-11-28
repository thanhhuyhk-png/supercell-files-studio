#!/bin/bash
# chay-cuon10.sh [bac] — cuộn v10 (tiếng Anh): render lần lượt các cảnh (1 tiến trình Blender mỗi lúc), log thời gian
BAC=${1:-chot}
LOG="<THU_MUC_DU_AN>/studio/out/goha-moi/cuon-thu/render/log-v10-$BAC.txt"
: > "$LOG"
for sh in ${SHOTS:-s1 s1b s2 s3a s3b s4 s5 s6 s7}; do
  while true; do
    used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
    [ $((11264 - used)) -ge 2048 ] && break
    sleep 30
  done
  <THU_MUC_TOOLS>/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P "<THU_MUC_DU_AN>/tools/blender/goha-moi/cuon_thu/cuon10.py" -- --shot $sh --bac $BAC --tag _v10 --ngon-ngu en 2>&1 | grep "THOI-GIAN\|rror\|CANH-BAO\|Traceback" >> "$LOG"
done
echo XONG >> "$LOG"
