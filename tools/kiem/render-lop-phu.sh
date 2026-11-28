#!/usr/bin/env bash
# Lớp chữ và biểu tượng Remotion lồng animatic "Sinh tồn 365": chuẩn bị dữ liệu, render 151 khung tĩnh (50 %),
# đổi tên c###.png, ghép lưới soi 25 cảnh một tấm, dựng bảng so cột cạnh XbX.
#   bash tools/kiem/render-lop-phu.sh            (chạy từ gốc repo)
# Cần trước: khung nền + toạ độ ở studio/out/sinh-ton-365/animatic-nen (animatic.py --lop-phu).
set -euo pipefail
cd "$(dirname "$0")/../.."
OUT=studio/out/sinh-ton-365
python -X utf8 -I tools/kiem/chuan-bi-lop-phu.py "$OUT/animatic-nen" studio/public/sinh-ton-365/nen studio/src/lop-phu/du-lieu/toa-do.json \
  "$OUT/may-chay" studio/public/sinh-ton-365/chay studio/src/lop-phu/du-lieu/toa-do-chay.json
rm -rf "$OUT/lop-phu"
(cd studio && npx remotion render src/index.ts SinhTon365LopPhuBang out/sinh-ton-365/lop-phu --sequence --image-format png --scale 0.5 --log error)
for f in "$OUT"/lop-phu/element-*.png; do
  b=$(basename "$f"); n=$((10#${b:8:3} + 1))
  mv "$f" "$OUT/lop-phu/$(printf 'c%03d.png' "$n")"
done
python -X utf8 -I tools/kiem/ghep-luoi-lop-phu.py "$OUT/lop-phu" "$OUT"
python -X utf8 -I tools/kiem/so-cot-animatic.py tap/sinh-ton-365/ke-hoach/animatic-canh.json "$OUT/lop-phu" \
  "<THU_MUC_NGHIEN_CUU>/awaken.studios/phan-tich/bam-1s/XbX-1s/f" "$OUT/so-lop-phu" 6
