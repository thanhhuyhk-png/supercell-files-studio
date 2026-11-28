#!/bin/bash
# chay-canh.sh <Sxx> [đối số thêm cho canh.py] — render một cảnh của tập "Thức trắng đêm trước ngày lớn".
# Chờ VRAM trống ≥ 2,5 GB trước khi mở Blender (nhiều phiên dùng chung một card 11 GB); log ở tap-dem/canh/log-<Sxx>.txt.
#   bash chay-canh.sh S08                       (nháp 40 %, cả cảnh)
#   bash chay-canh.sh S08 --buoc 10             (thử nhanh: mỗi 10 khung một ảnh)
#   bash chay-canh.sh S08 --bac chot            (bản chốt 100 %, 64 mẫu)
S=$1; shift
HERE="<THU_MUC_DU_AN>/tools/blender/goha-moi/tap_dem"
LOGD="<THU_MUC_DU_AN>/studio/out/goha-moi/tap-dem/canh"
mkdir -p "$LOGD"
while true; do
  used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
  [ $((11264 - used)) -ge 2560 ] && break
  sleep 20
done
<THU_MUC_TOOLS>/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P "$HERE/canh.py" -- --shot "$S" "$@" 2>&1 \
  | grep "THOI-GIAN\|rror\|CANH-BAO\|Traceback\|KHUNG\|line [0-9]" | tee -a "$LOGD/log-$S.txt"
exit ${PIPESTATUS[0]}
