#!/bin/bash
# chay.sh <tham số ghep.py...>  — chạy 1 tiến trình Blender, chờ VRAM trống >= 2 GB
while true; do
  used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
  [ $((11264 - used)) -ge 2048 ] && break
  echo "VRAM đầy ($used MiB), chờ 60 s"; sleep 60
done
<THU_MUC_TOOLS>/Blender/blender.exe -b --factory-startup --python-exit-code 1 -P "<THU_MUC_DU_AN>/tools/blender/goha-moi/canh_thu/ghep.py" -- "$@" 2>&1 | grep -v "^Blender\|^Read\|DeprecationWarning\|use_nodes\|^$" | grep "THOI-GIAN\|KHUNG\|Error\|CANH-BAO\|Traceback\|File \"" 
