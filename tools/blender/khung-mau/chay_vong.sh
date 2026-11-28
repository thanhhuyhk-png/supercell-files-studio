#!/usr/bin/env bash
# Render the four sample frames one after another (one Blender at a time), then build the comparison sheets.
# usage: bash chay_vong.sh <round-number> [samples]
set -euo pipefail
N=$1; S=${2:-64}
D="$(cd "$(dirname "$0")" && pwd)"
K="<THU_MUC_DU_AN>/studio/out/sinh-ton-365/khung-mau"
M="<THU_MUC_NGHIEN_CUU>/awaken.studios/phan-tich/dich-nguoc-261107"
B=/d/tools/Blender/blender.exe
mkdir -p "$K/vong-$N"
for pair in "canh_dem1:khung-1-dem1" "canh_cho:khung-2-cho" "canh_can:khung-3-can" "bang_dan_vai:khung-4-dan-vai"; do
  s=${pair%%:*}; o=${pair##*:}
  "$B" -b --factory-startup --python-exit-code 1 -P "$D/$s.py" -- "$K/vong-$N/$o.png" "$S" > "$K/vong-$N/$o.log" 2>&1 || { echo "FAIL $s"; tail -20 "$K/vong-$N/$o.log"; exit 1; }
  echo "ok $o"
done
python -I "$D/so_khung.py" so "$M/xbx-0001000.jpg" "$K/vong-$N/khung-1-dem1.png" "$K/vong-$N/so-1.jpg"
python -I "$D/so_khung.py" so "$M/xbx-0003000.jpg" "$K/vong-$N/khung-2-cho.png" "$K/vong-$N/so-2.jpg"
python -I "$D/so_khung.py" so "$M/xbx-0000172.jpg" "$K/vong-$N/khung-3-can.png" "$K/vong-$N/so-3.jpg"
python -I "$D/so_khung.py" jpg "$K/vong-$N/khung-4-dan-vai.png" "$K/vong-$N/so-4.jpg" 1920
python -I "$D/so_khung.py" jpg "$K/vong-$N/khung-4-dan-vai.png" "$K/vong-$N/so-4-480.jpg" 480
for o in khung-1-dem1 khung-2-cho khung-3-can khung-4-dan-vai; do echo "== $o"; python -I "$D/so_khung.py" sang-vai "$K/vong-$N/$o.png"; done | tee "$K/vong-$N/do-sang.txt"
