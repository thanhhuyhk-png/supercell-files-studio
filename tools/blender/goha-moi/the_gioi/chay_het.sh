#!/bin/bash
# Render lần lượt (mỗi lần một tiến trình Blender) các thế giới ở 50 % để kiểm mắt: chay_het.sh <tag> [res] [gioi ...]
TAG=${1:-thu}; RES=${2:-50}; shift 2
GIOI=${@:-phong_ngu_viet tram_nao giao_thong_co_the bien_dong_nguoi truong_quay bang_lat}
cd "$(dirname "$0")/../../../.."
for g in $GIOI; do
  echo "== $g"
  "<THU_MUC_TOOLS>/Blender/blender.exe" -b --factory-startup --python-exit-code 1 -P tools/blender/goha-moi/the_gioi/thu.py -- --gioi $g --may toan,trung,can --res $RES --samples ${SAMPLES:-48} --tag $TAG 2>&1 | grep -i "THOI-GIAN\|Error\|Traceback\|File \"" 
done
