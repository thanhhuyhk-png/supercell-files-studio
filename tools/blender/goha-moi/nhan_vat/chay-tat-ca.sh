#!/usr/bin/env bash
# Chạy mọi phần thử cho các hướng, tuần tự (một tiến trình Blender một lúc). Dùng: bash chay-tat-ca.sh [huong...] [-- phan...]
cd "$(dirname "$0")"
HUONG=(banh-bao lat-dat den-long); PHAN=(a b c d e f)
[ $# -gt 0 ] && [ "$1" != "--" ] && HUONG=() && while [ $# -gt 0 ] && [ "$1" != "--" ]; do HUONG+=("$1"); shift; done
[ "$1" == "--" ] && shift && PHAN=("$@")
for h in "${HUONG[@]}"; do for p in "${PHAN[@]}"; do
  free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)
  while [ "${free:-9999}" -lt 2048 ]; do echo "chờ VRAM ($free MB)"; sleep 60; free=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1); done
  echo "== $h $p $(date +%H:%M:%S)"
  "<THU_MUC_TOOLS>/Blender/blender.exe" -b --factory-startup --python-exit-code 1 -P thu.py -- --huong "$h" --phan "$p" ${RES_ARG} 2>&1 | grep -i "error\|Traceback\|line [0-9]\|xong" | head -12
done; done
echo "XONG $(date +%H:%M:%S)"
